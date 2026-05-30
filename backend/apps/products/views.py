from rest_framework import generics, permissions, status
from rest_framework.response import Response
from .models import BankProduct
from .serializers import BankProductSerializer
from .permissions import IsAdminRole
from apps.accounts.models import AuditLog

class BankProductListView(generics.ListAPIView):
    serializer_class = BankProductSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        queryset = BankProduct.objects.all()
        include_inactive = self.request.query_params.get('include_inactive', 'false').lower() == 'true'
        
        if not (self.request.user.role == 'admin' and include_inactive):
            queryset = queryset.filter(is_active=True)
            
        product_type = self.request.query_params.get('type')
        if product_type:
            queryset = queryset.filter(type=product_type)
            
        ordering = self.request.query_params.get('ordering')
        if ordering:
            queryset = queryset.order_by(ordering)
            
        return queryset

class BankProductDetailView(generics.RetrieveAPIView):
    queryset = BankProduct.objects.all()
    serializer_class = BankProductSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        if self.request.user.role == 'admin':
            return BankProduct.objects.all()
        return BankProduct.objects.filter(is_active=True)

class BankProductCreateView(generics.CreateAPIView):
    serializer_class = BankProductSerializer
    permission_classes = [IsAdminRole]

    def perform_create(self, serializer):
        product = serializer.save()
        AuditLog.objects.create(
            admin=self.request.user,
            action='create_product',
            target_user='N/A',
            detail=f"Produit créé : {product.nom} (ID: {product.id})"
        )

class BankProductUpdateView(generics.UpdateAPIView):
    queryset = BankProduct.objects.all()
    serializer_class = BankProductSerializer
    permission_classes = [IsAdminRole]

    TRACKED_FIELDS = ['nom', 'type', 'taux_interet', 'description', 'conditions', 'cible_profil', 'is_active']
    LONG_TEXT_FIELDS = {'description', 'conditions'}

    def perform_update(self, serializer):
        before = BankProduct.objects.filter(pk=serializer.instance.pk).values(*self.TRACKED_FIELDS).first() or {}
        product = serializer.save()

        changes = []
        for field in self.TRACKED_FIELDS:
            old = before.get(field)
            new = getattr(product, field)
            if old == new:
                continue
            if field in self.LONG_TEXT_FIELDS:
                changes.append(f"{field} modifié")
            else:
                changes.append(f"{field}: {old} → {new}")

        detail = f"Produit mis à jour : {product.nom} (ID: {product.id})"
        if changes:
            detail += " — " + " ; ".join(changes)
        else:
            detail += " — aucun changement"

        AuditLog.objects.create(
            admin=self.request.user,
            action='update_product',
            target_user='N/A',
            detail=detail,
        )

class BankProductDeleteView(generics.DestroyAPIView):
    queryset = BankProduct.objects.all()
    permission_classes = [IsAdminRole]

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.is_active = False
        instance.save()
        
        AuditLog.objects.create(
            admin=self.request.user,
            action='delete_product',
            target_user='N/A',
            detail=f"Produit supprimé (soft delete) : {instance.nom} (ID: {instance.id})"
        )
        
        return Response(status=status.HTTP_204_NO_CONTENT)
