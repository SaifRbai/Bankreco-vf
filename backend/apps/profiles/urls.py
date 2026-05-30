from django.urls import path
from .views import ProfileMeView, QuestionnaireView

urlpatterns = [
    path('me/', ProfileMeView.as_view(), name='profile-me'),
    path('questionnaire/', QuestionnaireView.as_view(), name='profile-questionnaire'),
]
