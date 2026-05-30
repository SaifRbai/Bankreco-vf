from rest_framework.test import APITestCase
from rest_framework import status
from django.urls import reverse
from apps.accounts.models import User, BankAdvisor
from apps.products.models import BankProduct

class ProductAPITests(APITestCase):
    def setUp(self):
        self.admin_user = User.objects.create_superuser(
            email='admin@test.com',
            username='admin',
            password='password123'
        )
        self.client_user = User.objects.create_user(
            email='client@test.com',
            username='client',
            password='password123',
            role='client'
        )
        
        self.product = BankProduct.objects.create(
            nom='Produit Test',
            type='epargne',
            taux_interet=2.5,
            conditions='Conditions test',
            cible_profil='Profil test',
            is_active=True
        )
        
        # Get tokens
        response = self.client.post(reverse('token_obtain_pair'), {
            'email': 'admin@test.com',
            'password': 'password123'
        })
        self.admin_token = response.data['access']
        
        response = self.client.post(reverse('token_obtain_pair'), {
            'email': 'client@test.com',
            'password': 'password123'
        })
        self.client_token = response.data['access']

    def test_list_products_authenticated(self):
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + self.client_token)
        url = reverse('product-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)

    def test_create_product_as_admin(self):
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + self.admin_token)
        url = reverse('product-create')
        data = {
            'nom': 'Nouveau Produit',
            'type': 'credit',
            'taux_interet': 5.0,
            'conditions': 'Nouvelles conditions',
            'cible_profil': 'Nouveau profil'
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(BankProduct.objects.count(), 2)

    def test_create_product_as_client(self):
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + self.client_token)
        url = reverse('product-create')
        data = {
            'nom': 'Nouveau Produit',
            'type': 'credit'
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_soft_delete(self):
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + self.admin_token)
        url = reverse('product-delete', kwargs={'pk': self.product.pk})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        
        self.product.refresh_from_db()
        self.assertFalse(self.product.is_active)
        self.assertTrue(BankProduct.objects.filter(pk=self.product.pk).exists())
