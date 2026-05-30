from django.urls import path
from .views import RecommendationListView, RecommendationDetailView, ClientSegmentMeView, RecommendationFeedbackView

urlpatterns = [
    path('', RecommendationListView.as_view(), name='recommendation-list'),
    path('<int:pk>/', RecommendationDetailView.as_view(), name='recommendation-detail'),
    path('<int:pk>/feedback/', RecommendationFeedbackView.as_view(), name='recommendation-feedback'),
    path('segment/me/', ClientSegmentMeView.as_view(), name='client-segment-me'),
]
