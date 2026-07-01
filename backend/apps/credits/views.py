import os
import logging

from rest_framework import generics, permissions, status, views
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from .models import Sector, CreditOffer, CreditApplication
from .serializers import (
    SectorSerializer, CreditOfferSerializer,
    CompanyProfileSerializer, CreditApplicationSerializer,
)

log = logging.getLogger('apps.credits')

# ── ML gate ───────────────────────────────────────────────────────────────────
# Switch from rule-based to ML once enough application data exists.
ML_THRESHOLD = 20

_ML_MODEL_PATH = os.path.join(
    os.path.dirname(__file__), '..', '..', '..', 'ml', 'credits', 'models', 'credit_rf_model.pkl'
)


def _ml_model_exists() -> bool:
    return os.path.exists(os.path.abspath(_ML_MODEL_PATH))


def _client_to_profile(client) -> dict:
    return {
        'sector_id': client.sector_id,
        'primary_need': client.primary_need,
        'company_age_years': client.company_age_years,
        'annual_revenue': float(client.annual_revenue or 0),
        'employee_count': client.employee_count or 0,
    }


# ── Rule-based scoring (kept as fallback) ────────────────────────────────────

def _score_offer(client, offer):
    score = 0
    missing = []
    
    if client.sector_id and offer.sectors.filter(id=client.sector_id).exists():
        score += 35
    else:
        missing.append("Secteur d'activité non correspondant")
        
    if client.primary_need and client.primary_need == offer.target_need:
        score += 30
    else:
        missing.append("Besoin cible non correspondant")

    if client.company_age_years is not None and client.company_age_years >= offer.min_company_age_years:
        score += 15
    else:
        missing.append("Ancienneté insuffisante")
        
    if client.annual_revenue is not None and float(client.annual_revenue) >= float(offer.min_amount):
        score += 20
    else:
        missing.append("Revenus insuffisants")
            
    return score, missing


def _badge(score):
    if score >= 80:
        return 'Idéal pour vous'
    if score >= 50:
        return 'Recommandé'
    if score >= 20:
        return 'Disponible'
    return 'Offre générale'


def _reason(score):
    if score >= 80:
        return 'Parfait pour votre secteur et votre besoin'
    if score >= 50:
        return 'Correspond à votre secteur, besoin partiellement aligné'
    if score >= 20:
        return 'Disponible pour votre profil, conditions à vérifier'
    return 'Offre générale, peut convenir selon votre situation'


def _rule_based_score_all(client, offers):
    result = []
    for offer in offers:
        score, missing = _score_offer(client, offer)
        data = CreditOfferSerializer(offer).data
        data['score'] = score
        data['missing_reasons'] = missing
        data['badge_label'] = _badge(score)
        data['compatibility_reason'] = _reason(score)
        result.append(data)
    result.sort(key=lambda x: x['score'], reverse=True)
    return result


# ── Views ─────────────────────────────────────────────────────────────────────

class SectorListView(generics.ListAPIView):
    queryset = Sector.objects.all()
    serializer_class = SectorSerializer
    permission_classes = [permissions.IsAuthenticated]
    pagination_class = None


class CompanyProfileView(views.APIView):
    permission_classes = [permissions.IsAuthenticated]

    def _get_client(self, request):
        if not hasattr(request.user, 'client_profile'):
            return None, Response(
                {'detail': "L'utilisateur n'est pas un client."},
                status=status.HTTP_403_FORBIDDEN,
            )
        return request.user.client_profile, None

    def get(self, request):
        client, err = self._get_client(request)
        if err:
            return err
        serializer = CompanyProfileSerializer(client)
        return Response(serializer.data)

    def patch(self, request):
        client, err = self._get_client(request)
        if err:
            return err
        serializer = CompanyProfileSerializer(client, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.update(client, serializer.validated_data)
            return Response(CompanyProfileSerializer(client).data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class RecommendedOffersView(views.APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        if not hasattr(request.user, 'client_profile'):
            return Response(
                {'detail': "L'utilisateur n'est pas un client."},
                status=status.HTTP_403_FORBIDDEN,
            )

        client = request.user.client_profile
        
        # Filter offers based on user role
        target_type = 'corporate' if request.user.role == 'client_societe' else 'individual'
        offers = list(CreditOffer.objects.prefetch_related('sectors').filter(target_client_type=target_type))
        n_apps = CreditApplication.objects.count()

        mode = 'rules'
        result = None

        if n_apps >= ML_THRESHOLD and _ml_model_exists():
            try:
                from ml.credits.predict import get_recommended_offers
                result = get_recommended_offers(_client_to_profile(client), offers)
                mode = 'ml'
            except Exception as e:
                log.exception(f'ML scoring failed, falling back to rules: {e}')

        if result is None:
            result = _rule_based_score_all(client, offers)

        return Response({'recommendation_mode': mode, 'offers': result})


class SimulateOfferView(views.APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, pk):
        offer = get_object_or_404(CreditOffer, pk=pk)
        try:
            amount = float(request.query_params.get('amount', 0))
            duration = int(request.query_params.get('duration', 0))
        except (ValueError, TypeError):
            return Response({'detail': 'Paramètres invalides.'}, status=status.HTTP_400_BAD_REQUEST)

        if amount <= 0 or duration <= 0:
            return Response({'detail': 'amount et duration doivent être positifs.'}, status=status.HTTP_400_BAD_REQUEST)

        r = float(offer.interest_rate) / 100 / 12
        n = duration

        if r == 0:
            monthly_payment = amount / n
        else:
            monthly_payment = (amount * r) / (1 - (1 + r) ** -n)

        total_cost = monthly_payment * n
        total_interest = total_cost - amount

        return Response({
            'monthly_payment': round(monthly_payment, 2),
            'total_cost': round(total_cost, 2),
            'total_interest': round(total_interest, 2),
        })


class ApplyForOfferView(views.APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        if not hasattr(request.user, 'client_profile'):
            return Response(
                {'detail': "L'utilisateur n'est pas un client."},
                status=status.HTTP_403_FORBIDDEN,
            )
        offer = get_object_or_404(CreditOffer, pk=pk)
        client = request.user.client_profile

        serializer = CreditApplicationSerializer(data=request.data)
        if serializer.is_valid():
            application = CreditApplication.objects.create(
                company=client,
                offer=offer,
                requested_amount=serializer.validated_data['requested_amount'],
                requested_duration_months=serializer.validated_data['requested_duration_months'],
                message=serializer.validated_data.get('message', ''),
                status='pending',
            )

            # Trigger background retraining if enough new applications have accumulated
            try:
                from ml.credits.retrain_trigger import retrain_if_needed
                retrain_if_needed()
            except Exception:
                pass  # never block the apply response

            return Response(CreditApplicationSerializer(application).data, status=status.HTTP_201_CREATED)
        
        import logging
        logging.getLogger(__name__).error("Credit application validation failed: %s", serializer.errors)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
