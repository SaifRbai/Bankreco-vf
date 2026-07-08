from rest_framework import serializers
from .models import Sector, CreditOffer, CreditApplication


class BaseLocalizedSerializer(serializers.ModelSerializer):
    def _get_localized_field(self, obj, field_name):
        field_data = getattr(obj, field_name)
        if not isinstance(field_data, dict):
            return field_data
            
        request = self.context.get('request')
        lang = request.headers.get('Accept-Language', 'fr') if request else 'fr'
        
        # Fallback to 'fr' if requested language is not available
        return field_data.get(lang, field_data.get('fr', ''))


class SectorSerializer(BaseLocalizedSerializer):
    name = serializers.SerializerMethodField()
    description = serializers.SerializerMethodField()

    class Meta:
        model = Sector
        fields = ['id', 'name', 'description']

    def get_name(self, obj): return self._get_localized_field(obj, 'name')
    def get_description(self, obj): return self._get_localized_field(obj, 'description')


class CreditOfferSerializer(serializers.ModelSerializer):
    title = serializers.JSONField()
    description = serializers.JSONField()
    sectors = SectorSerializer(many=True, read_only=True)

    class Meta:
        model = CreditOffer
        fields = [
            'id', 'title', 'description',
            'min_amount', 'max_amount',
            'min_duration_months', 'max_duration_months',
            'interest_rate', 'target_need',
            'min_company_age_years', 'sectors', 'created_at',
        ]

# ... Keep rest of the file ...


class CompanyProfileSerializer(serializers.Serializer):
    sector_id = serializers.IntegerField(allow_null=True, required=False)
    sector_name = serializers.SerializerMethodField()
    company_age_years = serializers.IntegerField(allow_null=True, required=False, min_value=0)
    annual_revenue = serializers.DecimalField(
        max_digits=14, decimal_places=2, allow_null=True, required=False
    )
    employee_count = serializers.IntegerField(allow_null=True, required=False, min_value=0)
    primary_need = serializers.ChoiceField(
        choices=[c[0] for c in [
            ('investissement', ''), ('trésorerie', ''), ('équipement', ''),
            ('immobilier', ''), ('export', ''),
        ]],
        allow_null=True, required=False,
    )

    def get_sector_name(self, obj):
        if obj.sector:
            return obj.sector.name
        return None

    def update(self, instance, validated_data):
        sector_id = validated_data.get('sector_id', instance.sector_id)
        if 'sector_id' in validated_data:
            if sector_id is None:
                instance.sector = None
            else:
                try:
                    instance.sector = Sector.objects.get(pk=sector_id)
                except Sector.DoesNotExist:
                    raise serializers.ValidationError({'sector_id': 'Secteur introuvable.'})
        if 'company_age_years' in validated_data:
            instance.company_age_years = validated_data['company_age_years']
        if 'annual_revenue' in validated_data:
            instance.annual_revenue = validated_data['annual_revenue']
        if 'employee_count' in validated_data:
            instance.employee_count = validated_data['employee_count']
        if 'primary_need' in validated_data:
            instance.primary_need = validated_data['primary_need']
        instance.save(update_fields=[
            'sector', 'company_age_years', 'annual_revenue', 'employee_count', 'primary_need',
        ])
        return instance


class CreditApplicationSerializer(serializers.ModelSerializer):
    offer_title = serializers.CharField(source='offer', read_only=True)

    class Meta:
        model = CreditApplication
        fields = [
            'id', 'offer', 'offer_title',
            'requested_amount', 'requested_duration_months',
            'message', 'status', 'created_at',
        ]
        read_only_fields = ['id', 'status', 'created_at', 'offer_title', 'offer']


class CreditOfferWriteSerializer(serializers.ModelSerializer):
    title = serializers.JSONField()
    description = serializers.JSONField()
    sector_ids = serializers.ListField(
        child=serializers.IntegerField(), write_only=True, required=False, default=list
    )

    class Meta:
        model = CreditOffer
        fields = [
            'id', 'title', 'description',
            'min_amount', 'max_amount',
            'min_duration_months', 'max_duration_months',
            'interest_rate', 'target_need',
            'min_company_age_years', 'sector_ids',
        ]

    def create(self, validated_data):
        sector_ids = validated_data.pop('sector_ids', [])
        offer = CreditOffer.objects.create(**validated_data)
        if sector_ids:
            offer.sectors.set(Sector.objects.filter(pk__in=sector_ids))
        return offer

    def update(self, instance, validated_data):
        sector_ids = validated_data.pop('sector_ids', None)
        for attr, val in validated_data.items():
            setattr(instance, attr, val)
        instance.save()
        if sector_ids is not None:
            instance.sectors.set(Sector.objects.filter(pk__in=sector_ids))
        return instance


class AdminCreditApplicationSerializer(serializers.ModelSerializer):
    offer_title = serializers.CharField(source='offer', read_only=True)
    company_name = serializers.CharField(source='company.user.username', read_only=True)
    company_email = serializers.EmailField(source='company.user.email', read_only=True)
    sector_name = serializers.SerializerMethodField()
    primary_need = serializers.CharField(source='company.primary_need', read_only=True)

    def get_sector_name(self, obj):
        if not obj.company.sector:
            return None
        name = obj.company.sector.name
        if isinstance(name, dict):
            request = self.context.get('request')
            lang = request.headers.get('Accept-Language', 'fr') if request else 'fr'
            return name.get(lang, name.get('fr', ''))
        return name

    class Meta:
        model = CreditApplication
        fields = [
            'id', 'offer', 'offer_title',
            'company_name', 'company_email', 'sector_name', 'primary_need',
            'requested_amount', 'requested_duration_months',
            'message', 'status', 'created_at',
        ]
        read_only_fields = [
            'id', 'offer', 'offer_title', 'company_name', 'company_email',
            'sector_name', 'primary_need', 'requested_amount',
            'requested_duration_months', 'message', 'created_at',
        ]
