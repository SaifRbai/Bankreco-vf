from django.contrib import admin
from .models import ClientSegment, Recommendation, SegmentHistory


@admin.register(ClientSegment)
class ClientSegmentAdmin(admin.ModelAdmin):
    list_display = ('label', 'description')


@admin.register(SegmentHistory)
class SegmentHistoryAdmin(admin.ModelAdmin):
    list_display = ('client', 'previous_segment', 'new_segment', 'changed_at')
    list_filter = ('new_segment',)
    search_fields = ('client__user__username',)


@admin.register(Recommendation)
class RecommendationAdmin(admin.ModelAdmin):
    list_display = ('client', 'product', 'score_relevance', 'statut', 'date_generation')
    list_filter = ('statut',)
    search_fields = ('client__user__username', 'product__nom')
