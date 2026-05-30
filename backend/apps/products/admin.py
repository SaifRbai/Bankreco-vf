from django.contrib import admin
from .models import BankProduct


@admin.register(BankProduct)
class BankProductAdmin(admin.ModelAdmin):
    list_display = ('nom', 'type', 'taux_interet', 'is_active', 'cible_profil')
    list_filter = ('type', 'is_active')
    search_fields = ('nom', 'conditions')
    list_editable = ('is_active',)
