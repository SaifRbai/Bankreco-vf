from django.urls import path
from .views import (
    AdminStatsView,
    AdminUserListView,
    AdminUserCreateView,
    AdminUserDetailView,
    AdminUserUpdateView,
    AdminUserToggleView,
    AdminUserDeleteView,
    AdminUserChangeRoleView,
    AdminAuditLogView,
    AdminAdvisorListView,
    AdminAssignAdvisorView,
)

urlpatterns = [
    # Statistiques
    path('statistics/', AdminStatsView.as_view(), name='admin-statistics'),

    # Gestion utilisateurs
    path('users/', AdminUserListView.as_view(), name='admin-user-list'),
    path('users/create/', AdminUserCreateView.as_view(), name='admin-user-create'),
    path('users/<int:pk>/', AdminUserDetailView.as_view(), name='admin-user-detail'),
    path('users/<int:pk>/update/', AdminUserUpdateView.as_view(), name='admin-user-update'),
    path('users/<int:pk>/toggle/', AdminUserToggleView.as_view(), name='admin-user-toggle'),
    path('users/<int:pk>/delete/', AdminUserDeleteView.as_view(), name='admin-user-delete'),
    path('users/<int:pk>/change-role/', AdminUserChangeRoleView.as_view(), name='admin-user-change-role'),
    path('users/<int:pk>/assign-advisor/', AdminAssignAdvisorView.as_view(), name='admin-user-assign-advisor'),

    # Conseillers (pour assignation)
    path('advisors/', AdminAdvisorListView.as_view(), name='admin-advisor-list'),

    # Journal d'audit
    path('audit-logs/', AdminAuditLogView.as_view(), name='admin-audit-logs'),
]
