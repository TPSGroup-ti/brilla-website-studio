import unittest
from app.registry import ProjectRegistry, ProjectValidationError

class RegistryTests(unittest.TestCase):
    def test_creates_project_with_pending_status(self):
        registry = ProjectRegistry()
        project = registry.create({"name": "TPS Landing", "framework": "nextjs"})
        self.assertEqual(project["name"], "TPS Landing")
        self.assertEqual(project["status"], "draft")
        self.assertEqual(len(registry.list()), 1)

    def test_rejects_blank_project_name(self):
        registry = ProjectRegistry()
        with self.assertRaises(ProjectValidationError):
            registry.create({"name": "   ", "framework": "nextjs"})

    def test_rejects_unknown_deployment_target(self):
        registry = ProjectRegistry()
        with self.assertRaises(ProjectValidationError):
            registry.create({"name": "Site", "framework": "nextjs", "target": "unknown"})

    def test_provider_status_never_claims_unconfigured_connection(self):
        registry = ProjectRegistry()
        status = registry.providers()
        self.assertEqual(status["github"]["status"], "not_connected")
        self.assertEqual(status["railway"]["status"], "available_for_connection")
        self.assertEqual(status["render"]["status"], "workspace_confirmation_required")
        self.assertEqual(status["vercel"]["status"], "available_for_connection")

if __name__ == "__main__":
    unittest.main()
