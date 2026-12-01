
"""
CarbonSight Execution Policy Engine

Deterministic policy layer that decides how an AI task should execute
before any model invocation takes place.

The policy considers:
- Task complexity
- Risk
- Latency preference
- Execution mode
- Budget constraints

It produces an execution plan that downstream agents can follow.
"""

from typing import Optional, Dict, Any


COMPLEXITY_LEVELS = {
    "simple": 1,
    "medium": 2,
    "complex": 3,
    "very complex": 4,
}

RISK_LEVELS = {
    "low": 1,
    "medium": 2,
    "high": 3,
    "critical": 4,
}


def normalize_complexity(complexity: str) -> str:
    """
    Normalize complexity labels from existing CarbonSight agents.
    """

    if not complexity:
        return "medium"

    complexity = complexity.strip().lower()

    aliases = {
        "very_complex": "very complex",
        "very-complex": "very complex",
        "hard": "complex",
        "difficult": "complex",
        "easy": "simple",
    }

    complexity = aliases.get(complexity, complexity)

    if complexity not in COMPLEXITY_LEVELS:
        return "medium"

    return complexity


def normalize_risk(risk_level: str) -> str:
    """
    Normalize task risk into one of four policy levels.
    """

    if not risk_level:
        return "low"

    risk_level = risk_level.strip().lower()

    aliases = {
        "moderate": "medium",
        "minimal": "low",
        "severe": "critical",
    }

    risk_level = aliases.get(risk_level, risk_level)

    if risk_level not in RISK_LEVELS:
        return "low"

    return risk_level


def assess_task_risk(prompt: str) -> str:
    """
    Lightweight deterministic risk assessment.

    This is intentionally conservative and explainable.
    It is not a substitute for a dedicated safety classifier.
    """

    prompt_lower = prompt.lower()

    high_risk_keywords = [
        "medical diagnosis",
        "diagnose",
        "prescription",
        "medication dosage",
        "legal advice",
        "lawsuit",
        "financial investment",
        "invest my money",
        "tax filing",
        "security vulnerability",
        "exploit",
        "production database",
        "delete all",
        "irreversible",
    ]

    critical_keywords = [
        "emergency",
        "life threatening",
        "suicide",
        "self harm",
        "critical infrastructure",
    ]

    if any(keyword in prompt_lower for keyword in critical_keywords):
        return "critical"

    if any(keyword in prompt_lower for keyword in high_risk_keywords):
        return "high"

    return "low"


def determine_reasoning_budget(
    complexity: str,
    risk_level: str,
    latency_preference: str,
) -> str:

    complexity_score = COMPLEXITY_LEVELS[complexity]
    risk_score = RISK_LEVELS[risk_level]

    latency_preference = latency_preference.lower()

    # High-risk tasks should not be optimized purely for speed.
    if risk_score >= 3:
        return "high"

    # Very complex tasks require deeper reasoning.
    if complexity_score >= 4:
        return "high"

    if complexity_score == 3:
        return "medium" if latency_preference == "fast" else "high"

    if complexity_score == 2:
        return "low" if latency_preference == "fast" else "medium"

    return "low"


def create_execution_policy(
    prompt: str,
    complexity: Optional[str] = None,
    risk_level: Optional[str] = None,
    latency_preference: str = "balanced",
    execution_mode: str = "adaptive",
    max_budget_usd: Optional[float] = None,
) -> Dict[str, Any]:
    """
    Generate a deterministic execution policy for an AI task.

    Parameters
    ----------
    prompt:
        User's request.

    complexity:
        Optional complexity classification.
        Can be supplied by routing_agent.classify_complexity().

    risk_level:
        Optional risk classification: low, medium, high, critical.

    latency_preference:
        fast, balanced, or quality.

    execution_mode:
        adaptive, economy, or quality.

    max_budget_usd:
        Optional user-defined execution budget.
        This is a constraint, not a cost prediction.

    Returns
    -------
    dict:
        Structured execution policy.
    """

    # Resolve complexity
    complexity = normalize_complexity(complexity)

    # Resolve risk
    if risk_level is None:
        risk_level = assess_task_risk(prompt)

    risk_level = normalize_risk(risk_level)

    latency_preference = latency_preference.lower()
    execution_mode = execution_mode.lower()

    if latency_preference not in ["fast", "balanced", "quality"]:
        latency_preference = "balanced"

    if execution_mode not in ["adaptive", "economy", "quality"]:
        execution_mode = "adaptive"

    complexity_score = COMPLEXITY_LEVELS[complexity]
    risk_score = RISK_LEVELS[risk_level]

    reasoning_budget = determine_reasoning_budget(
        complexity,
        risk_level,
        latency_preference,
    )

    # --------------------------------------------------
    # Model tier policy
    # --------------------------------------------------

    if risk_score >= 3:

    # High-risk tasks override economy preferences.
        model_tier = "pro"

    elif execution_mode == "economy":

        model_tier = "micro"

    elif execution_mode == "quality":

        model_tier = "pro"

    elif complexity_score >= 4:

        model_tier = "pro"

    elif complexity_score == 3:

        model_tier = "lite"

    else:

        model_tier = "micro"

    # --------------------------------------------------
    # Planning policy
    # --------------------------------------------------

    planning_required = (
        complexity_score >= 3
        or risk_score >= 3
    )

    # --------------------------------------------------
    # Verification policy
    # --------------------------------------------------

    verification_required = (
        complexity_score >= 3
        or risk_score >= 2
        or execution_mode == "quality"
    )

    # --------------------------------------------------
    # Execution limits
    # --------------------------------------------------

    if complexity_score >= 4 or risk_score >= 3:
        max_model_calls = 3

    elif complexity_score >= 3:
        max_model_calls = 2

    else:
        max_model_calls = 1

    # Economy mode restricts additional execution.
    if execution_mode == "economy":
        max_model_calls = min(max_model_calls, 2)

    escalation_allowed = (
        execution_mode != "economy"
        and complexity_score >= 2
        and risk_score < 4
    )

    # --------------------------------------------------
    # Token budget
    # --------------------------------------------------

    token_budgets = {
        "low": 300,
        "medium": 700,
        "high": 1500,
    }

    max_output_tokens = token_budgets[reasoning_budget]

    if execution_mode == "economy":
        max_output_tokens = min(max_output_tokens, 500)

    # --------------------------------------------------
    # Explainability
    # --------------------------------------------------

    reasons = []

    reasons.append(f"Complexity classified as {complexity}.")

    reasons.append(f"Risk classified as {risk_level}.")

    reasons.append(f"Execution mode is {execution_mode}.")

    if planning_required:
        reasons.append("Planning enabled due to task complexity or risk.")

    if verification_required:
        reasons.append("Verification enabled to improve reliability.")

    if escalation_allowed:
        reasons.append("Escalation is permitted if quality requirements are unmet.")

    else:
        reasons.append("Escalation is restricted by execution policy.")

    # --------------------------------------------------
    # Final policy object
    # --------------------------------------------------

    return {
        "policy_version": "1.0",

        "complexity": complexity,
        "risk_level": risk_level,

        "execution_mode": execution_mode,
        "latency_preference": latency_preference,

        "model_tier": model_tier,
        "reasoning_budget": reasoning_budget,

        "max_output_tokens": max_output_tokens,

        "planning_required": planning_required,
        "verification_required": verification_required,

        "max_model_calls": max_model_calls,
        "escalation_allowed": escalation_allowed,

        "max_budget_usd": max_budget_usd,

        "policy_reasons": reasons,
    }
