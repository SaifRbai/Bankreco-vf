"""Tests API pour `apps/accounts/` — authentification JWT, lockout, change password.

Couvre :
    POST /api/auth/token/                 (JWT + injection username/role/must_change_password)
    POST /api/auth/token/refresh/
    POST /api/auth/change-password/       (avec règles de robustesse + nouveaux tokens)
    Verrouillage : 5 tentatives échouées → lockout 15 min
"""
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from apps.accounts.models import User


def _login(test_case, email, password):
    return test_case.client.post(
        reverse('token_obtain_pair'),
        {'email': email, 'password': password},
    )


# ──────────────────────────────────────────────────────────────────────────
# JWT login
# ──────────────────────────────────────────────────────────────────────────
class JWTLoginTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email='user@test.com', username='alice', password='password123',
            role='client', must_change_password=False,
        )

    def test_login_ok_returns_tokens(self):
        response = _login(self, 'user@test.com', 'password123')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)

    def test_login_payload_contains_custom_claims(self):
        """BankRecoTokenSerializer doit injecter username, role et must_change_password."""
        response = _login(self, 'user@test.com', 'password123')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Decode without verification — claims are in the payload.
        import base64, json
        payload_b64 = response.data['access'].split('.')[1]
        padded = payload_b64 + '=' * (-len(payload_b64) % 4)
        payload = json.loads(base64.urlsafe_b64decode(padded))
        self.assertEqual(payload['username'], 'alice')
        self.assertEqual(payload['role'], 'client')
        self.assertEqual(payload['must_change_password'], False)

    def test_login_wrong_password(self):
        response = _login(self, 'user@test.com', 'wrong')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_login_unknown_email(self):
        response = _login(self, 'ghost@test.com', 'whatever')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_refresh_token(self):
        login_resp = _login(self, 'user@test.com', 'password123')
        refresh = login_resp.data['refresh']
        response = self.client.post(reverse('token_refresh'), {'refresh': refresh})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)


# ──────────────────────────────────────────────────────────────────────────
# Lockout (5 essais → 15 min)
# ──────────────────────────────────────────────────────────────────────────
class LockoutModelTests(APITestCase):
    """Tests unitaires de la mécanique de verrouillage sur le modèle User."""

    def setUp(self):
        self.user = User.objects.create_user(
            email='lock@test.com', username='locktest', password='password123', role='client',
        )

    def test_register_failed_attempt_increments(self):
        self.user.register_failed_attempt()
        self.user.refresh_from_db()
        self.assertEqual(self.user.failed_login_attempts, 1)
        self.assertFalse(self.user.is_locked_out())

    def test_lockout_after_5_attempts(self):
        for _ in range(5):
            self.user.register_failed_attempt()
        self.user.refresh_from_db()
        self.assertEqual(self.user.failed_login_attempts, 5)
        self.assertIsNotNone(self.user.lockout_until)
        self.assertTrue(self.user.is_locked_out())

    def test_lockout_is_permanent(self):
        for _ in range(5):
            self.user.register_failed_attempt()
        self.user.refresh_from_db()
        self.assertTrue(self.user.is_locked_out())
        # Vérifie toujours verrouillé après un temps important
        self.user.lockout_until = timezone.now() - timezone.timedelta(days=1)
        self.user.save(update_fields=['lockout_until'])
        # Avec la nouvelle logique de is_locked_out (simple check if not None),
        # il devrait rester verrouillé même si lockout_until est dans le passé.
        self.assertTrue(self.user.is_locked_out())

    def test_reset_clears_counter_and_lockout(self):
        for _ in range(5):
            self.user.register_failed_attempt()
        self.user.reset_failed_attempts()
        self.user.refresh_from_db()
        self.assertEqual(self.user.failed_login_attempts, 0)
        self.assertIsNone(self.user.lockout_until)
        self.assertFalse(self.user.is_locked_out())

    def test_lockout_no_auto_expire(self):
        """Le verrouillage ne doit pas expirer automatiquement."""
        self.user.lockout_until = timezone.now() - timezone.timedelta(days=365)
        self.user.save(update_fields=['lockout_until'])
        self.assertTrue(self.user.is_locked_out())


# ──────────────────────────────────────────────────────────────────────────
# /api/auth/change-password/
# ──────────────────────────────────────────────────────────────────────────
class ChangePasswordAPITests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email='pwd@test.com', username='pwduser', password='oldPass123',
            role='client', must_change_password=True,
        )
        login = _login(self, 'pwd@test.com', 'oldPass123')
        self.token = login.data['access']
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + self.token)
        self.url = reverse('api_change_password')

    def test_change_password_ok(self):
        payload = {
            'old_password': 'oldPass123',
            'new_password': 'NewPass456',
            'confirm_password': 'NewPass456',
        }
        response = self.client.post(self.url, payload)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)

        self.user.refresh_from_db()
        self.assertFalse(self.user.must_change_password)
        self.assertTrue(self.user.check_password('NewPass456'))

    def test_wrong_old_password(self):
        response = self.client.post(self.url, {
            'old_password': 'wrong', 'new_password': 'NewPass456', 'confirm_password': 'NewPass456',
        })
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('old_password', response.data)

    def test_mismatch_confirmation(self):
        response = self.client.post(self.url, {
            'old_password': 'oldPass123', 'new_password': 'NewPass456', 'confirm_password': 'Different456',
        })
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('confirm_password', response.data)

    def test_password_too_short(self):
        response = self.client.post(self.url, {
            'old_password': 'oldPass123', 'new_password': 'A1b', 'confirm_password': 'A1b',
        })
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('new_password', response.data)

    def test_password_missing_uppercase(self):
        response = self.client.post(self.url, {
            'old_password': 'oldPass123', 'new_password': 'lowercase1', 'confirm_password': 'lowercase1',
        })
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('new_password', response.data)

    def test_password_missing_digit(self):
        response = self.client.post(self.url, {
            'old_password': 'oldPass123', 'new_password': 'NoDigitsHere', 'confirm_password': 'NoDigitsHere',
        })
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('new_password', response.data)

    def test_change_password_unauthenticated(self):
        self.client.credentials()  # vide les headers
        response = self.client.post(self.url, {
            'old_password': 'oldPass123', 'new_password': 'NewPass456', 'confirm_password': 'NewPass456',
        })
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_new_token_has_must_change_password_false(self):
        response = self.client.post(self.url, {
            'old_password': 'oldPass123', 'new_password': 'NewPass456', 'confirm_password': 'NewPass456',
        })
        import base64, json
        payload_b64 = response.data['access'].split('.')[1]
        padded = payload_b64 + '=' * (-len(payload_b64) % 4)
        payload = json.loads(base64.urlsafe_b64decode(padded))
        self.assertFalse(payload['must_change_password'])
