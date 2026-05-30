from django.contrib import admin
from .models import FinancialProfile


@admin.register(FinancialProfile)
class FinancialProfileAdmin(admin.ModelAdmin):
    list_display = ('client', 'tolerance_risque', 'capacite_epargne', 'charges_mensuelles', 'updated_at')
    list_filter = ('tolerance_risque',)
    search_fields = ('client__user__username',)
