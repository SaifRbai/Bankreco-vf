from django.urls import path
from .views import (
    BankProductListView,
    BankProductCreateView,
    BankProductDetailView,
    BankProductUpdateView,
    BankProductDeleteView
)

urlpatterns = [
    path('', BankProductListView.as_view(), name='product-list'),
    path('create/', BankProductCreateView.as_view(), name='product-create'),
    path('<int:pk>/', BankProductDetailView.as_view(), name='product-detail'),
    path('<int:pk>/update/', BankProductUpdateView.as_view(), name='product-update'),
    path('<int:pk>/delete/', BankProductDeleteView.as_view(), name='product-delete'),
]
