"""
Cost estimation utilities for CarbonSight.

Pricing is configurable through environment variables.
Estimates are not actual AWS billing data.
"""

import math
import os
from typing import Optional, Dict, Any


def estimate_tokens(text: str) -> int:
    """
    Rough token estimate based on word count.
    This is a heuristic, not tokenizer-based usage.
    """
    if not text:
        return 0

    return math.ceil(len(text.split()) * 1.3)


def estimate_cost_usd(
    model_tier: str,
    input_tokens: int,
    output_tokens: int,
) -> Optional[Dict[str, Any]]:
    """
    Estimate inference cost using configurable per-million-token pricing.

    Environment variables:
        CARBONSIGHT_MICRO_INPUT_PRICE_PER_1M
        CARBONSIGHT_MICRO_OUTPUT_PRICE_PER_1M
        CARBONSIGHT_LITE_INPUT_PRICE_PER_1M
        CARBONSIGHT_LITE_OUTPUT_PRICE_PER_1M
        CARBONSIGHT_PRO_INPUT_PRICE_PER_1M
        CARBONSIGHT_PRO_OUTPUT_PRICE_PER_1M

    Returns None if pricing is not configured or invalid.
    """

    tier = model_tier.lower()

    input_price_env = (
        f"CARBONSIGHT_{tier.upper()}_INPUT_PRICE_PER_1M"
    )

    output_price_env = (
        f"CARBONSIGHT_{tier.upper()}_OUTPUT_PRICE_PER_1M"
    )

    input_price = os.environ.get(input_price_env)
    output_price = os.environ.get(output_price_env)

    if input_price is None or output_price is None:
        return None

    try:
        input_price = float(input_price)
        output_price = float(output_price)
    except (TypeError, ValueError):
        return None

    if input_price < 0 or output_price < 0:
        return None

    estimated_cost = (
        (input_tokens / 1_000_000) * input_price
        + (output_tokens / 1_000_000) * output_price
    )

    return {
        "estimated_cost_usd": estimated_cost,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "pricing_source": "environment_configuration",
        "estimation_method": "configured_per_million_token_rates",
    }
