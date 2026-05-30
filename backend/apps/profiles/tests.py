from rest_framework.test import APITestCase
from rest_framework import status
from django.urls import reverse
from unittest.mock import patch, MagicMock
from apps.accounts.models import User, Client
from apps.profiles.models import FinancialProfile
from apps.recommendations.models import Recommendation, ClientSegment

class ProfileAPITests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email='client@test.com',
            username='client',
            password='password123',
            role='client'
        )
        self.client_obj = Client.objects.create(user=self.user)
        
        # Get token
        response = self.client.post(reverse('token_obtain_pair'), {
            'email': 'client@test.com',
            'password': 'password123'
        })
        self.token = response.data['access']
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + self.token)

    def test_get_profile_authenticated(self):
        url = reverse('profile-me')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # completion_pct might vary depending on implementation, but it should be present
        self.assertIn('completion_pct', response.data)

    def test_get_profile_unauthenticated(self):
        self.client.credentials() # Clear credentials
        url = reverse('profile-me')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    @patch('apps.recommendations.services.RecommendationService.get_engine')
    def test_questionnaire_creates_recommendations(self, mock_get_engine):
        # Mock engine
        mock_engine = MagicMock()
        mock_engine.recommend.return_value = [
            {'product_id': i, 'score': 0.9, 'justification': 'Test', 'segment_label': 'Test Segment'}
            for i in range(1, 6)
        ]
        mock_get_engine.return_value = mock_engine
        
        # Mock product existence
        from apps.products.models import BankProduct
        for i in range(1, 6):
            BankProduct.objects.get_or_create(id=i, defaults={'nom': f'Prod {i}', 'type': 'epargne'})

        url = reverse('profile-questionnaire')
        data = {
            "date_naissance": "1996-03-15",
            "situation_familiale": "single",
            "situation_pro": "employed",
            "revenus_net": 85000,
            "nb_enfants": 0,
            "capacite_epargne": 18000,
            "charges_mensuelles": 35000,
            "tolerance_risque": "medium",
            "produits_detenus": ["livret_a"],
            "projets": ["achat_immobilier"],
            "priorites": ["securite"]
        }
        response = self.client.post(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(Recommendation.objects.filter(client=self.client_obj).count(), 5)
        
        self.client_obj.refresh_from_db()
        self.assertIsNotNone(self.client_obj.financial_profile.segment)

    def test_questionnaire_invalid_data(self):
        url = reverse('profile-questionnaire')
        data = {
            "date_naissance": "invalid-date",
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
