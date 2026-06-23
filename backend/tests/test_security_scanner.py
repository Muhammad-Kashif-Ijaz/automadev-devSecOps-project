import tempfile
import unittest
from pathlib import Path

from app.services.security_scanner import AutomadevGuardian


class SecurityScannerTests(unittest.TestCase):
    def test_finds_and_mitigates_privileged_kubernetes_container(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            manifest = root / "deployment.yaml"
            manifest.write_text(
                "apiVersion: apps/v1\nkind: Deployment\nspec:\n  template:\n    spec:\n      containers:\n"
                "        - name: app\n          securityContext:\n            privileged: true\n",
                encoding="utf-8",
            )

            guardian = AutomadevGuardian()
            findings = guardian.scan_workspace(root)
            plans = guardian.create_plans(findings)
            plan = next(plan for plan in plans if plan.patch_actions)
            result = guardian.apply_plan(root, plan, plan.approval_command)

            self.assertEqual(result["status"], "applied")
            self.assertIn("privileged: false", manifest.read_text(encoding="utf-8"))

    def test_rejects_wrong_approval_command(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "main.tf").write_text('resource "aws_s3_bucket_acl" "bad" { acl = "public-read" }\n')

            guardian = AutomadevGuardian()
            findings = guardian.scan_workspace(root)
            plan = guardian.create_plans(findings)[0]
            result = guardian.apply_plan(root, plan, "APPROVE-MITIGATION wrong")

            self.assertEqual(result["status"], "rejected")


if __name__ == "__main__":
    unittest.main()
