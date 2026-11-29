import json
import os
import unittest
from unittest.mock import patch

import lambda_function


def make_event(prompt="Explain adaptive AI routing.", extra=None):
    body = {"prompt": prompt}
    if extra:
        body.update(extra)

    return {
        "body": json.dumps(body),
        "rawPath": "/ask",
        "requestContext": {
            "http": {
                "method": "POST"
            }
        }
    }


class TestHandleAsk(unittest.TestCase):

    def setUp(self):
        self.env = patch.dict(
            os.environ,
            {
                "NOVA_MICRO_ID": "mock-micro",
                "NOVA_LITE_ID": "mock-lite",
                "NOVA_PRO_ID": "mock-pro",
            },
        )
        self.env.start()

    def tearDown(self):
        self.env.stop()

    # --------------------------------------------------
    # 1. Normal successful response
    # --------------------------------------------------

    @patch("lambda_function.save_to_cache")
    @patch("lambda_function.floats_to_decimal")
    @patch("lambda_function.invoke_nova")
    @patch("lambda_function.compute_actual_energy")
    @patch("lambda_function.predict_energy_cost")
    @patch("lambda_function.classify_complexity")
    @patch("lambda_function.embedding_agent")
    def test_normal_response(
        self,
        mock_embedding,
        mock_classify,
        mock_predict_energy,
        mock_actual_energy,
        mock_invoke,
        mock_decimal,
        mock_save,
    ):
        mock_embedding.return_value = {
            "cached": False,
            "embedding": [0.1, 0.2, 0.3],
        }

        mock_classify.return_value = "simple"

        mock_predict_energy.return_value = {
            "predicted_kwh": 0.0001,
            "predicted_co2": 0.000035,
            "efficiency_score": 0.9,
        }

        mock_actual_energy.return_value = {
            "predicted_kwh": 0.00005,
            "predicted_co2": 0.0000175,
        }

        mock_invoke.return_value = (
            "Adaptive routing selects models based on task complexity."
        )

        mock_decimal.return_value = [0.1, 0.2, 0.3]

        response = lambda_function.handle_ask(make_event())

        body = json.loads(response["body"])

        self.assertEqual(response["statusCode"], 200)
        self.assertFalse(body["cached"])
        self.assertIn("response", body)
        self.assertIn("execution_policy", body)
        self.assertIn("quality_gate", body)
        self.assertIn("execution_metrics", body)

        mock_invoke.assert_called()
        mock_save.assert_called_once()

        print("\n✅ Normal response test passed")

    # --------------------------------------------------
    # 2. Quality gate requests escalation
    # --------------------------------------------------

    @patch("lambda_function.evaluate_response")
    @patch("lambda_function.save_to_cache")
    @patch("lambda_function.floats_to_decimal")
    @patch("lambda_function.invoke_nova")
    @patch("lambda_function.compute_actual_energy")
    @patch("lambda_function.predict_energy_cost")
    @patch("lambda_function.classify_complexity")
    @patch("lambda_function.embedding_agent")
    def test_escalation(
        self,
        mock_embedding,
        mock_classify,
        mock_predict_energy,
        mock_actual_energy,
        mock_invoke,
        mock_decimal,
        mock_save,
        mock_quality,
    ):
        mock_embedding.return_value = {
            "cached": False,
            "embedding": [0.1, 0.2, 0.3],
        }

        mock_classify.return_value = "complex"

        mock_predict_energy.return_value = {
            "predicted_kwh": 0.0001,
            "predicted_co2": 0.000035,
            "efficiency_score": 0.9,
        }

        mock_actual_energy.return_value = {
            "predicted_kwh": 0.00005,
            "predicted_co2": 0.0000175,
        }

        mock_invoke.side_effect = [
            "Initial answer.",
            "Improved answer after escalation.",
        ]

        mock_decimal.return_value = [0.1, 0.2, 0.3]

        mock_quality.side_effect = [
            {
                "decision": "escalate",
                "passed": False,
                "escalation_recommended": True,
                "quality_score": 50,
                "quality_score_method": "mock",
            },
            {
                "decision": "pass",
                "passed": True,
                "escalation_recommended": False,
                "quality_score": 90,
                "quality_score_method": "mock",
            },
        ]

        response = lambda_function.handle_ask(
            make_event("Explain complex distributed systems architecture.")
        )

        body = json.loads(response["body"])

        self.assertEqual(response["statusCode"], 200)
        self.assertEqual(mock_invoke.call_count, 2)
        self.assertEqual(body["quality_gate"]["decision"], "pass")
        self.assertEqual(body["execution_metrics"]["escalation_count"], 1)

        print("\n✅ Escalation test passed")

    # --------------------------------------------------
    # 3. Escalation is bounded
    # --------------------------------------------------

    @patch("lambda_function.evaluate_response")
    @patch("lambda_function.save_to_cache")
    @patch("lambda_function.floats_to_decimal")
    @patch("lambda_function.invoke_nova")
    @patch("lambda_function.compute_actual_energy")
    @patch("lambda_function.predict_energy_cost")
    @patch("lambda_function.classify_complexity")
    @patch("lambda_function.embedding_agent")
    def test_bounded_escalation(
        self,
        mock_embedding,
        mock_classify,
        mock_predict_energy,
        mock_actual_energy,
        mock_invoke,
        mock_decimal,
        mock_save,
        mock_quality,
    ):
        mock_embedding.return_value = {
            "cached": False,
            "embedding": [0.1, 0.2, 0.3],
        }

        mock_classify.return_value = "simple"

        mock_predict_energy.return_value = {
            "predicted_kwh": 0.0001,
            "predicted_co2": 0.000035,
            "efficiency_score": 0.9,
        }

        mock_actual_energy.return_value = {
            "predicted_kwh": 0.00005,
            "predicted_co2": 0.0000175,
        }

        mock_invoke.return_value = "Response that needs review."

        mock_decimal.return_value = [0.1, 0.2, 0.3]

        mock_quality.return_value = {
            "decision": "review",
            "passed": False,
            "escalation_recommended": True,
            "quality_score": 50,
            "quality_score_method": "mock",
        }

        response = lambda_function.handle_ask(make_event())

        body = json.loads(response["body"])

        self.assertEqual(response["statusCode"], 200)
        self.assertLessEqual(
            mock_invoke.call_count,
            body["execution_policy"]["max_model_calls"],
        )

        print("\n✅ Bounded escalation test passed")

        # --------------------------------------------------
    # 4. Economy mode blocks escalation
    # --------------------------------------------------

    @patch("lambda_function.evaluate_response")
    @patch("lambda_function.save_to_cache")
    @patch("lambda_function.floats_to_decimal")
    @patch("lambda_function.invoke_nova")
    @patch("lambda_function.compute_actual_energy")
    @patch("lambda_function.predict_energy_cost")
    @patch("lambda_function.classify_complexity")
    @patch("lambda_function.embedding_agent")
    def test_economy_mode_blocks_escalation(
        self,
        mock_embedding,
        mock_classify,
        mock_predict_energy,
        mock_actual_energy,
        mock_invoke,
        mock_decimal,
        mock_save,
        mock_quality,
    ):
        mock_embedding.return_value = {
            "cached": False,
            "embedding": [0.1, 0.2, 0.3],
        }

        # Keep the task low-risk and simple.
        mock_classify.return_value = "simple"

        mock_predict_energy.return_value = {
            "predicted_kwh": 0.0001,
            "predicted_co2": 0.000035,
            "efficiency_score": 0.9,
        }

        mock_actual_energy.return_value = {
            "predicted_kwh": 0.00005,
            "predicted_co2": 0.0000175,
        }

        mock_invoke.return_value = "Response that needs review."

        mock_decimal.return_value = [0.1, 0.2, 0.3]

        # Deliberately recommend escalation.
        mock_quality.return_value = {
            "decision": "review",
            "passed": False,
            "escalation_recommended": True,
            "quality_score": 50,
            "quality_score_method": "mock",
        }

        response = lambda_function.handle_ask(
            make_event(
                extra={
                    "execution_mode": "economy",
                }
            )
        )

        body = json.loads(response["body"])

        self.assertEqual(response["statusCode"], 200)

        # The policy must explicitly prohibit escalation.
        self.assertFalse(
            body["execution_policy"]["escalation_allowed"]
        )

        # Despite the quality gate recommending escalation,
        # only one model call should be made.
        self.assertEqual(mock_invoke.call_count, 1)

        print("\n✅ Economy mode correctly blocks escalation")

        # --------------------------------------------------
    # 5. Planning requirement augments inference prompt
    # --------------------------------------------------

    @patch("lambda_function.save_to_cache")
    @patch("lambda_function.floats_to_decimal")
    @patch("lambda_function.invoke_nova")
    @patch("lambda_function.compute_actual_energy")
    @patch("lambda_function.predict_energy_cost")
    @patch("lambda_function.classify_complexity")
    @patch("lambda_function.embedding_agent")
    def test_planning_required_augments_prompt(
        self,
        mock_embedding,
        mock_classify,
        mock_predict_energy,
        mock_actual_energy,
        mock_invoke,
        mock_decimal,
        mock_save,
    ):

        mock_embedding.return_value = {
            "cached": False,
            "embedding": [0.1, 0.2, 0.3],
        }

        mock_classify.return_value = "complex"

        mock_predict_energy.return_value = {
            "predicted_kwh": 0.0001,
            "predicted_co2": 0.000035,
            "efficiency_score": 0.9,
        }

        mock_actual_energy.return_value = {
            "predicted_kwh": 0.00005,
            "predicted_co2": 0.0000175,
        }

        mock_invoke.return_value = "A concise answer."

        mock_decimal.return_value = [0.1, 0.2, 0.3]

        original_prompt = "Design a distributed AI routing system."

        response = lambda_function.handle_ask(
            make_event(original_prompt)
        )

        body = json.loads(response["body"])

        self.assertEqual(response["statusCode"], 200)

        # Verify policy requires planning
        self.assertTrue(
            body["execution_policy"]["planning_required"]
        )

        # Verify only one inference call was made
        self.assertEqual(mock_invoke.call_count, 1)

        # Inspect the prompt sent to the model
        actual_prompt = mock_invoke.call_args[0][1]

        # Original prompt must be preserved
        self.assertIn(original_prompt, actual_prompt)

        # Planning instructions must be present
        self.assertIn("internally identify the objective", actual_prompt)

        self.assertIn("key steps needed to solve the task", actual_prompt)

        print("\n✅ Planning requirement correctly augments prompt")

        # --------------------------------------------------
    # 6. Verification skipped when not required
    # --------------------------------------------------

    @patch("lambda_function.evaluate_response")
    @patch("lambda_function.save_to_cache")
    @patch("lambda_function.floats_to_decimal")
    @patch("lambda_function.invoke_nova")
    @patch("lambda_function.compute_actual_energy")
    @patch("lambda_function.predict_energy_cost")
    @patch("lambda_function.classify_complexity")
    @patch("lambda_function.embedding_agent")
    def test_verification_skipped_when_not_required(
        self,
        mock_embedding,
        mock_classify,
        mock_predict_energy,
        mock_actual_energy,
        mock_invoke,
        mock_decimal,
        mock_save,
        mock_quality,
    ):

        mock_embedding.return_value = {
            "cached": False,
            "embedding": [0.1, 0.2, 0.3],
        }

        mock_classify.return_value = "simple"

        mock_predict_energy.return_value = {
            "predicted_kwh": 0.0001,
            "predicted_co2": 0.000035,
            "efficiency_score": 0.9,
        }

        mock_actual_energy.return_value = {
            "predicted_kwh": 0.00005,
            "predicted_co2": 0.0000175,
        }

        mock_invoke.return_value = "A simple answer."

        mock_decimal.return_value = [0.1, 0.2, 0.3]

        response = lambda_function.handle_ask(
            make_event(
                "What is adaptive routing?",
                extra={"execution_mode": "adaptive"},
            )
        )

        body = json.loads(response["body"])

        self.assertEqual(response["statusCode"], 200)

        # Policy should disable verification for this request
        self.assertFalse(
            body["execution_policy"]["verification_required"]
        )

        # Quality gate must not run
        mock_quality.assert_not_called()

        # Only one inference call should occur
        self.assertEqual(mock_invoke.call_count, 1)

        # Quality gate response should explicitly show verification skipped
        self.assertEqual(
            body["quality_gate"]["decision"],
            "not_required",
        )

        self.assertIsNone(
            body["quality_gate"]["passed"]
        )

        # Telemetry should correctly record no verification
        self.assertFalse(
            body["execution_metrics"]["verification_performed"]
        )

        self.assertIsNone(
            body["execution_metrics"]["verification_passed"]
        )

        print("\n✅ Verification correctly skipped when not required")

        # --------------------------------------------------
    # 7. Verification runs when required
    # --------------------------------------------------

    @patch("lambda_function.evaluate_response")
    @patch("lambda_function.save_to_cache")
    @patch("lambda_function.floats_to_decimal")
    @patch("lambda_function.invoke_nova")
    @patch("lambda_function.compute_actual_energy")
    @patch("lambda_function.predict_energy_cost")
    @patch("lambda_function.classify_complexity")
    @patch("lambda_function.embedding_agent")
    def test_verification_runs_when_required(
        self,
        mock_embedding,
        mock_classify,
        mock_predict_energy,
        mock_actual_energy,
        mock_invoke,
        mock_decimal,
        mock_save,
        mock_quality,
    ):

        mock_embedding.return_value = {
            "cached": False,
            "embedding": [0.1, 0.2, 0.3],
        }

        mock_classify.return_value = "complex"

        mock_predict_energy.return_value = {
            "predicted_kwh": 0.0001,
            "predicted_co2": 0.000035,
            "efficiency_score": 0.9,
        }

        mock_actual_energy.return_value = {
            "predicted_kwh": 0.00005,
            "predicted_co2": 0.0000175,
        }

        mock_invoke.return_value = "A complex answer."

        mock_decimal.return_value = [0.1, 0.2, 0.3]

        mock_quality.return_value = {
            "decision": "pass",
            "passed": True,
            "escalation_recommended": False,
            "quality_score": 90,
            "quality_score_method": "mock",
        }

        response = lambda_function.handle_ask(
            make_event("Design a fault-tolerant distributed system.")
        )

        body = json.loads(response["body"])

        self.assertEqual(response["statusCode"], 200)

        # Policy requires verification for complex tasks
        self.assertTrue(
            body["execution_policy"]["verification_required"]
        )

        # Quality gate must run
        mock_quality.assert_called_once()

        # Only one inference call is needed because verification passes
        self.assertEqual(mock_invoke.call_count, 1)

        # Verify result is reflected in API
        self.assertEqual(
            body["quality_gate"]["decision"],
            "pass",
        )

        self.assertTrue(
            body["quality_gate"]["passed"]
        )

        # Telemetry must accurately reflect verification
        self.assertTrue(
            body["execution_metrics"]["verification_performed"]
        )

        self.assertTrue(
            body["execution_metrics"]["verification_passed"]
        )

        print("\n✅ Verification correctly runs when required")

    # --------------------------------------------------
    # 4. Semantic cache hit
    # --------------------------------------------------

    @patch("lambda_function.embedding_agent")
    def test_cache_hit(self, mock_embedding):
        mock_embedding.return_value = {
            "cached": True,
            "response": "Previously cached answer.",
            "modelUsed": "mock-micro",
        }

        response = lambda_function.handle_ask(make_event())

        body = json.loads(response["body"])

        self.assertEqual(response["statusCode"], 200)
        self.assertTrue(body["cached"])
        self.assertEqual(body["response"], "Previously cached answer.")
        self.assertEqual(body["energy_used_kwh"], 0)

        print("\n✅ Cache-hit test passed")

    # --------------------------------------------------
    # 5. Missing model configuration
    # --------------------------------------------------

    @patch("lambda_function.embedding_agent")
    @patch.dict(
        os.environ,
        {
            "NOVA_MICRO_ID": "",
            "NOVA_LITE_ID": "",
            "NOVA_PRO_ID": "",
        },
    )
    def test_missing_model_configuration(self, mock_embedding):
        mock_embedding.return_value = {
            "cached": False,
            "embedding": [0.1, 0.2, 0.3],
        }

        response = lambda_function.handle_ask(make_event())

        body = json.loads(response["body"])

        self.assertEqual(response["statusCode"], 500)
        self.assertIn("Model not configured", body["error"])

        print("\n✅ Missing-model configuration test passed")


if __name__ == "__main__":
    unittest.main(verbosity=2)