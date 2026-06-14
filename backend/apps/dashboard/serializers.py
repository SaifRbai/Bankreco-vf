from rest_framework import serializers
from apps.accounts.models import Client, User
from apps.profiles.models import FinancialProfile
from apps.recommendations.models import Recommendation


class UserNestedSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['username', 'email', 'is_active']


class ClientSummarySerializer(serializers.ModelSerializer):
    user = UserNestedSerializer(read_only=True)
    segment_label = serializers.SerializerMethodField()
    nb_recommandations_pending = serializers.SerializerMethodField()
    nb_recommandations_total = serializers.SerializerMethodField()
    nb_recommandations_accepted = serializers.SerializerMethodField()
    nb_recommandations_rejected = serializers.SerializerMethodField()
    acceptance_rate = serializers.SerializerMethodField()
    last_activity = serializers.DateTimeField(source='user.last_login', read_only=True)
    completion_pct = serializers.SerializerMethodField()

    class Meta:
        model = Client
        fields = [
            'id',
            'user',
            'date_naissance',
            'situation_familiale',
            'situation_pro',
            'revenus_net',
            'nb_enfants',
            'segment_label',
            'nb_recommandations_pending',
            'nb_recommandations_total',
            'nb_recommandations_accepted',
            'nb_recommandations_rejected',
            'acceptance_rate',
            'last_activity',
            'completion_pct',
        ]

    def get_segment_label(self, obj):
        try:
            profile = obj.financial_profile
            if profile.segment:
                return profile.segment.label
        except (FinancialProfile.DoesNotExist, AttributeError):
            pass
        return "Non segmenté"

    def _reco_counts(self, obj):
        """Cache per-instance pour éviter 4 requêtes par client."""
        cache = getattr(obj, '_reco_counts_cache', None)
        if cache is None:
            qs = Recommendation.objects.filter(client=obj)
            cache = {
                'total': qs.count(),
                'pending': qs.filter(statut='pending').count(),
                'accepted': qs.filter(statut='accepted').count(),
                'rejected': qs.filter(statut='rejected').count(),
            }
            obj._reco_counts_cache = cache
        return cache

    def get_nb_recommandations_pending(self, obj):
        return self._reco_counts(obj)['pending']

    def get_nb_recommandations_total(self, obj):
        return self._reco_counts(obj)['total']

    def get_nb_recommandations_accepted(self, obj):
        return self._reco_counts(obj)['accepted']

    def get_nb_recommandations_rejected(self, obj):
        return self._reco_counts(obj)['rejected']

    def get_acceptance_rate(self, obj):
        counts = self._reco_counts(obj)
        feedback = counts['accepted'] + counts['rejected']
        if feedback == 0:
            return None  # null = "no signal yet" (différent de 0%)
        return round(counts['accepted'] / feedback * 100, 1)

    def get_completion_pct(self, obj):
        try:
            profile = obj.financial_profile
        except (FinancialProfile.DoesNotExist, AttributeError):
            return 0
        fields_to_check = [
            'capacite_epargne', 'charges_mensuelles', 'tolerance_risque',
            'produits_detenus', 'projets', 'priorites',
        ]
        filled = sum(
            1 for f in fields_to_check
            if getattr(profile, f, None) not in (None, [], 0, '')
        )
        return int(filled / len(fields_to_check) * 100)
