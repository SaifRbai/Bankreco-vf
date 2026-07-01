from rest_framework import serializers
from apps.accounts.models import Client
from .models import FinancialProfile

class FinancialProfileSerializer(serializers.ModelSerializer):
    segment_label = serializers.CharField(source='segment.label', read_only=True)
    completion_pct = serializers.SerializerMethodField()
    missing_fields = serializers.SerializerMethodField()
    
    # Personal info from Client model
    date_naissance = serializers.DateField(source='client.date_naissance', read_only=True)
    situation_familiale = serializers.CharField(source='client.situation_familiale', read_only=True)
    situation_pro = serializers.CharField(source='client.situation_pro', read_only=True)
    nb_enfants = serializers.IntegerField(source='client.nb_enfants', read_only=True)
    revenus_net = serializers.DecimalField(source='client.revenus_net', max_digits=12, decimal_places=2, read_only=True)

    class Meta:
        model = FinancialProfile
        fields = [
            'capacite_epargne', 'charges_mensuelles', 'tolerance_risque',
            'produits_detenus', 'projets', 'priorites', 'segment', 
            'segment_label', 'completion_pct', 'missing_fields',
            'date_naissance', 'situation_familiale', 'situation_pro', 'nb_enfants', 'revenus_net'
        ]
        read_only_fields = ['segment', 'date_naissance', 'situation_familiale', 'situation_pro', 'nb_enfants', 'revenus_net', 'missing_fields']

    def get_missing_fields(self, obj):
        fields_to_check = [
            'capacite_epargne', 'charges_mensuelles', 'tolerance_risque',
            'produits_detenus', 'projets', 'priorites'
        ]
        missing = []
        for field in fields_to_check:
            val = getattr(obj, field)
            if val is None or val == [] or val == 0:
                missing.append(field)
        return missing

    def validate_capacite_epargne(self, value):
        if value < 0:
            raise serializers.ValidationError("La capacité d'épargne doit être positive.")
        return value

    def validate_charges_mensuelles(self, value):
        if value < 0:
            raise serializers.ValidationError("Les charges mensuelles doivent être positives.")
        return value

    def validate_produits_detenus(self, value):
        if not isinstance(value, list):
            raise serializers.ValidationError("Ce champ doit être une liste.")
        return value

    def validate_projets(self, value):
        if not isinstance(value, list):
            raise serializers.ValidationError("Ce champ doit être une liste.")
        return value

    def validate_priorites(self, value):
        if not isinstance(value, list):
            raise serializers.ValidationError("Ce champ doit être une liste.")
        return value

    def get_completion_pct(self, obj):
        fields_to_check = [
            'capacite_epargne', 'charges_mensuelles', 'tolerance_risque',
            'produits_detenus', 'projets', 'priorites'
        ]
        filled_count = 0
        for field in fields_to_check:
            val = getattr(obj, field)
            if val is not None and val != [] and val != 0:
                filled_count += 1
        return int((filled_count / len(fields_to_check)) * 100)

class QuestionnaireSerializer(serializers.Serializer):
    date_naissance = serializers.DateField()
    situation_familiale = serializers.ChoiceField(choices=Client.SITUATION_FAMILIALE)
    situation_pro = serializers.ChoiceField(choices=Client.SITUATION_PRO)
    revenus_net = serializers.DecimalField(max_digits=12, decimal_places=2)
    nb_enfants = serializers.IntegerField(min_value=0)
    
    capacite_epargne = serializers.DecimalField(max_digits=10, decimal_places=2, min_value=0)
    charges_mensuelles = serializers.DecimalField(max_digits=10, decimal_places=2, min_value=0)
    tolerance_risque = serializers.ChoiceField(choices=FinancialProfile.TOLERANCE_RISQUE)
    
    produits_detenus = serializers.ListField(child=serializers.CharField())
    projets = serializers.ListField(child=serializers.CharField())
    priorites = serializers.ListField(child=serializers.CharField())
