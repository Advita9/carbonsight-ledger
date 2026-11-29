import os
import unittest
from unittest.mock import patch

from cost_estimator import estimate_tokens, estimate_cost_usd


class TestCostEstimator(unittest.TestCase):

    def test_estimate_tokens(self):
        self.assertEqual(estimate_tokens(""), 0)
        self.assertEqual(estimate_tokens("hello world"), 3)

    def test_estimate_cost(self):
        with patch.dict(os.environ, {
            "CARBONSIGHT_MICRO_INPUT_PRICE_PER_1M": "1.0",
            "CARBONSIGHT_MICRO_OUTPUT_PRICE_PER_1M": "2.0",
        }, clear=False):
            result = estimate_cost_usd(
                model_tier="micro",
                input_tokens=1000,
                output_tokens=500,
            )

        self.assertIsNotNone(result)
        self.assertAlmostEqual(
            result["estimated_cost_usd"],
            0.002,
        )
        self.assertEqual(
            result["estimation_method"],
            "configured_per_million_token_rates",
        )

    def test_missing_pricing_returns_none(self):
        with patch.dict(os.environ, {}, clear=True):
            result = estimate_cost_usd(
                model_tier="micro",
                input_tokens=100,
                output_tokens=100,
            )

        self.assertIsNone(result)

    def test_invalid_pricing_returns_none(self):
        with patch.dict(os.environ, {
            "CARBONSIGHT_MICRO_INPUT_PRICE_PER_1M": "invalid",
            "CARBONSIGHT_MICRO_OUTPUT_PRICE_PER_1M": "2.0",
        }, clear=True):
            result = estimate_cost_usd(
                model_tier="micro",
                input_tokens=100,
                output_tokens=100,
            )

        self.assertIsNone(result)


if __name__ == "__main__":
    unittest.main()
