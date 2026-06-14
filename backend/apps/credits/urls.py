from django.urls import path
from .views import (
    SectorListView,
    CompanyProfileView,
    RecommendedOffersView,
    SimulateOfferView,
    ApplyForOfferView,
)

urlpatterns = [
    path('sectors/', SectorListView.as_view(), name='sector-list'),
    path('credits/company-profile/', CompanyProfileView.as_view(), name='company-profile'),
    path('credit-offers/recommended', RecommendedOffersView.as_view(), name='credit-offers-recommended'),
    path('credit-offers/<int:pk>/simulate', SimulateOfferView.as_view(), name='credit-offer-simulate'),
    path('credit-offers/<int:pk>/apply', ApplyForOfferView.as_view(), name='credit-offer-apply'),
]
