from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from accounts.models import Permission, Role, RolePermission, UserCompany
from core.models import AuditLog
from organization.models import Company


class CoreAccessTests(TestCase):
    def setUp(self):
        self.company = Company.objects.create(name="PT Test", code="TEST")
        self.permission = Permission.objects.create(
            code="inventory.view_product",
            name="Lihat Produk",
            module="inventory",
        )
        self.role = Role.objects.create(name="Viewer", code="viewer")
        RolePermission.objects.create(role=self.role, permission=self.permission)
        self.user = get_user_model().objects.create_user(
            username="viewer",
            email="viewer@example.test",
            password="test-only-password",
        )
        UserCompany.objects.create(
            user=self.user,
            company=self.company,
            role=self.role,
            is_default=True,
            is_active=True,
        )

    def test_dashboard_requires_login(self):
        response = self.client.get(reverse("core:dashboard"))

        self.assertEqual(response.status_code, 302)
        self.assertIn("/accounts/login/", response["Location"])

    def test_role_permission_is_scoped_to_company(self):
        other_company = Company.objects.create(name="PT Other", code="OTHER")

        self.assertTrue(
            self.user.has_nexus_perm("inventory.view_product", self.company)
        )
        self.assertFalse(
            self.user.has_nexus_perm("inventory.view_product", other_company)
        )
        self.assertEqual(self.role.get_permission_codes(), {"inventory.view_product"})

    def test_select_company_rejects_external_next_url(self):
        self.client.force_login(self.user)

        response = self.client.post(
            reverse("core:select_company"),
            {
                "company_id": self.company.pk,
                "next": "https://example.invalid/phishing",
            },
        )

        self.assertRedirects(
            response,
            reverse("core:dashboard"),
            fetch_redirect_response=False,
        )

    def test_audit_log_records_actor_and_company(self):
        entry = AuditLog.log(
            user=self.user,
            action=AuditLog.Action.UPDATE,
            company=self.company,
            message="Updated test record",
            ip_address="127.0.0.1",
        )

        self.assertEqual(entry.user, self.user)
        self.assertEqual(entry.company, self.company)
        self.assertEqual(entry.action, AuditLog.Action.UPDATE)
