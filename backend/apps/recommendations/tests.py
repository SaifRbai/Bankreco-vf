from rest_framework.test import APITestCase
from rest_framework import status
from django.urls import reverse
from apps.accounts.models import User, Client
from apps.products.models import BankProduct
from apps.recommendations.models import Recommendation, ClientSegment

class RecommendationAPITests(APITestCase):
    def setUp(self):
        self.user_a = User.objects.create_user(
            email='clienta@test.com',
            username='clienta',
            password='password123',
            role='client'
        )
        self.client_a = Client.objects.create(user=self.user_a)
        
        self.user_b = User.objects.create_user(
            email='clientb@test.com',
            username='clientb',
            password='password123',
            role='client'
        )
        self.client_b = Client.objects.create(user=self.user_b)
        
        self.product = BankProduct.objects.create(nom='Prod 1', type='epargne')
        
        self.rec1 = Recommendation.objects.create(client=self.client_a, product=self.product, score_relevance=0.9, statut='pending')
        self.rec2 = Recommendation.objects.create(client=self.client_a, product=self.product, score_relevance=0.8, statut='accepted')
        self.rec3 = Recommendation.objects.create(client=self.client_a, product=self.product, score_relevance=0.7, statut='pending')

        # Get token A
        response = self.client.post(reverse('token_obtain_pair'), {'email': 'clienta@test.com', 'password': 'password123'})
        self.token_a = response.data['access']
        
        # Get token B
        response = self.client.post(reverse('token_obtain_pair'), {'email': 'clientb@test.com', 'password': 'password123'})
        self.token_b = response.data['access']

    def test_list_recommendations(self):
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + self.token_a)
        url = reverse('recommendation-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # 3 recs for client A
        self.assertEqual(len(response.data['results']), 3)
        # Check order (sorted by score_relevance DESC)
        self.assertEqual(response.data['results'][0]['id'], self.rec1.id)

    def test_filter_by_status(self):
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + self.token_a)
        url = reverse('recommendation-list') + '?statut=pending'
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 2)

    def test_feedback_accept(self):
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + self.token_a)
        url = reverse('recommendation-feedback', kwargs={'pk': self.rec1.id})
        data = {'action': 'accept', 'comment': 'Looks good'}
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        self.rec1.refresh_from_db()
        self.assertEqual(self.rec1.statut, 'accepted')

    def test_feedback_other_user(self):
        # Client B tries to feedback Client A's recommendation
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + self.token_b)
        url = reverse('recommendation-feedback', kwargs={'pk': self.rec1.id})
        data = {'action': 'accept'}
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_segment_me(self):
        # Assign segment to client A
        segment = ClientSegment.objects.create(label='Test Segment', description='Test')
        from apps.profiles.models import FinancialProfile
        FinancialProfile.objects.create(client=self.client_a, segment=segment)
        
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + self.token_a)
        url = reverse('client-segment-me')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['label'], 'Test Segment')
