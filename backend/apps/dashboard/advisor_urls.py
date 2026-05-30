from django.urls import path
from .views import (
    AdvisorPortfolioView,
    AdvisorClientDetailView,
    AdvisorPortfolioStatsView,
)

urlpatterns = [
    path('portfolio/', AdvisorPortfolioView.as_view(), name='advisor-portfolio'),
    path('stats/', AdvisorPortfolioStatsView.as_view(), name='advisor-stats'),
    path('clients/<int:client_id>/', AdvisorClientDetailView.as_view(), name='advisor-client-detail'),
]
