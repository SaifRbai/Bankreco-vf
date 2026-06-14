import logging
import datetime
from django.db import transaction
from django.utils import timezone
from apps.accounts.models import Client
from apps.profiles.models import FinancialProfile
from apps.recommendations.models import Recommendation, ClientSegment, SegmentHistory
from apps.products.models import BankProduct

logger = logging.getLogger(__name__)

def compute_age(date_naissance):
    if not date_naissance:
        return 35 # Default
    today = datetime.date.today()
    return today.year - date_naissance.year - ((today.month, today.day) < (date_naissance.month, date_naissance.day))

class RecommendationService:
    _engine = None

    @classmethod
    def get_engine(cls):
        if cls._engine is None:
            from ml.pipeline.recommendation import RecommendationEngine
            try:
                cls._engine = RecommendationEngine()
            except Exception as e:
                logger.error(f"Erreur lors du chargement du moteur ML: {e}")
                raise
        return cls._engine

    @classmethod
    def build_client_dict(cls, client) -> dict:
        profile = getattr(client, 'financial_profile', None)
        if not profile:
            # Fallback if profile doesn't exist yet (should be created by now)
            return {}

        age = compute_age(client.date_naissance)
        revenus = float(client.revenus_net)
        capacite = float(profile.capacite_epargne)
        charges = float(profile.charges_mensuelles)
        
        taux_epargne = capacite / revenus if revenus > 0 else 0
        ratio_charges = charges / revenus if revenus > 0 else 0

        return {
            "age": age,
            "revenus_net": revenus,
            "charges_mensuelles": charges,
            "capacite_epargne": capacite,
            "taux_epargne": taux_epargne,
            "ratio_charges": ratio_charges,
            "score_credit": 500, # Default logic for now
            "nb_enfants": client.nb_enfants,
            "nb_produits_detenus": len(profile.produits_detenus),
            "nb_projets": len(profile.projets),
            "situation_familiale": client.situation_familiale,
            "situation_pro": client.situation_pro,
            "tolerance_risque": profile.tolerance_risque,
            "produits_detenus": profile.produits_detenus,
            "projets": profile.projets
        }

    @classmethod
    @transaction.atomic
    def generate_for_client(cls, client) -> list:
        profile = getattr(client, 'financial_profile', None)
        if not profile:
            raise ValueError("Le client n'a pas de profil financier.")

        engine = cls.get_engine()
        client_dict = cls.build_client_dict(client)
        
        # 1. Appel moteur
        recommendations_data = engine.recommend(client_dict)
        
        # 2. Mise à jour segment
        if recommendations_data:
            segment_label = recommendations_data[0]["segment_label"]
            segment = cls.get_or_create_segment(
                label=segment_label,
                description=f"Profil {segment_label} identifié par le système ML."
            )
            previous_segment = profile.segment
            if previous_segment != segment:
                SegmentHistory.objects.create(
                    client=client,
                    previous_segment=previous_segment,
                    new_segment=segment,
                )
            profile.segment = segment
            profile.save()

        # 3. Nettoyage anciennes recos
        Recommendation.objects.filter(client=client, statut='pending').delete()

        # 4. Création nouvelles recos
        reco_objects = []
        for r_data in recommendations_data:
            try:
                product = BankProduct.objects.get(id=r_data['product_id'])
                reco_objects.append(Recommendation(
                    client=client,
                    product=product,
                    score_relevance=r_data['score'],
                    justification=r_data['justification'],
                    statut='pending'
                ))
            except BankProduct.DoesNotExist:
                logger.warning(f"Produit ID {r_data['product_id']} introuvable en DB.")
        
        return Recommendation.objects.bulk_create(reco_objects)

    @classmethod
    def get_or_create_segment(cls, label: str, description: str) -> ClientSegment:
        segment, created = ClientSegment.objects.get_or_create(
            label=label,
            defaults={'description': description}
        )
        return segment
