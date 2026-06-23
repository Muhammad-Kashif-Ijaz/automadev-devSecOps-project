import unittest

from app.services.cost_engine import CostInput, estimate_monthly_cost


class CostEngineTests(unittest.TestCase):
    def test_estimate_has_breakdown(self):
        estimate = estimate_monthly_cost(
            CostInput(project_name="checkout", replicas=3, cpu_millicores=500, memory_mib=512, storage_gib=30)
        )

        self.assertGreater(estimate["monthly_estimate"], 0)
        self.assertIn("compute", estimate["breakdown"])
        self.assertIn("optimization_tips", estimate)


if __name__ == "__main__":
    unittest.main()
