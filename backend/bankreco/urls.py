from django.contrib import admin
from django.urls import path, include
from rest_framework.permissions import AllowAny
from rest_framework_simplejwt.views import TokenRefreshView, TokenVerifyView
from drf_spectacular.views import (
    SpectacularAPIView, SpectacularSwaggerView, SpectacularRedocView,
)
from apps.accounts.serializers_jwt import BankRecoTokenObtainPairView
from apps.accounts.api_views import ChangePasswordAPIView, RegisterAPIView

urlpatterns = [
    path('django-admin/', admin.site.urls),
    path('auth/', include('apps.accounts.urls')),
    # API JWT
    path('api/auth/token/', BankRecoTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/auth/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/auth/token/verify/', TokenVerifyView.as_view(), name='token_verify'),
    path('api/auth/change-password/', ChangePasswordAPIView.as_view(), name='api_change_password'),
    path('api/auth/register/', RegisterAPIView.as_view(), name='api_register'),
    path('api/auth/', include('apps.accounts.urls_password_reset')),
    path('dashboard/', include('apps.dashboard.urls')),
    path('api/profile/', include('apps.profiles.urls')),
    path('api/products/', include('apps.products.urls')),
    path('api/', include('apps.credits.urls')),
    path('api/recommendations/', include('apps.recommendations.urls')),
    path('api/advisor/', include('apps.dashboard.advisor_urls')),
    path('api/admin/', include('apps.dashboard.admin_urls')),
    # OpenAPI / Swagger / Redoc (public for PFE demo)
    path('api/schema/', SpectacularAPIView.as_view(permission_classes=[AllowAny]), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema', permission_classes=[AllowAny]), name='swagger-ui'),
    path('api/redoc/', SpectacularRedocView.as_view(url_name='schema', permission_classes=[AllowAny]), name='redoc'),
    path('', include('apps.accounts.urls_root')),
]
