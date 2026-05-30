from django.urls import path
from .views_password_reset import PasswordResetRequestView, PasswordResetConfirmView

urlpatterns = [
    path('password-reset/request/', PasswordResetRequestView.as_view(), name='password_reset_request'),
    path('password-reset/confirm/', PasswordResetConfirmView.as_view(), name='password_reset_confirm'),
]
