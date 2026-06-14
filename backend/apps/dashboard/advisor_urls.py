from django.urls import path
from .views import (
    AdvisorPortfolioView,
    AdvisorClientDetailView,
    AdvisorPortfolioStatsView,
    AdvisorClientNoteListCreateView,
    AdvisorClientNoteDeleteView,
    AdvisorManualRecommendationView,
    AdvisorClientSegmentHistoryView,
)

urlpatterns = [
    path('portfolio/', AdvisorPortfolioView.as_view(), name='advisor-portfolio'),
    path('stats/', AdvisorPortfolioStatsView.as_view(), name='advisor-stats'),
    path('clients/<int:client_id>/', AdvisorClientDetailView.as_view(), name='advisor-client-detail'),
    path('clients/<int:client_id>/notes/', AdvisorClientNoteListCreateView.as_view(), name='advisor-client-notes'),
    path('clients/<int:client_id>/notes/<int:note_id>/', AdvisorClientNoteDeleteView.as_view(), name='advisor-client-note-delete'),
    path('clients/<int:client_id>/recommend/', AdvisorManualRecommendationView.as_view(), name='advisor-manual-recommend'),
    path('clients/<int:client_id>/segment-history/', AdvisorClientSegmentHistoryView.as_view(), name='advisor-client-segment-history'),
]
