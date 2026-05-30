from rest_framework import serializers
from apps.products.models import BankProduct
from .models import Recommendation, ClientSegment

class ProductMiniSerializer(serializers.ModelSerializer):
    class Meta:
        model = BankProduct
        fields = ['id', 'nom', 'type', 'taux_interet', 'description']

class RecommendationSerializer(serializers.ModelSerializer):
    product = ProductMiniSerializer(read_only=True)
    
    class Meta:
        model = Recommendation
        fields = ['id', 'product', 'score_relevance', 'justification', 'statut', 'date_generation']

class ClientSegmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = ClientSegment
        fields = ['id', 'label', 'description']

class FeedbackSerializer(serializers.Serializer):
    action = serializers.ChoiceField(choices=['accept', 'reject'])
    comment = serializers.CharField(required=False, allow_blank=True)
