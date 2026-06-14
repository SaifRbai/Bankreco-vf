from django.urls import path
from .views import (
    AdminStatsView,
    AdminUserListView,
    AdminUsersExportView,
    AdminUserCreateView,
    AdminUserDetailView,
    AdminUserUpdateView,
    AdminUserToggleView,
    AdminUserDeleteView,
    AdminUserChangeRoleView,
    AdminAuditLogView,
    AdminAdvisorListView,
    AdminAssignAdvisorView,
    AdminCreditApplicationsView,
    AdminCreditApplicationStatusView,
    AdminCreditOfferListCreateView,
    AdminCreditOfferDetailView,
    AdminSectorListCreateView,
    AdminSectorDetailView,
    AdminUserLoginHistoryView,
)

urlpatterns = [
    # Statistiques
    path('statistics/', AdminStatsView.as_view(), name='admin-statistics'),

    # Gestion utilisateurs
    path('users/', AdminUserListView.as_view(), name='admin-user-list'),
    path('users/export/csv/', AdminUsersExportView.as_view(), name='admin-users-export-csv'),
    path('users/create/', AdminUserCreateView.as_view(), name='admin-user-create'),
    path('users/<int:pk>/', AdminUserDetailView.as_view(), name='admin-user-detail'),
    path('users/<int:pk>/update/', AdminUserUpdateView.as_view(), name='admin-user-update'),
    path('users/<int:pk>/toggle/', AdminUserToggleView.as_view(), name='admin-user-toggle'),
    path('users/<int:pk>/delete/', AdminUserDeleteView.as_view(), name='admin-user-delete'),
    path('users/<int:pk>/change-role/', AdminUserChangeRoleView.as_view(), name='admin-user-change-role'),
    path('users/<int:pk>/assign-advisor/', AdminAssignAdvisorView.as_view(), name='admin-user-assign-advisor'),
    path('users/<int:pk>/login-history/', AdminUserLoginHistoryView.as_view(), name='admin-user-login-history'),

    # Conseillers (pour assignation)
    path('advisors/', AdminAdvisorListView.as_view(), name='admin-advisor-list'),

    # Journal d'audit
    path('audit-logs/', AdminAuditLogView.as_view(), name='admin-audit-logs'),

    # Demandes de crédit
    path('credit-applications/', AdminCreditApplicationsView.as_view(), name='admin-credit-applications'),
    path('credit-applications/<int:pk>/', AdminCreditApplicationStatusView.as_view(), name='admin-credit-application-detail'),

    # Offres de crédit (CRUD admin)
    path('credit-offers/', AdminCreditOfferListCreateView.as_view(), name='admin-credit-offers'),
    path('credit-offers/<int:pk>/', AdminCreditOfferDetailView.as_view(), name='admin-credit-offer-detail'),

    # Secteurs (CRUD admin)
    path('sectors/', AdminSectorListCreateView.as_view(), name='admin-sectors'),
    path('sectors/<int:pk>/', AdminSectorDetailView.as_view(), name='admin-sector-detail'),
]
