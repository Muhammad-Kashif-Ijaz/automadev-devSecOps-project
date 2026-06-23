import unittest

from app.services.deployment_generator import DeploymentSpec, generate_kubernetes_manifest, normalize_name


class DeploymentGeneratorTests(unittest.TestCase):
    def test_normalize_name(self):
        self.assertEqual(normalize_name("Payments API!!"), "payments-api")

    def test_manifest_contains_security_defaults(self):
        manifest = generate_kubernetes_manifest(
            DeploymentSpec(application_name="payments", docker_image="ghcr.io/acme/payments:v1", replicas=2)
        )

        self.assertIn("runAsNonRoot: true", manifest)
        self.assertIn("allowPrivilegeEscalation: false", manifest)
        self.assertIn("kind: HorizontalPodAutoscaler", manifest)


if __name__ == "__main__":
    unittest.main()
