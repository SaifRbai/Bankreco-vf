from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from apps.accounts.models import User, Client, BankAdvisor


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
    context = {
        'total_users': User.objects.count(),
        'total_clients': Client.objects.count(),
        'total_advisors': BankAdvisor.objects.count(),
        'recent_users': User.objects.order_by('-created_at')[:5],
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

from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from django.shortcuts import get_object_or_404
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

        cache.set(cache_key, stats, 300)  # 5 minutes
        return Response(stats)


# --- API GESTION UTILISATEURS (Admin) ---

from rest_framework import filters
from apps.accounts.serializers import (
    UserListSerializer, CreateUserSerializer,
    UpdateUserSerializer, ChangeRoleSerializer, AuditLogSerializer
)
from apps.accounts.models import Administrator, AuditLog
from apps.accounts.utils import generate_temp_password, send_account_creation_email
from rest_framework.pagination import PageNumberPagination


class UserPagination(PageNumberPagination):
    page_size = 20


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

        if data['role'] == 'client':
            from apps.accounts.models import Client as ClientModel
            ClientModel.objects.create(user=user, telephone=data.get('telephone', ''))
        elif data['role'] == 'advisor':
            BankAdvisor.objects.create(
                user=user,
                matricule=data['matricule'],
                branch=data['branch'],
            )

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
        response_data['temp_password'] = temp_password if not email_sent else None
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
        if user == request.user:
            return Response(
                {"detail": "Vous ne pouvez pas modifier votre propre compte."},
                status=status.HTTP_400_BAD_REQUEST
            )
        user.is_active = not user.is_active
        user.save(update_fields=['is_active'])

        action_label = "activé" if user.is_active else "désactivé"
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

        if new_role == 'client' and not hasattr(user, 'client_profile'):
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
        if user.role != 'client':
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
        return qs
