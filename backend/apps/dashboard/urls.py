from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.home, name='home'),
    path('admin/', views.admin_dashboard, name='admin_dashboard'),
    path('client/', views.client_dashboard, name='client_dashboard'),
    path('advisor/', views.advisor_dashboard, name='advisor_dashboard'),
]
