"""Tests unitaires du pipeline ML (Phase 7.1).

Couvre : scoring cosinus, règles métier d'éligibilité, preprocessing,
segmentation, et l'engine de recommandation end-to-end.
"""
from django.test import TestCase
import numpy as np

from ml.pipeline.scoring import ProductScorer
from ml.pipeline.business_rules import check_eligibility, SEGMENT_PRODUCT_AFFINITY
from ml.pipeline.preprocessing import PreprocessingPipeline
from ml.pipeline.segmentation import SegmentationPipeline
from ml.pipeline.recommendation import RecommendationEngine


def _sample_client(**overrides):
    """Client dict réaliste utilisé dans plusieurs tests."""
    base = {
        "age": 35,
        "revenus_net": 80000,
        "capacite_epargne": 15000,
        "taux_epargne": 0.18,
        "ratio_charges": 0.45,
        "score_credit": 700,
        "tolerance_risque": "medium",
        "situation_pro": "employed",
        "situation_familiale": "married",
        "nb_enfants": 2,
        "nb_produits_detenus": 1,
        "nb_projets": 2,
        "projets": ["achat_immobilier", "epargne_retraite"],
        "produits_detenus": ["livret_a"],
    }
    base.update(overrides)
    return base


class ProductScorerTests(TestCase):
    """Test du scoring cosinus client ↔ produit."""

    def setUp(self):
        self.scorer = ProductScorer()
        self.client = _sample_client()

    def test_encode_client_returns_vector_of_dim_10(self):
        vec = self.scorer.encode_client(self.client)
        self.assertEqual(vec.shape, (10,))
        self.assertTrue(np.all(np.isfinite(vec)))

    def test_encode_client_age_normalised(self):
        # age=35 → age_norm = 35/80 = 0.4375
        vec = self.scorer.encode_client(self.client)
        self.assertAlmostEqual(vec[0], 35 / 80, places=4)

    def test_encode_client_revenus_clamped_to_1(self):
        rich = _sample_client(revenus_net=1_000_000)
        vec = self.scorer.encode_client(rich)
        self.assertEqual(vec[1], 1.0)

    def test_encode_client_risk_mapping(self):
        low = self.scorer.encode_client(_sample_client(tolerance_risque="low"))
        med = self.scorer.encode_client(_sample_client(tolerance_risque="medium"))
        high = self.scorer.encode_client(_sample_client(tolerance_risque="high"))
        self.assertLess(low[5], med[5])
        self.assertLess(med[5], high[5])

    def test_encode_client_age_flags(self):
        senior = self.scorer.encode_client(_sample_client(age=60))
        young = self.scorer.encode_client(_sample_client(age=25))
        self.assertEqual(senior[8], 1.0)  # senior_flag
        self.assertEqual(senior[9], 0.0)  # jeune_flag
        self.assertEqual(young[9], 1.0)
        self.assertEqual(young[8], 0.0)

    def test_encode_product_returns_vector_of_dim_10(self):
        product = {"cible_profil": "age_25_55, risk_medium, employed"}
        vec = self.scorer.encode_product(product)
        self.assertEqual(vec.shape, (10,))

    def test_cosine_similarity_high_for_matched_profile(self):
        """Un client salarié 35 ans medium risk doit avoir un score élevé sur un produit alignés."""
        product = {"cible_profil": "age_25_55, risk_medium, employed"}
        if hasattr(self.scorer, "score_product"):
            score = self.scorer.score_product(self.client, product, segment_match=True)
            self.assertGreater(score, 0.5)
        elif hasattr(self.scorer, "score"):
            score = self.scorer.score(self.client, product, segment_match=True)
            self.assertGreater(score, 0.5)


class BusinessRulesTests(TestCase):
    """Règles HARD d'éligibilité produit."""

    def test_check_eligibility_returns_tuple(self):
        client = _sample_client()
        product = {"cible_profil": "age_25_55"}
        result = check_eligibility(client, product)
        self.assertIsInstance(result, tuple)
        self.assertEqual(len(result), 2)

    def test_age_in_range_is_eligible(self):
        client = _sample_client(age=40)
        product = {"cible_profil": "age_25_55"}
        eligible, reasons = check_eligibility(client, product)
        self.assertTrue(eligible)
        self.assertEqual(reasons, [])

    def test_age_out_of_range_is_rejected(self):
        client = _sample_client(age=18)
        product = {"cible_profil": "age_25_55"}
        eligible, reasons = check_eligibility(client, product)
        self.assertFalse(eligible)
        self.assertTrue(any("Âge" in r for r in reasons))

    def test_segment_product_affinity_covers_all_6_clusters(self):
        self.assertEqual(set(SEGMENT_PRODUCT_AFFINITY.keys()), set(range(6)))
        for cluster_id, product_ids in SEGMENT_PRODUCT_AFFINITY.items():
            self.assertIsInstance(product_ids, list)
            self.assertGreater(len(product_ids), 0,
                               f"Cluster {cluster_id} n'a aucun produit affilié")

    def test_empty_cible_profil_is_eligible(self):
        client = _sample_client()
        product = {"cible_profil": ""}
        eligible, _ = check_eligibility(client, product)
        self.assertTrue(eligible)


class PreprocessingPipelineTests(TestCase):
    """Test du chargement et de la transformation du scaler entraîné."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        import os
        # backend/apps/recommendations/test_ml_pipeline.py -> four dirnames up = project root (where ml/ lives)
        base = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
        cls.scaler_path = os.path.join(base, "ml", "models", "scaler.pkl")
        cls.pipeline = PreprocessingPipeline.load(cls.scaler_path)

    def test_load_returns_pipeline_with_features(self):
        # Note : isinstance() peut échouer si PreprocessingPipeline est importé
        # via deux chemins distincts (sys.path tricks dans segmentation.py).
        # On vérifie plutôt l'interface attendue.
        self.assertTrue(hasattr(self.pipeline, "feature_names"))
        self.assertTrue(hasattr(self.pipeline, "transform"))
        self.assertGreater(len(self.pipeline.feature_names), 0)

    def test_transform_single_client(self):
        import pandas as pd
        client = _sample_client()
        df = pd.DataFrame([client])
        X = self.pipeline.transform(df)
        self.assertEqual(X.shape[0], 1)
        # Pipeline V2 (depuis 2026-05-17) : 3 features cles (age_log, revenus_log, nb_enfants)
        self.assertGreaterEqual(X.shape[1], 3)
        self.assertTrue(np.all(np.isfinite(X)))


class SegmentationPipelineTests(TestCase):
    """Test K-Means : assigne un cluster à un client."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        import os
        # backend/apps/recommendations/test_ml_pipeline.py -> four dirnames up = project root (where ml/ lives)
        base = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
        cls.kmeans_path = os.path.join(base, "ml", "models", "kmeans_model.pkl")
        cls.pipeline = SegmentationPipeline.load(cls.kmeans_path)

    def test_load_returns_pipeline_with_kmeans(self):
        self.assertIsNotNone(self.pipeline.kmeans)
        self.assertEqual(self.pipeline.kmeans.n_clusters, 6)

    def test_assign_segment_returns_dict_with_cluster_id_and_label(self):
        client = _sample_client()
        segment = self.pipeline.assign_segment_to_client(client)
        self.assertIn("cluster_id", segment)
        self.assertIn("label", segment)
        self.assertIn("description", segment)
        self.assertIsInstance(segment["cluster_id"], int)
        self.assertGreaterEqual(segment["cluster_id"], 0)
        self.assertLess(segment["cluster_id"], 6)

    def test_segment_label_is_known(self):
        client = _sample_client()
        segment = self.pipeline.assign_segment_to_client(client)
        # Les 6 labels métier officiels
        expected_labels = {
            "Famille Prudente", "Jeune Actif Ambitieux", "Épargnant Équilibré",
            "Senior Retraité", "Investisseur Aisé", "Étudiant/Débutant",
        }
        self.assertIn(segment["label"], expected_labels)


class RecommendationEngineTests(TestCase):
    """Test end-to-end de l'engine — le contrat le plus important."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.engine = RecommendationEngine(top_n=5)

    def test_engine_loads_products(self):
        self.assertGreater(len(self.engine.products), 0)

    def test_recommend_returns_top_n_results(self):
        client = _sample_client()
        recs = self.engine.recommend(client)
        self.assertIsInstance(recs, list)
        self.assertGreater(len(recs), 0)
        self.assertLessEqual(len(recs), 5)

    def test_recommendations_have_required_fields(self):
        client = _sample_client()
        recs = self.engine.recommend(client)
        for rec in recs:
            self.assertIn("product_id", rec)
            self.assertIn("score", rec)
            self.assertIn("justification", rec)
            self.assertIn("rank", rec)
            self.assertGreaterEqual(rec["score"], 0.0)
            self.assertLessEqual(rec["score"], 1.0)

    def test_recommendations_sorted_by_score_desc(self):
        client = _sample_client()
        recs = self.engine.recommend(client)
        scores = [r["score"] for r in recs]
        self.assertEqual(scores, sorted(scores, reverse=True))

    def test_segment_attached_to_each_recommendation(self):
        client = _sample_client()
        recs = self.engine.recommend(client)
        # Le segment est annoté sur CHAQUE reco (pas un champ séparé)
        self.assertGreater(len(recs), 0)
        for rec in recs:
            self.assertIn("segment_label", rec)
            self.assertIn("segment_id", rec)
            self.assertIsInstance(rec["segment_id"], int)
            self.assertGreaterEqual(rec["segment_id"], 0)
            self.assertLess(rec["segment_id"], 6)

    def test_recommend_handles_young_student(self):
        """Cas limite : étudiant 22 ans, faibles revenus → doit quand même retourner des recos."""
        student = _sample_client(
            age=22, revenus_net=15000, capacite_epargne=1000,
            score_credit=400, situation_pro="student",
            situation_familiale="single", nb_enfants=0,
            projets=[], produits_detenus=[],
            nb_projets=0, nb_produits_detenus=0, taux_epargne=0.05,
        )
        recs = self.engine.recommend(student)
        self.assertGreater(len(recs), 0)

    def test_recommend_handles_senior_retired(self):
        """Cas limite : retraité 65 ans → segment senior, produits adaptés."""
        senior = _sample_client(
            age=65, revenus_net=60000, capacite_epargne=20000,
            score_credit=750, situation_pro="retired",
            situation_familiale="married", nb_enfants=3,
            projets=["epargne_retraite"], produits_detenus=["livret_a", "assurance_vie"],
            nb_projets=1, nb_produits_detenus=2, taux_epargne=0.30,
        )
        recs = self.engine.recommend(senior)
        self.assertGreater(len(recs), 0)

    def test_recommendations_ranks_are_sequential(self):
        client = _sample_client()
        recs = self.engine.recommend(client)
        ranks = [r["rank"] for r in recs]
        self.assertEqual(ranks, list(range(1, len(recs) + 1)))
