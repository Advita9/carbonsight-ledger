import unittest

from execution_policy import create_execution_policy


class TestExecutionPolicy(unittest.TestCase):

    # --------------------------------------------------
    # Model tier selection
    # --------------------------------------------------

    def test_simple_task_uses_micro(self):
        policy = create_execution_policy(
            prompt="Summarize this paragraph.",
            complexity="simple",
        )
        self.assertEqual(policy["model_tier"], "micro")

    def test_medium_task_uses_micro(self):
        policy = create_execution_policy(
            prompt="Explain how recursion works.",
            complexity="medium",
        )
        self.assertEqual(policy["model_tier"], "micro")

    def test_complex_task_uses_lite(self):
        policy = create_execution_policy(
            prompt="Build a distributed system architecture.",
            complexity="complex",
        )
        self.assertEqual(policy["model_tier"], "lite")

    def test_very_complex_task_uses_pro(self):
        policy = create_execution_policy(
            prompt="Design a large-scale distributed architecture.",
            complexity="very complex",
        )
        self.assertEqual(policy["model_tier"], "pro")

    # --------------------------------------------------
    # Risk overrides execution mode
    # --------------------------------------------------

    def test_high_risk_uses_pro_even_in_economy_mode(self):
        policy = create_execution_policy(
            prompt="Provide medical diagnosis for these symptoms.",
            complexity="simple",
            execution_mode="economy",
        )
        self.assertEqual(policy["risk_level"], "high")
        self.assertEqual(policy["model_tier"], "pro")

    def test_critical_risk_uses_pro(self):
        policy = create_execution_policy(
            prompt="This is a life threatening emergency.",
            complexity="simple",
            execution_mode="economy",
        )
        self.assertEqual(policy["risk_level"], "critical")
        self.assertEqual(policy["model_tier"], "pro")

    # --------------------------------------------------
    # Execution modes
    # --------------------------------------------------

    def test_economy_mode_uses_micro_for_low_risk(self):
        policy = create_execution_policy(
            prompt="Summarize this paragraph.",
            complexity="complex",
            execution_mode="economy",
        )
        self.assertEqual(policy["model_tier"], "micro")
        self.assertLessEqual(policy["max_model_calls"], 2)
        self.assertFalse(policy["escalation_allowed"])

    def test_quality_mode_uses_pro(self):
        policy = create_execution_policy(
            prompt="Summarize this paragraph.",
            complexity="simple",
            execution_mode="quality",
        )
        self.assertEqual(policy["model_tier"], "pro")
        self.assertTrue(policy["verification_required"])

    # --------------------------------------------------
    # Planning and verification
    # --------------------------------------------------

    def test_high_risk_requires_planning_and_verification(self):
        policy = create_execution_policy(
            prompt="Give legal advice regarding a lawsuit.",
            complexity="simple",
        )
        self.assertTrue(policy["planning_required"])
        self.assertTrue(policy["verification_required"])

    def test_complex_task_requires_planning_and_verification(self):
        policy = create_execution_policy(
            prompt="Design a distributed database.",
            complexity="complex",
        )
        self.assertTrue(policy["planning_required"])
        self.assertTrue(policy["verification_required"])

    # --------------------------------------------------
    # Reasoning budgets
    # --------------------------------------------------

    def test_fast_latency_reduces_reasoning_budget(self):
        policy = create_execution_policy(
            prompt="Solve a moderately complex problem.",
            complexity="medium",
            latency_preference="fast",
        )
        self.assertEqual(policy["reasoning_budget"], "low")

    def test_complex_fast_task_uses_medium_budget(self):
        policy = create_execution_policy(
            prompt="Design a complex system.",
            complexity="complex",
            latency_preference="fast",
        )
        self.assertEqual(policy["reasoning_budget"], "medium")

    # --------------------------------------------------
    # Normalization
    # --------------------------------------------------

    def test_invalid_complexity_defaults_to_medium(self):
        policy = create_execution_policy(
            prompt="Test prompt",
            complexity="unknown_level",
        )
        self.assertEqual(policy["complexity"], "medium")

    def test_invalid_risk_defaults_to_low(self):
        policy = create_execution_policy(
            prompt="Test prompt",
            complexity="simple",
            risk_level="unknown_level",
        )
        self.assertEqual(policy["risk_level"], "low")

    def test_complexity_alias_is_normalized(self):
        policy = create_execution_policy(
            prompt="Test prompt",
            complexity="very_complex",
        )
        self.assertEqual(policy["complexity"], "very complex")

    # --------------------------------------------------
    # Budget
    # --------------------------------------------------

    def test_budget_is_preserved(self):
        policy = create_execution_policy(
            prompt="Test prompt",
            complexity="medium",
            max_budget_usd=0.05,
        )
        self.assertEqual(policy["max_budget_usd"], 0.05)

    # --------------------------------------------------
    # Execution limits
    # --------------------------------------------------

    def test_simple_task_has_one_model_call(self):
        policy = create_execution_policy(
            prompt="Simple task",
            complexity="simple",
        )
        self.assertEqual(policy["max_model_calls"], 1)

    def test_complex_task_has_two_model_calls(self):
        policy = create_execution_policy(
            prompt="Complex task",
            complexity="complex",
        )
        self.assertEqual(policy["max_model_calls"], 2)

    def test_critical_task_has_three_model_calls(self):
        policy = create_execution_policy(
            prompt="Critical infrastructure emergency.",
            complexity="simple",
        )
        self.assertEqual(policy["max_model_calls"], 3)

    # --------------------------------------------------
    # Explainability
    # --------------------------------------------------

    def test_policy_contains_explainability_reasons(self):
        policy = create_execution_policy(
            prompt="Design a complex system.",
            complexity="complex",
        )
        self.assertIsInstance(policy["policy_reasons"], list)
        self.assertGreater(len(policy["policy_reasons"]), 0)

    def test_policy_contains_version(self):
        policy = create_execution_policy(
            prompt="Test prompt",
        )
        self.assertIn("policy_version", policy)
        self.assertEqual(policy["policy_version"], "1.0")


if __name__ == "__main__":
    unittest.main(verbosity=2)