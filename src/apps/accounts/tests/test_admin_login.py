from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import TestCase, override_settings
from django.urls import reverse

User = get_user_model()

# allauth keeps its rate-limit counters in the cache; the test settings may use a dummy cache.
LOCMEM_CACHE = {"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}}


@override_settings(CACHES=LOCMEM_CACHE)
class AdminLoginTests(TestCase):
    def setUp(self):
        cache.clear()  # allauth rate-limit counters would carry over between tests
        self.admin = User.objects.create_superuser("boss", "boss@example.com", "right-pass-123!")

    def test_admin_login_redirects_to_allauth_login(self):
        response = self.client.get("/admin/login/?next=/admin/")
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response["Location"].startswith(reverse("account_login")))
        self.assertIn("next=", response["Location"])

    def test_admin_login_post_does_not_authenticate(self):
        response = self.client.post("/admin/login/", {"username": "boss", "password": "right-pass-123!"})
        self.assertEqual(response.status_code, 302)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_failed_logins_are_rate_limited(self):
        url = reverse("account_login")
        # The correct password works at first...
        self.client.post(url, {"login": "boss", "password": "right-pass-123!"})
        self.assertIn("_auth_user_id", self.client.session)
        self.client.logout()
        # ...but not after 5 failed attempts for the account.
        for _ in range(5):
            self.client.post(url, {"login": "boss", "password": "wrong"})
        response = self.client.post(url, {"login": "boss", "password": "right-pass-123!"})
        self.assertNotIn("_auth_user_id", self.client.session)
        self.assertEqual(response.status_code, 200)

    def test_logged_in_staff_reaches_admin(self):
        self.client.force_login(self.admin)
        self.assertEqual(self.client.get("/admin/").status_code, 200)

    def test_non_staff_user_gets_403(self):
        self.client.force_login(User.objects.create_user("visitor", "visitor@example.com", "visitor-pass-123!"))
        # /admin/ sends them to /admin/login/, which refuses logged-in non-staff users
        self.assertEqual(self.client.get("/admin/", follow=True).status_code, 403)
