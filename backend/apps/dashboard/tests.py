"""Tests API pour `apps/dashboard/` — admin stats, gestion utilisateurs, advisor portfolio.

Couvre les endpoints :
    /api/admin/statistics/
    /api/admin/users/                         (list)
    /api/admin/users/create/
    /api/admin/users/<id>/                    (detail)
    /api/admin/users/<id>/update/
    /api/admin/users/<id>/toggle/
    /api/admin/users/<id>/delete/
    /api/admin/users/<id>/change-role/
    /api/admin/audit-logs/
    /api/advisor/portfolio/
    /api/advisor/clients/<id>/
"""
from unittest.mock import patch

from django.core.cache import cache
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apps.accounts.models import (
    Administrator, AuditLog, BankAdvisor, Client, User,
)
from apps.products.models import BankProduct
from apps.profiles.models import FinancialProfile
from apps.recommendations.models import ClientSegment, Recommendation


def _auth(test_case, email, password='password123'):
    """Retourne un token JWT et l'applique au client HTTP du test."""
    response = test_case.client.post(reverse('token_obtain_pair'), {
        'email': email,
        'password': password,
    })
    token = response.data['access']
    test_case.client.credentials(HTTP_AUTHORIZATION='Bearer ' + token)
    return token


# ──────────────────────────────────────────────────────────────────────────
# /api/admin/statistics/
# ──────────────────────────────────────────────────────────────────────────
class AdminStatsAPITests(APITestCase):
    def setUp(self):
        cache.clear()
        self.admin = User.objects.create_user(
            email='admin@test.com', username='admin', password='password123',
            role='admin', is_staff=True,
        )
        Administrator.objects.create(user=self.admin)

        self.advisor_user = User.objects.create_user(
            email='advisor@test.com', username='advisor', password='password123',
            role='advisor',
        )
        BankAdvisor.objects.create(user=self.advisor_user, matricule='ADV001', branch='Tunis')

        self.client_user = User.objects.create_user(
            email='client@test.com', username='clientuser', password='password123',
            role='client',
        )
        client_obj = Client.objects.create(user=self.client_user)

        # 2 products (1 active, 1 inactive)
        BankProduct.objects.create(nom='Épargne A', type='epargne', conditions='', cible_profil='all')
        BankProduct.objects.create(nom='Crédit B', type='credit', conditions='', cible_profil='all', is_active=False)

        # 3 recommendations: 1 accepted, 1 rejected, 1 pending
        product = BankProduct.objects.first()
        Recommendation.objects.create(client=client_obj, product=product, score_relevance=0.9, statut='accepted')
        Recommendation.objects.create(client=client_obj, product=product, score_relevance=0.8, statut='rejected')
        Recommendation.objects.create(client=client_obj, product=product, score_relevance=0.7, statut='pending')

        # 1 segment
        segment = ClientSegment.objects.create(label='Investisseur prudent', description='Test')
        FinancialProfile.objects.create(client=client_obj, segment=segment)

    def tearDown(self):
        cache.clear()

    def test_stats_admin_ok(self):
        _auth(self, 'admin@test.com')
        response = self.client.get(reverse('admin-statistics'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        body = response.data
        self.assertEqual(body['users']['total'], 3)
        self.assertEqual(body['users']['by_role']['admin'], 1)
        self.assertEqual(body['users']['by_role']['advisor'], 1)
        self.assertEqual(body['users']['by_role']['client'], 1)

        self.assertEqual(body['products']['total'], 2)
        self.assertEqual(body['products']['active'], 1)

        self.assertEqual(body['recommendations']['total_generated'], 3)
        self.assertEqual(body['recommendations']['acceptance_rate'], 50.0)  # 1 accepted / 2 feedbacks

        self.assertEqual(body['segments']['total'], 1)
        self.assertIn('Investisseur prudent', body['segments']['distribution'])

        self.assertEqual(len(body['top_recommended_products']), 1)

    def test_stats_advisor_forbidden(self):
        _auth(self, 'advisor@test.com')
        response = self.client.get(reverse('admin-statistics'))
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_stats_client_forbidden(self):
        _auth(self, 'client@test.com')
        response = self.client.get(reverse('admin-statistics'))
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_stats_unauthenticated(self):
        response = self.client.get(reverse('admin-statistics'))
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_stats_cached(self):
        """Deuxième appel servi depuis le cache (mêmes données même si DB modifiée)."""
        _auth(self, 'admin@test.com')
        first = self.client.get(reverse('admin-statistics')).data
        # Modifie la DB après le premier appel
        BankProduct.objects.create(nom='Z', type='epargne', conditions='', cible_profil='all')
        cached = self.client.get(reverse('admin-statistics')).data
        self.assertEqual(first['products']['total'], cached['products']['total'])


# ──────────────────────────────────────────────────────────────────────────
# /api/admin/users/*
# ──────────────────────────────────────────────────────────────────────────
class AdminUserManagementTests(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_user(
            email='admin@test.com', username='admin', password='password123',
            role='admin', is_staff=True,
        )
        Administrator.objects.create(user=self.admin)

        self.target = User.objects.create_user(
            email='target@test.com', username='target', password='password123',
            role='client',
        )
        Client.objects.create(user=self.target)

    def test_list_users(self):
        _auth(self, 'admin@test.com')
        response = self.client.get(reverse('admin-user-list'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(response.data['count'], 2)

    def test_list_users_filter_by_role(self):
        _auth(self, 'admin@test.com')
        response = self.client.get(reverse('admin-user-list') + '?role=client')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        for user in response.data['results']:
            self.assertEqual(user['role'], 'client')

    def test_list_users_search(self):
        _auth(self, 'admin@test.com')
        response = self.client.get(reverse('admin-user-list') + '?search=target')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)

    def test_list_users_non_admin_forbidden(self):
        _auth(self, 'target@test.com')
        response = self.client.get(reverse('admin-user-list'))
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    @patch('apps.dashboard.views.send_account_creation_email', return_value=True)
    def test_create_user_client(self, mocked_send):
        _auth(self, 'admin@test.com')
        payload = {'email': 'new@test.com', 'username': 'newuser', 'role': 'client'}
        response = self.client.post(reverse('admin-user-create'), payload)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(User.objects.filter(email='new@test.com').exists())
        self.assertTrue(AuditLog.objects.filter(action='create_user', target_user='newuser').exists())
        mocked_send.assert_called_once()

    @patch('apps.dashboard.views.send_account_creation_email', return_value=True)
    def test_create_user_advisor_requires_matricule(self, _send):
        _auth(self, 'admin@test.com')
        payload = {'email': 'a@test.com', 'username': 'a', 'role': 'advisor'}
        response = self.client.post(reverse('admin-user-create'), payload)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('matricule', response.data)

    @patch('apps.dashboard.views.send_account_creation_email', return_value=True)
    def test_create_user_advisor_ok(self, _send):
        _auth(self, 'admin@test.com')
        payload = {
            'email': 'adv@test.com', 'username': 'adv', 'role': 'advisor',
            'matricule': 'ADV999', 'branch': 'Sfax',
        }
        response = self.client.post(reverse('admin-user-create'), payload)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        created = User.objects.get(email='adv@test.com')
        self.assertTrue(hasattr(created, 'advisor_profile'))
        self.assertEqual(created.advisor_profile.matricule, 'ADV999')

    def test_get_user_detail(self):
        _auth(self, 'admin@test.com')
        response = self.client.get(reverse('admin-user-detail', kwargs={'pk': self.target.pk}))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['username'], 'target')

    def test_update_user(self):
        _auth(self, 'admin@test.com')
        response = self.client.patch(
            reverse('admin-user-update', kwargs={'pk': self.target.pk}),
            {'username': 'target_renamed'},
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.target.refresh_from_db()
        self.assertEqual(self.target.username, 'target_renamed')

    def test_toggle_user(self):
        _auth(self, 'admin@test.com')
        url = reverse('admin-user-toggle', kwargs={'pk': self.target.pk})
        # 1er toggle → désactivé
        response = self.client.post(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(response.data['is_active'])
        # 2ème toggle → réactivé
        response = self.client.post(url)
        self.assertTrue(response.data['is_active'])

    def test_toggle_self_forbidden(self):
        _auth(self, 'admin@test.com')
        response = self.client.post(reverse('admin-user-toggle', kwargs={'pk': self.admin.pk}))
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_change_role_to_advisor(self):
        _auth(self, 'admin@test.com')
        payload = {'new_role': 'advisor', 'matricule': 'NEWADV1', 'branch': 'Tunis'}
        response = self.client.post(
            reverse('admin-user-change-role', kwargs={'pk': self.target.pk}),
            payload,
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.target.refresh_from_db()
        self.assertEqual(self.target.role, 'advisor')
        self.assertTrue(hasattr(self.target, 'advisor_profile'))

    def test_change_own_role_forbidden(self):
        _auth(self, 'admin@test.com')
        response = self.client.post(
            reverse('admin-user-change-role', kwargs={'pk': self.admin.pk}),
            {'new_role': 'client'},
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_delete_user(self):
        _auth(self, 'admin@test.com')
        response = self.client.delete(reverse('admin-user-delete', kwargs={'pk': self.target.pk}))
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(User.objects.filter(pk=self.target.pk).exists())
        self.assertTrue(AuditLog.objects.filter(action='delete_user', target_user='target').exists())

    def test_delete_self_forbidden(self):
        _auth(self, 'admin@test.com')
        response = self.client.delete(reverse('admin-user-delete', kwargs={'pk': self.admin.pk}))
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


# ──────────────────────────────────────────────────────────────────────────
# /api/admin/audit-logs/
# ──────────────────────────────────────────────────────────────────────────
class AdminAuditLogTests(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_user(
            email='admin@test.com', username='admin', password='password123',
            role='admin', is_staff=True,
        )
        Administrator.objects.create(user=self.admin)
        AuditLog.objects.create(admin=self.admin, action='create_user', target_user='x', detail='')
        AuditLog.objects.create(admin=self.admin, action='delete_user', target_user='y', detail='')

    def test_list_audit_logs(self):
        _auth(self, 'admin@test.com')
        response = self.client.get(reverse('admin-audit-logs'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 2)

    def test_filter_audit_logs_by_action(self):
        _auth(self, 'admin@test.com')
        response = self.client.get(reverse('admin-audit-logs') + '?action=delete_user')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)


# ──────────────────────────────────────────────────────────────────────────
# /api/advisor/*
# ──────────────────────────────────────────────────────────────────────────
class AdvisorPortfolioTests(APITestCase):
    def setUp(self):
        self.advisor_user = User.objects.create_user(
            email='advisor@test.com', username='advisor', password='password123',
            role='advisor',
        )
        self.advisor = BankAdvisor.objects.create(
            user=self.advisor_user, matricule='ADV001', branch='Tunis',
        )

        # 2 clients assigned to the advisor
        u1 = User.objects.create_user(email='c1@test.com', username='c1', password='password123', role='client')
        u2 = User.objects.create_user(email='c2@test.com', username='c2', password='password123', role='client')
        self.c1 = Client.objects.create(user=u1, advisor=self.advisor)
        self.c2 = Client.objects.create(user=u2, advisor=self.advisor)

        # 1 unassigned client (must not appear in the portfolio)
        u3 = User.objects.create_user(email='c3@test.com', username='c3', password='password123', role='client')
        Client.objects.create(user=u3, advisor=None)

        # Another advisor with no clients
        u4 = User.objects.create_user(email='advisor2@test.com', username='advisor2', password='password123', role='advisor')
        BankAdvisor.objects.create(user=u4, matricule='ADV002', branch='Sfax')

        # Recommendations for c1
        product = BankProduct.objects.create(nom='P1', type='epargne', conditions='', cible_profil='all')
        Recommendation.objects.create(client=self.c1, product=product, score_relevance=0.9, statut='pending')
        Recommendation.objects.create(client=self.c1, product=product, score_relevance=0.85, statut='pending')

    def _portfolio_results(self, response):
        """`AdvisorPortfolioView` est paginé via DRF — accède aux `results`."""
        return response.data.get('results', response.data)

    def test_portfolio_returns_only_assigned_clients(self):
        _auth(self, 'advisor@test.com')
        response = self.client.get(reverse('advisor-portfolio'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        results = self._portfolio_results(response)
        ids = {item['id'] for item in results}
        self.assertEqual(ids, {self.c1.id, self.c2.id})

    def test_portfolio_pending_count(self):
        _auth(self, 'advisor@test.com')
        response = self.client.get(reverse('advisor-portfolio'))
        results = self._portfolio_results(response)
        c1_payload = next(item for item in results if item['id'] == self.c1.id)
        self.assertEqual(c1_payload['nb_recommandations_pending'], 2)

    def test_portfolio_empty_for_other_advisor(self):
        _auth(self, 'advisor2@test.com')
        response = self.client.get(reverse('advisor-portfolio'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        results = self._portfolio_results(response)
        self.assertEqual(len(results), 0)

    def test_portfolio_client_forbidden(self):
        _auth(self, 'c1@test.com')
        response = self.client.get(reverse('advisor-portfolio'))
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_client_detail_ok(self):
        _auth(self, 'advisor@test.com')
        response = self.client.get(reverse('advisor-client-detail', kwargs={'client_id': self.c1.id}))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['client']['username'], 'c1')
        self.assertEqual(len(response.data['top_recommendations']), 2)

    def test_client_detail_other_advisor_404(self):
        _auth(self, 'advisor2@test.com')
        response = self.client.get(reverse('advisor-client-detail', kwargs={'client_id': self.c1.id}))
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
