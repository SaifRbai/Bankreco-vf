from rest_framework import views, generics, permissions, status
from rest_framework.response import Response
from django.db import transaction
from django.utils import timezone
from django.shortcuts import get_object_or_404
from apps.accounts.models import Client
from apps.accounts.utils import send_account_opening_request_email
from apps.recommendations.models import Recommendation, ClientSegment
from apps.products.models import BankProduct
from .models import FinancialProfile
from .serializers import FinancialProfileSerializer, QuestionnaireSerializer
import datetime

# Singleton pour le moteur ML
_engine = None

def get_recommendation_engine():
    global _engine
    if _engine is None:
        from ml.pipeline.recommendation import RecommendationEngine
        _engine = RecommendationEngine()
    return _engine

class ProfileMeView(generics.RetrieveUpdateAPIView):
    serializer_class = FinancialProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        client = get_object_or_404(Client, user=self.request.user)
        profile, created = FinancialProfile.objects.get_or_create(client=client)
        return profile

    def retrieve(self, request, *args, **kwargs):
        if not hasattr(request.user, 'client_profile'):
            return Response({"detail": "L'utilisateur n'est pas un client."}, status=status.HTTP_403_FORBIDDEN)
        return super().retrieve(request, *args, **kwargs)

    def update(self, request, *args, **kwargs):
        if not hasattr(request.user, 'client_profile'):
            return Response({"detail": "L'utilisateur n'est pas un client."}, status=status.HTTP_403_FORBIDDEN)
        return super().update(request, *args, **kwargs)

from apps.recommendations.services import RecommendationService

class QuestionnaireView(views.APIView):
    permission_classes = [permissions.IsAuthenticated]

    @transaction.atomic
    def post(self, request):
        if not hasattr(request.user, 'client_profile'):
            return Response({"detail": "L'utilisateur n'est pas un client."}, status=status.HTTP_403_FORBIDDEN)
        
        client = request.user.client_profile
        serializer = QuestionnaireSerializer(data=request.data)
        
        if serializer.is_valid():
            data = serializer.validated_data
            
            # 1. Mise à jour du Client
            client.date_naissance = data['date_naissance']
            client.situation_familiale = data['situation_familiale']
            client.situation_pro = data['situation_pro']
            client.revenus_net = data['revenus_net']
            client.nb_enfants = data['nb_enfants']
            client.save()
            
            # 2. Mise à jour du FinancialProfile
            profile, _ = FinancialProfile.objects.get_or_create(client=client)
            profile.capacite_epargne = data['capacite_epargne']
            profile.charges_mensuelles = data['charges_mensuelles']
            profile.tolerance_risque = data['tolerance_risque']
            profile.produits_detenus = data['produits_detenus']
            profile.projets = data['projets']
            profile.priorites = data['priorites']
            profile.save()
            
            # 3. Appel au service de recommandation
            try:
                reco_objects = RecommendationService.generate_for_client(client)
            except Exception as e:
                return Response({"detail": f"Erreur lors de la génération des recommandations: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            
            # Envoyer l'email de notification aux admins
            try:
                send_account_opening_request_email(request.user)
            except Exception:
                pass
            
            # 4. Réponse
            from apps.recommendations.serializers import RecommendationSerializer, ClientSegmentSerializer
            
            return Response({
                "profile": FinancialProfileSerializer(profile).data,
                "segment": ClientSegmentSerializer(profile.segment).data if profile.segment else None,
                "recommendations": RecommendationSerializer(reco_objects, many=True).data
            }, status=status.HTTP_200_OK)
            
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
