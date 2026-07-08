from rest_framework import serializers
from .models import BankProduct

class BankProductSerializer(serializers.ModelSerializer):
    nom = serializers.JSONField()
    description = serializers.JSONField(required=False)
    conditions = serializers.JSONField()
    cible_profil = serializers.JSONField()

    class Meta:
        model = BankProduct
        fields = '__all__'
        read_only_fields = ['id', 'created_at']

    def validate_taux_interet(self, value):
        if value is not None:
            if value <= 0 or value >= 100:
                raise serializers.ValidationError("Le taux d'intérêt doit être compris entre 0 et 100.")
        return value
