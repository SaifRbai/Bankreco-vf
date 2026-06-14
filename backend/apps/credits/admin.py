from django.contrib import admin
from .models import Sector, CreditOffer, OfferSector, CreditApplication


@admin.register(Sector)
class SectorAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    search_fields = ('name',)


class OfferSectorInline(admin.TabularInline):
    model = OfferSector
    extra = 1


@admin.register(CreditOffer)
class CreditOfferAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'target_need', 'interest_rate', 'min_amount', 'max_amount')
    list_filter = ('target_need',)
    search_fields = ('title',)
    inlines = [OfferSectorInline]


@admin.register(CreditApplication)
class CreditApplicationAdmin(admin.ModelAdmin):
    list_display = ('id', 'company', 'offer', 'requested_amount', 'status', 'created_at')
    list_filter = ('status',)
    search_fields = ('company__user__username', 'company__user__email', 'offer__title')
    readonly_fields = ('company', 'offer', 'requested_amount', 'requested_duration_months', 'message', 'created_at')
    list_editable = ('status',)
    ordering = ('-created_at',)
