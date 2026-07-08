from rest_framework import generics, permissions, status
from rest_framework.response import Response
from .models import BankProduct
from .serializers import BankProductSerializer
from .permissions import IsAdminRole
from apps.accounts.models import AuditLog

class BankProductListView(generics.ListAPIView):
    serializer_class = BankProductSerializer
    permission_classes = [permissions.IsAuthenticated]
    pagination_class = None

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
        # Ensure 'nom' is treated as a string for logging
        nom_str = str(product.nom.get('fr', 'N/A')) if isinstance(product.nom, dict) else str(product.nom)
        AuditLog.objects.create(
            admin=self.request.user,
            action='create_product',
            target_user='',
            detail=f"Produit créé : {nom_str} (ID: {product.id})"
        )

class BankProductUpdateView(generics.UpdateAPIView):
    queryset = BankProduct.objects.all()
    serializer_class = BankProductSerializer
    permission_classes = [IsAdminRole]

    TRACKED_FIELDS = ['nom', 'type', 'taux_interet', 'description', 'conditions', 'cible_profil', 'is_active']
    LONG_TEXT_FIELDS = {'description', 'conditions'}
    # Fields that store multilingual dicts — display only the French label
    MULTILANG_FIELDS = {'nom', 'cible_profil'}

    @staticmethod
    def _readable(value):
        """Return a human-readable string from a multilingual dict or plain value."""
        if isinstance(value, dict):
            return value.get('fr') or value.get('en') or next(iter(value.values()), '') or str(value)
        return str(value) if value is not None else ''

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
            elif field in self.MULTILANG_FIELDS:
                old_str = self._readable(old)
                new_str = self._readable(new)
                changes.append(f"{field}: {old_str} → {new_str}")
            else:
                changes.append(f"{field}: {old} → {new}")

        nom_str = str(product.nom.get('fr', 'N/A')) if isinstance(product.nom, dict) else str(product.nom)
        detail = f"Produit mis à jour : {nom_str} (ID: {product.id})"
        if changes:
            detail += " — " + " ; ".join(changes)
        else:
            detail += " — aucun changement"

        AuditLog.objects.create(
            admin=self.request.user,
            action='update_product',
            target_user='',
            detail=detail,
        )

class BankProductDeleteView(generics.DestroyAPIView):
    queryset = BankProduct.objects.all()
    permission_classes = [IsAdminRole]

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        
        nom_str = str(instance.nom.get('fr', 'N/A')) if isinstance(instance.nom, dict) else str(instance.nom)
        
        instance.delete()
        
        AuditLog.objects.create(
            admin=self.request.user,
            action='delete_product',
            target_user='',
            detail=f"Produit supprimé définitivement : {nom_str} (ID: {instance.id})"
        )
        
        return Response(status=status.HTTP_204_NO_CONTENT)
