from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from apps.accounts.models import User, Client, BankAdvisor, Administrator


@login_required
def home(request):
    user = request.user
    if user.must_change_password:
        return redirect('accounts:change_password')

    if user.role == 'admin':
        return redirect('dashboard:admin_dashboard')
    elif user.role == 'advisor':
        return redirect('dashboard:advisor_dashboard')
    else:
        return redirect('dashboard:client_dashboard')


@login_required
def admin_dashboard(request):
    if request.user.role != 'admin':
        return redirect('dashboard:home')
    
    locked_users = User.objects.filter(lockout_until__isnull=False)
    
    context = {
        'total_users': User.objects.count(),
        'total_clients': Client.objects.count(),
        'total_advisors': BankAdvisor.objects.count(),
        'recent_users': User.objects.order_by('-created_at')[:5],
        'locked_users': locked_users,
        'total_locked': locked_users.count(),
    }
    return render(request, 'admin/dashboard.html', context)


@login_required
def client_dashboard(request):
    if request.user.role != 'client':
        return redirect('dashboard:home')
    return render(request, 'client/dashboard.html', {'user': request.user})


@login_required
def advisor_dashboard(request):
    if request.user.role != 'advisor':
        return redirect('dashboard:home')
    return render(request, 'advisor/dashboard.html', {'user': request.user})

# --- API VIEWS ---

import csv
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from django.shortcuts import get_object_or_404
from django.http import HttpResponse
from django.views import View
from apps.accounts.models import Client, BankAdvisor, User
from apps.profiles.models import FinancialProfile
from apps.recommendations.models import Recommendation, ClientSegment
from .serializers import ClientSummarySerializer
from apps.profiles.serializers import FinancialProfileSerializer
from apps.recommendations.serializers import RecommendationSerializer
from apps.products.permissions import IsAdminRole
from django.db.models import Count, Q
from django.utils import timezone
from django.core.cache import cache

class IsAdvisorRole(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and getattr(request.user, 'role', None) == 'advisor'

class AdvisorPortfolioView(generics.ListAPIView):
    serializer_class = ClientSummarySerializer
    permission_classes = [IsAdvisorRole]

    def get_queryset(self):
        try:
            advisor = self.request.user.advisor_profile
            return advisor.clients.all().select_related('user', 'financial_profile__segment')
        except BankAdvisor.DoesNotExist:
            return Client.objects.none()

class AdvisorClientDetailView(APIView):
    permission_classes = [IsAdvisorRole]

    def get(self, request, client_id):
        advisor = request.user.advisor_profile
        client = get_object_or_404(Client, id=client_id, advisor=advisor)
        
        try:
            profile = client.financial_profile
            profile_data = FinancialProfileSerializer(profile).data
        except FinancialProfile.DoesNotExist:
            profile_data = None
            
        all_recos = Recommendation.objects.filter(client=client).select_related('product')
        top_recos = all_recos.order_by('-score_relevance')[:5]
        history = all_recos.order_by('-date_generation')

        top_data = RecommendationSerializer(top_recos, many=True).data
        history_data = RecommendationSerializer(history, many=True).data

        total = all_recos.count()
        accepted = all_recos.filter(statut='accepted').count()
        rejected = all_recos.filter(statut='rejected').count()
        pending = all_recos.filter(statut='pending').count()
        feedback = accepted + rejected
        acceptance_rate = round(accepted / feedback * 100, 1) if feedback else None

        return Response({
            "client": {
                "id": client.id,
                "username": client.user.username,
                "email": client.user.email,
                "is_active": client.user.is_active,
                "date_joined": client.user.created_at,
            },
            "financial_profile": profile_data,
            "top_recommendations": top_data,
            "recommendation_history": history_data,
            "engagement": {
                "total": total,
                "accepted": accepted,
                "rejected": rejected,
                "pending": pending,
                "acceptance_rate": acceptance_rate,
            },
        })

class AdvisorClientNoteListCreateView(APIView):
    """GET/POST /api/advisor/clients/{client_id}/notes/"""
    permission_classes = [IsAdvisorRole]

    def get(self, request, client_id):
        advisor = get_object_or_404(BankAdvisor, user=request.user)
        get_object_or_404(Client, id=client_id, advisor=advisor)
        notes = ClientNote.objects.filter(advisor=advisor, client_id=client_id)
        data = [
            {
                'id': n.id,
                'content': n.content,
                'created_at': n.created_at.isoformat(),
                'updated_at': n.updated_at.isoformat(),
            }
            for n in notes
        ]
        return Response(data)

    def post(self, request, client_id):
        advisor = get_object_or_404(BankAdvisor, user=request.user)
        get_object_or_404(Client, id=client_id, advisor=advisor)
        content = request.data.get('content', '').strip()
        if not content:
            return Response({'error': 'Le contenu est obligatoire.'}, status=status.HTTP_400_BAD_REQUEST)
        note = ClientNote.objects.create(advisor=advisor, client_id=client_id, content=content)
        return Response(
            {
                'id': note.id,
                'content': note.content,
                'created_at': note.created_at.isoformat(),
                'updated_at': note.updated_at.isoformat(),
            },
            status=status.HTTP_201_CREATED,
        )


class AdvisorClientNoteDeleteView(APIView):
    """DELETE /api/advisor/clients/{client_id}/notes/{note_id}/"""
    permission_classes = [IsAdvisorRole]

    def delete(self, request, client_id, note_id):
        advisor = get_object_or_404(BankAdvisor, user=request.user)
        note = get_object_or_404(ClientNote, id=note_id, advisor=advisor, client_id=client_id)
        note.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class AdvisorClientSegmentHistoryView(APIView):
    """GET /api/advisor/clients/{client_id}/segment-history/ — évolution du segment ML."""
    permission_classes = [IsAdvisorRole]

    def get(self, request, client_id):
        from apps.recommendations.models import SegmentHistory
        advisor = get_object_or_404(BankAdvisor, user=request.user)
        client = get_object_or_404(Client, id=client_id, advisor=advisor)
        history = (
            SegmentHistory.objects
            .filter(client=client)
            .select_related('previous_segment', 'new_segment')
            .order_by('-changed_at')[:50]
        )
        data = [
            {
                'id': h.id,
                'previous_segment': h.previous_segment.label if h.previous_segment else None,
                'new_segment': h.new_segment.label,
                'changed_at': h.changed_at.isoformat(),
            }
            for h in history
        ]
        return Response(data)


class AdvisorManualRecommendationView(APIView):
    """POST /api/advisor/clients/{client_id}/recommend/ — pousse une reco manuelle."""
    permission_classes = [IsAdvisorRole]

    def post(self, request, client_id):
        from apps.products.models import BankProduct
        advisor = get_object_or_404(BankAdvisor, user=request.user)
        client = get_object_or_404(Client, id=client_id, advisor=advisor)

        product_id = request.data.get('product_id')
        justification = request.data.get('justification', '').strip()

        if not product_id:
            return Response({'error': 'product_id est obligatoire.'}, status=status.HTTP_400_BAD_REQUEST)
        if not justification:
            return Response({'error': 'La justification est obligatoire.'}, status=status.HTTP_400_BAD_REQUEST)

        product = get_object_or_404(BankProduct, id=product_id, is_active=True)

        reco = Recommendation.objects.create(
            client=client,
            product=product,
            score_relevance=1.0,
            justification=justification,
            statut='pending',
        )

        return Response({
            'id': reco.id,
            'product': product.nom,
            'justification': reco.justification,
            'statut': reco.statut,
            'date_generation': reco.date_generation,
        }, status=status.HTTP_201_CREATED)


class AdvisorPortfolioStatsView(APIView):
    """GET /api/advisor/stats/ — KPIs sur le portefeuille du conseiller connecté."""
    permission_classes = [IsAdvisorRole]

    def get(self, request):
        try:
            advisor = request.user.advisor_profile
        except BankAdvisor.DoesNotExist:
            return Response(
                {"detail": "Profil conseiller introuvable."},
                status=status.HTTP_404_NOT_FOUND,
            )

        clients_qs = Client.objects.filter(advisor=advisor).select_related(
            'user', 'financial_profile__segment'
        )

        total_clients = clients_qs.count()
        active_clients = clients_qs.filter(user__is_active=True).count()

        # Distribution par segment K-Means
        segments_qs = (
            FinancialProfile.objects
            .filter(client__advisor=advisor, segment__isnull=False)
            .values('segment__label')
            .annotate(count=Count('segment'))
        )
        segments_distribution = {
            item['segment__label']: item['count'] for item in segments_qs
        }

        # Distribution par tolérance au risque
        risk_qs = (
            FinancialProfile.objects
            .filter(client__advisor=advisor)
            .values('tolerance_risque')
            .annotate(count=Count('tolerance_risque'))
        )
        risk_distribution = {
            item['tolerance_risque']: item['count'] for item in risk_qs
        }

        # Recommandations sur tout le portefeuille
        reco_qs = Recommendation.objects.filter(client__advisor=advisor)
        reco_total = reco_qs.count()
        reco_by_status_qs = reco_qs.values('statut').annotate(count=Count('statut'))
        reco_by_status = {item['statut']: item['count'] for item in reco_by_status_qs}

        accepted = reco_by_status.get('accepted', 0)
        rejected = reco_by_status.get('rejected', 0)
        pending = reco_by_status.get('pending', 0)
        feedback_total = accepted + rejected
        acceptance_rate = (accepted / feedback_total * 100) if feedback_total else 0.0

        return Response({
            "advisor": {
                "matricule": advisor.matricule,
                "branch": advisor.branch,
            },
            "total_clients": total_clients,
            "active_clients": active_clients,
            "segments_distribution": segments_distribution,
            "risk_distribution": risk_distribution,
            "recommendations": {
                "total_generated": reco_total,
                "pending": pending,
                "accepted": accepted,
                "rejected": rejected,
                "acceptance_rate": round(acceptance_rate, 2),
            },
        })


class AdminStatsView(APIView):
    permission_classes = [IsAdminRole]

    def get(self, request):
        cache_key = "admin_dashboard_stats"
        cached_stats = cache.get(cache_key)
        if cached_stats:
            return Response(cached_stats)

        now = timezone.now()
        last_30d = now - timezone.timedelta(days=30)

        # Users
        users_total = User.objects.count()
        users_by_role_qs = User.objects.values('role').annotate(count=Count('role'))
        users_active_30d = User.objects.filter(last_login__gte=last_30d).count()
        users_locked = User.objects.filter(lockout_until__gt=now).count()
        
        users_by_role = {item['role']: item['count'] for item in users_by_role_qs}

        # Products
        from apps.products.models import BankProduct
        products_total = BankProduct.objects.count()
        products_active = BankProduct.objects.filter(is_active=True).count()
        products_by_type_qs = BankProduct.objects.values('type').annotate(count=Count('type'))
        
        products_by_type = {item['type']: item['count'] for item in products_by_type_qs}

        # Recommendations
        recommendations_total = Recommendation.objects.count()
        recommendations_by_status_qs = Recommendation.objects.values('statut').annotate(count=Count('statut'))
        
        recommendations_by_status = {item['statut']: item['count'] for item in recommendations_by_status_qs}
        
        accepted_count = Recommendation.objects.filter(statut='accepted').count()
        rejected_count = Recommendation.objects.filter(statut='rejected').count()
        total_feedback = accepted_count + rejected_count
        acceptance_rate = (accepted_count / total_feedback * 100) if total_feedback > 0 else 0

        # Segments
        segments_total = ClientSegment.objects.count()
        segments_distribution_qs = FinancialProfile.objects.values('segment__label').annotate(count=Count('segment')).exclude(segment__isnull=True)
        
        segments_distribution = {item['segment__label']: item['count'] for item in segments_distribution_qs}

        # Top Products
        top_products = Recommendation.objects.values('product__id', 'product__nom').annotate(count=Count('product')).order_by('-count')[:5]

        stats = {
            "users": {
                "total": users_total,
                "by_role": users_by_role,
                "active_last_30d": users_active_30d,
                "locked": users_locked
            },
            "products": {
                "total": products_total,
                "active": products_active,
                "by_type": products_by_type
            },
            "recommendations": {
                "total_generated": recommendations_total,
                "by_status": recommendations_by_status,
                "acceptance_rate": round(acceptance_rate, 2)
            },
            "segments": {
                "total": segments_total,
                "distribution": segments_distribution
            },
            "top_recommended_products": [
                {"product_id": item['product__id'], "nom": item['product__nom'], "count": item['count']}
                for item in top_products
            ]
        }

        # Credit applications
        from apps.credits.models import CreditApplication
        credit_total = CreditApplication.objects.count()
        credit_pending = CreditApplication.objects.filter(status='pending').count()
        credit_approved = CreditApplication.objects.filter(status='approved').count()
        credit_rejected = CreditApplication.objects.filter(status='rejected').count()

        stats = {
            "users": {
                "total": users_total,
                "by_role": users_by_role,
                "active_last_30d": users_active_30d,
                "locked": users_locked
            },
            "products": {
                "total": products_total,
                "active": products_active,
                "by_type": products_by_type
            },
            "recommendations": {
                "total_generated": recommendations_total,
                "by_status": recommendations_by_status,
                "acceptance_rate": round(acceptance_rate, 2)
            },
            "segments": {
                "total": segments_total,
                "distribution": segments_distribution
            },
            "top_recommended_products": [
                {"product_id": item['product__id'], "nom": item['product__nom'], "count": item['count']}
                for item in top_products
            ],
            "credit_applications": {
                "total": credit_total,
                "pending": credit_pending,
                "approved": credit_approved,
                "rejected": credit_rejected,
            },
        }

        # TTL court : le dashboard admin fait du polling toutes les 30 s (temps réel)
        cache.set(cache_key, stats, 30)
        return Response(stats)


# --- API GESTION UTILISATEURS (Admin) ---

from rest_framework import filters
from apps.accounts.serializers import (
    UserListSerializer, CreateUserSerializer,
    UpdateUserSerializer, ChangeRoleSerializer, AuditLogSerializer
)
from apps.accounts.models import Administrator, AuditLog, LoginHistory, ClientNote
from apps.accounts.utils import generate_temp_password, send_account_creation_email, send_account_activated_email
from rest_framework.pagination import PageNumberPagination


class UserPagination(PageNumberPagination):
    page_size = 10


class AdminUserListView(generics.ListAPIView):
    """GET /api/admin/users/ — liste tous les utilisateurs"""
    serializer_class = UserListSerializer
    permission_classes = [IsAdminRole]
    pagination_class = UserPagination

    def get_queryset(self):
        qs = User.objects.select_related(
            'client_profile', 'advisor_profile'
        ).order_by('-created_at')

        role = self.request.query_params.get('role')
        if role:
            qs = qs.filter(role=role)

        search = self.request.query_params.get('search')
        if search:
            qs = qs.filter(
                Q(username__icontains=search) | Q(email__icontains=search)
            )

        is_active = self.request.query_params.get('is_active')
        if is_active is not None:
            qs = qs.filter(is_active=is_active.lower() == 'true')

        return qs


class AdminUsersExportView(View):
    """GET /api/admin/users/export/csv/ — exporte les utilisateurs filtrés en CSV"""

    def get(self, request):
        if not request.user.is_authenticated or getattr(request.user, 'role', None) != 'admin':
            return HttpResponse(status=403)

        qs = User.objects.select_related('client_profile', 'advisor_profile').order_by('-created_at')

        role = request.GET.get('role')
        if role:
            qs = qs.filter(role=role)

        search = request.GET.get('search')
        if search:
            qs = qs.filter(Q(username__icontains=search) | Q(email__icontains=search))

        is_active = request.GET.get('is_active')
        if is_active is not None:
            qs = qs.filter(is_active=is_active.lower() == 'true')

        response = HttpResponse(content_type='text/csv; charset=utf-8-sig')
        response['Content-Disposition'] = 'attachment; filename="utilisateurs_bankreco.csv"'

        writer = csv.writer(response)
        writer.writerow(['Nom d\'utilisateur', 'Email', 'Rôle', 'Statut', 'Créé le'])
        for user in qs:
            writer.writerow([
                user.username,
                user.email,
                user.get_role_display(),
                'Actif' if user.is_active else 'Inactif',
                user.created_at.strftime('%d/%m/%Y %H:%M'),
            ])

        return response


class AdminUserCreateView(APIView):
    """POST /api/admin/users/create/ — crée un client ou un conseiller"""
    permission_classes = [IsAdminRole]

    def post(self, request):
        serializer = CreateUserSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        data = serializer.validated_data
        temp_password = generate_temp_password()

        user = User.objects.create_user(
            email=data['email'],
            username=data['username'],
            password=temp_password,
            role=data['role'],
            must_change_password=True,
        )

        if data['role'] in ('client', 'client_societe'):
            from apps.accounts.models import Client as ClientModel
            client = ClientModel.objects.create(user=user, telephone=data.get('telephone', ''))

            # Save optional company profile fields
            company_updates = {}
            for field in ['company_age_years', 'annual_revenue', 'employee_count', 'primary_need']:
                val = data.get(field)
                if val is not None and val != '':
                    setattr(client, field, val)
                    company_updates[field] = val
            sector_id = data.get('sector_id')
            if sector_id:
                try:
                    from apps.credits.models import Sector
                    client.sector = Sector.objects.get(pk=sector_id)
                    company_updates['sector'] = client.sector
                except Exception:
                    pass
            if company_updates:
                client.save(update_fields=list(company_updates.keys()))

            if data['role'] == 'client':
                individual_updates = {}
                for field in ['date_naissance', 'situation_familiale', 'situation_pro', 'revenus_net', 'nb_enfants']:
                    val = data.get(field)
                    if val is not None and val != '':
                        setattr(client, field, val)
                        individual_updates[field] = val
                if individual_updates:
                    client.save(update_fields=list(individual_updates.keys()))
        elif data['role'] == 'advisor':
            BankAdvisor.objects.create(
                user=user,
                matricule=data['matricule'],
                branch=data['branch'],
            )
        elif data['role'] == 'admin':
            Administrator.objects.create(user=user)

        AuditLog.objects.create(
            admin=request.user,
            action='create_user',
            target_user=user.username,
            detail=f"Rôle : {user.get_role_display()} | Email : {user.email}",
        )

        email_sent = True
        email_error = None
        try:
            send_account_creation_email(user, temp_password)
        except Exception as _email_exc:
            import logging
            logging.getLogger(__name__).error("Email sending failed: %s", _email_exc, exc_info=True)
            email_sent = False
            email_error = str(_email_exc)

        response_data = UserListSerializer(user).data
        response_data['temp_password'] = temp_password
        response_data['email_sent'] = email_sent
        if email_error:
            response_data['email_error'] = email_error

        return Response(response_data, status=status.HTTP_201_CREATED)


class AdminUserDetailView(generics.RetrieveAPIView):
    """GET /api/admin/users/{id}/ — détail d'un utilisateur"""
    serializer_class = UserListSerializer
    permission_classes = [IsAdminRole]
    queryset = User.objects.select_related('client_profile', 'advisor_profile')


class AdminUserUpdateView(generics.UpdateAPIView):
    """PUT/PATCH /api/admin/users/{id}/update/ — modifier username ou statut"""
    serializer_class = UpdateUserSerializer
    permission_classes = [IsAdminRole]
    queryset = User.objects.all()

    def perform_update(self, serializer):
        user = serializer.save()
        AuditLog.objects.create(
            admin=self.request.user,
            action='toggle_active',
            target_user=user.username,
            detail=f"Mise à jour : is_active={user.is_active}",
        )


class AdminUserToggleView(APIView):
    """POST /api/admin/users/{id}/toggle/ — activer ou désactiver"""
    permission_classes = [IsAdminRole]

    def post(self, request, pk):
        user = get_object_or_404(User, pk=pk)
        
        import logging
        logging.getLogger(__name__).info(f"Toggle request for user {user.username}. Current is_active: {user.is_active}")
        
        if user == request.user:
            return Response(
                {"detail": "Vous ne pouvez pas modifier votre propre compte."},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Si un état explicite est fourni, on l'utilise, sinon on inverse l'état actuel
        explicit_active = request.data.get('is_active')
        if explicit_active is not None:
            if isinstance(explicit_active, str):
                target_state = explicit_active.lower() == 'true'
            else:
                target_state = bool(explicit_active)
        else:
            target_state = not user.is_active
        
        if target_state:
            user.unlock()  # Réinitialise les tentatives et active le compte
            
            # Debug log
            user.refresh_from_db()
            logging.getLogger(__name__).info(f"User {user.username} activated. New is_active: {user.is_active}")
            
            try:
                send_account_activated_email(user)
            except Exception as e:
                logging.getLogger(__name__).error("Email activation failed: %s", e)
            action_label = "activé"
        else:
            user.is_active = False
            user.save(update_fields=['is_active'])
            action_label = "désactivé"

        AuditLog.objects.create(
            admin=request.user,
            action='toggle_active',
            target_user=user.username,
            detail=f"Compte {action_label}",
        )

        return Response({
            "id": user.id,
            "username": user.username,
            "is_active": user.is_active,
            "detail": f"Compte {action_label}."
        })


class AdminUserDeleteView(APIView):
    """DELETE /api/admin/users/{id}/delete/ — suppression définitive"""
    permission_classes = [IsAdminRole]

    def delete(self, request, pk):
        user = get_object_or_404(User, pk=pk)
        if user == request.user:
            return Response(
                {"detail": "Vous ne pouvez pas supprimer votre propre compte."},
                status=status.HTTP_400_BAD_REQUEST
            )

        AuditLog.objects.create(
            admin=request.user,
            action='delete_user',
            target_user=user.username,
            detail=f"Email supprimé : {user.email}",
        )
        user.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class AdminUserChangeRoleView(APIView):
    """POST /api/admin/users/{id}/change-role/ — changer le rôle"""
    permission_classes = [IsAdminRole]

    def post(self, request, pk):
        user = get_object_or_404(User, pk=pk)
        if user == request.user:
            return Response(
                {"detail": "Vous ne pouvez pas changer votre propre rôle."},
                status=status.HTTP_400_BAD_REQUEST
            )

        serializer = ChangeRoleSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        data = serializer.validated_data
        old_role = user.get_role_display()
        new_role = data['new_role']

        user.role = new_role
        user.is_staff = (new_role == 'admin')
        user.save()

        if new_role in ('client', 'client_societe') and not hasattr(user, 'client_profile'):
            from apps.accounts.models import Client as ClientModel
            ClientModel.objects.create(user=user)
        elif new_role == 'advisor' and not hasattr(user, 'advisor_profile'):
            BankAdvisor.objects.create(
                user=user,
                matricule=data['matricule'],
                branch=data['branch'],
            )
        elif new_role == 'admin' and not hasattr(user, 'admin_profile'):
            Administrator.objects.create(user=user)

        AuditLog.objects.create(
            admin=request.user,
            action='change_role',
            target_user=user.username,
            detail=f"{old_role} → {user.get_role_display()}",
        )

        return Response({
            "id": user.id,
            "username": user.username,
            "role": user.role,
            "detail": f"Rôle changé : {old_role} → {user.get_role_display()}"
        })


class AdminAdvisorListView(APIView):
    """GET /api/admin/advisors/ — liste compacte des conseillers (pour assignation)."""
    permission_classes = [IsAdminRole]

    def get(self, request):
        advisors = BankAdvisor.objects.select_related('user').order_by('user__username')
        data = [
            {
                "id": a.id,
                "username": a.user.username,
                "email": a.user.email,
                "matricule": a.matricule,
                "branch": a.branch,
                "clients_count": a.clients.count(),
            }
            for a in advisors
        ]
        return Response(data)


class AdminAssignAdvisorView(APIView):
    """
    POST /api/admin/users/{pk}/assign-advisor/
    Body: { "advisor_id": <id> | null }
    Assigne (ou retire) le conseiller d'un client.
    """
    permission_classes = [IsAdminRole]

    def post(self, request, pk):
        user = get_object_or_404(User, pk=pk)
        if user.role not in ('client', 'client_societe'):
            return Response(
                {"detail": "Seul un client peut être assigné à un conseiller."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            client = user.client_profile
        except Client.DoesNotExist:
            return Response(
                {"detail": "Profil client introuvable."},
                status=status.HTTP_404_NOT_FOUND,
            )

        advisor_id = request.data.get('advisor_id')
        if advisor_id is None or advisor_id == '':
            old = client.advisor.user.username if client.advisor else None
            client.advisor = None
            client.save(update_fields=['advisor'])
            AuditLog.objects.create(
                admin=request.user,
                action='change_role',
                target_user=user.username,
                detail=f"Conseiller retiré (était : {old})",
            )
            return Response({"detail": "Conseiller retiré.", "advisor": None})

        try:
            advisor = BankAdvisor.objects.select_related('user').get(pk=advisor_id)
        except BankAdvisor.DoesNotExist:
            return Response(
                {"advisor_id": "Conseiller introuvable."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        old = client.advisor.user.username if client.advisor else None
        client.advisor = advisor
        client.save(update_fields=['advisor'])

        AuditLog.objects.create(
            admin=request.user,
            action='change_role',
            target_user=user.username,
            detail=f"Conseiller assigné : {advisor.user.username} (était : {old or '—'})",
        )

        return Response({
            "detail": f"Conseiller {advisor.user.username} assigné.",
            "advisor": {
                "id": advisor.id,
                "username": advisor.user.username,
                "branch": advisor.branch,
            },
        })


class AdminAuditLogView(generics.ListAPIView):
    """GET /api/admin/audit-logs/ — journal d'audit"""
    serializer_class = AuditLogSerializer
    permission_classes = [IsAdminRole]
    pagination_class = UserPagination

    def get_queryset(self):
        qs = AuditLog.objects.select_related('admin').order_by('-timestamp')
        action = self.request.query_params.get('action')
        if action:
            qs = qs.filter(action=action)
        date_from = self.request.query_params.get('date_from')
        if date_from:
            qs = qs.filter(timestamp__date__gte=date_from)
        date_to = self.request.query_params.get('date_to')
        if date_to:
            qs = qs.filter(timestamp__date__lte=date_to)
        admin_search = self.request.query_params.get('admin')
        if admin_search:
            qs = qs.filter(admin__username__icontains=admin_search)
        return qs

    def delete(self, request, *args, **kwargs):
        AuditLog.objects.all().delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class AdminUserLoginHistoryView(APIView):
    """GET /api/admin/users/{pk}/login-history/ — 50 dernières connexions."""
    permission_classes = [IsAdminRole]

    def get(self, request, pk):
        get_object_or_404(User, pk=pk)
        history = LoginHistory.objects.filter(user_id=pk).order_by('-timestamp')[:50]
        data = [
            {
                'id': h.id,
                'ip_address': h.ip_address,
                'user_agent': h.user_agent,
                'timestamp': h.timestamp.isoformat(),
                'success': h.success,
            }
            for h in history
        ]
        return Response(data)


# --- API DEMANDES DE CRÉDIT (Admin) ---

from apps.credits.models import CreditApplication
from apps.credits.serializers import AdminCreditApplicationSerializer


class AdminCreditApplicationsView(generics.ListAPIView):
    """GET /api/admin/credit-applications/ — liste toutes les demandes."""
    serializer_class = AdminCreditApplicationSerializer
    permission_classes = [IsAdminRole]
    pagination_class = UserPagination

    def get_queryset(self):
        qs = CreditApplication.objects.select_related(
            'company__user', 'company__sector', 'offer'
        ).order_by('-created_at')

        status_filter = self.request.query_params.get('status')
        if status_filter:
            qs = qs.filter(status=status_filter)

        search = self.request.query_params.get('search')
        if search:
            qs = qs.filter(
                Q(company__user__username__icontains=search) |
                Q(company__user__email__icontains=search) |
                Q(offer__title__icontains=search)
            )

        return qs


class AdminCreditApplicationStatusView(APIView):
    """PATCH /api/admin/credit-applications/{pk}/ — approuver ou rejeter."""
    permission_classes = [IsAdminRole]

    def patch(self, request, pk):
        application = get_object_or_404(CreditApplication, pk=pk)
        new_status = request.data.get('status')
        if new_status not in ('pending', 'approved', 'rejected'):
            return Response(
                {'detail': 'Statut invalide. Valeurs acceptées : pending, approved, rejected.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        application.status = new_status
        application.save(update_fields=['status'])
        return Response(AdminCreditApplicationSerializer(application).data)


# --- API OFFRES DE CRÉDIT (Admin CRUD) ---

from apps.credits.models import CreditOffer, Sector
from apps.credits.serializers import CreditOfferSerializer, CreditOfferWriteSerializer, SectorSerializer


class AdminCreditOfferListCreateView(APIView):
    """GET /api/admin/credit-offers/ — liste | POST — créer."""
    permission_classes = [IsAdminRole]

    def get(self, request):
        offers = CreditOffer.objects.prefetch_related('sectors').all()
        return Response(CreditOfferSerializer(offers, many=True).data)

    def post(self, request):
        ser = CreditOfferWriteSerializer(data=request.data)
        if ser.is_valid():
            offer = ser.save()
            title_str = offer.title.get('fr', 'N/A') if isinstance(offer.title, dict) else offer.title
            AuditLog.objects.create(
                admin=request.user, action='create_product', target_user='',
                detail=f"Offre de crédit créée : {title_str}",
            )
            return Response(CreditOfferSerializer(offer).data, status=status.HTTP_201_CREATED)
        return Response(ser.errors, status=status.HTTP_400_BAD_REQUEST)


class AdminCreditOfferDetailView(APIView):
    """GET/PATCH/DELETE /api/admin/credit-offers/{pk}/."""
    permission_classes = [IsAdminRole]

    def get(self, request, pk):
        offer = get_object_or_404(CreditOffer.objects.prefetch_related('sectors'), pk=pk)
        return Response(CreditOfferSerializer(offer).data)

    def patch(self, request, pk):
        offer = get_object_or_404(CreditOffer, pk=pk)
        ser = CreditOfferWriteSerializer(offer, data=request.data, partial=True)
        if ser.is_valid():
            offer = ser.save()
            title_str = offer.title.get('fr', 'N/A') if isinstance(offer.title, dict) else offer.title
            AuditLog.objects.create(
                admin=request.user, action='update_product', target_user='',
                detail=f"Offre de crédit modifiée : {title_str}",
            )
            return Response(CreditOfferSerializer(offer).data)
        return Response(ser.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        offer = get_object_or_404(CreditOffer, pk=pk)
        title = offer.title
        offer.delete()
        title_str = title.get('fr', 'N/A') if isinstance(title, dict) else title
        AuditLog.objects.create(
            admin=request.user, action='delete_product', target_user='',
            detail=f"Offre de crédit supprimée : {title_str}",
        )
        return Response(status=status.HTTP_204_NO_CONTENT)


class AdminSectorListCreateView(APIView):
    """GET /api/admin/sectors/ — liste | POST — créer."""
    permission_classes = [IsAdminRole]

    def get(self, request):
        return Response(SectorSerializer(Sector.objects.all(), many=True).data)

    def post(self, request):
        ser = SectorSerializer(data=request.data)
        if ser.is_valid():
            return Response(SectorSerializer(ser.save()).data, status=status.HTTP_201_CREATED)
        return Response(ser.errors, status=status.HTTP_400_BAD_REQUEST)


class AdminSectorDetailView(APIView):
    """PATCH/DELETE /api/admin/sectors/{pk}/."""
    permission_classes = [IsAdminRole]

    def patch(self, request, pk):
        sector = get_object_or_404(Sector, pk=pk)
        ser = SectorSerializer(sector, data=request.data, partial=True)
        if ser.is_valid():
            return Response(SectorSerializer(ser.save()).data)
        return Response(ser.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        get_object_or_404(Sector, pk=pk).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
