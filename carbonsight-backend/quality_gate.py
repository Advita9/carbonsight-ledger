
"""
CarbonSight Quality Gate

Evaluates observable response-quality signals and determines
whether an execution should pass, be reviewed, or be escalated.

This MVP gate is heuristic-based. It does NOT claim to determine
semantic correctness or factual accuracy.
"""

from typing import Dict, Any, Optional


QUALITY_GATE_VERSION = "1.0"


def _contains_code(prompt: str) -> bool:
    keywords = [
        "code",
        "python",
        "javascript",
        "function",
        "program",
        "implement",
        "script",
    ]

    prompt_lower = prompt.lower()

    return any(
        keyword in prompt_lower
        for keyword in keywords
    )


def _asks_for_list(prompt: str) -> bool:
    keywords = [
        "list",
        "bullet points",
        "enumerate",
        "steps",
        "top ",
        "multiple",
    ]

    prompt_lower = prompt.lower()

    return any(
        keyword in prompt_lower
        for keyword in keywords
    )


def _asks_for_explanation(prompt: str) -> bool:
    keywords = [
        "explain",
        "why",
        "how",
        "compare",
        "analyze",
        "analysis",
        "reason",
    ]

    prompt_lower = prompt.lower()

    return any(
        keyword in prompt_lower
        for keyword in keywords
    )


def evaluate_response(
    prompt: str,
    response: str,
    policy: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Evaluate observable response quality signals.

    Returns:
        quality score,
        signals,
        decision,
        escalation recommendation.
    """

    policy = policy or {}
    response = response or ""
    prompt = prompt or ""

    score = 100
    signals = []

    response_stripped = response.strip()
    response_length = len(response_stripped)

    # --------------------------------------------------
    # Signal 1: Empty response
    # --------------------------------------------------

    if not response_stripped:

        score = 0

        signals.append({
            "signal": "empty_response",
            "passed": False,
            "penalty": 100,
            "detail": "The model returned an empty response.",
        })

    else:

        signals.append({
            "signal": "non_empty_response",
            "passed": True,
            "penalty": 0,
            "detail": "A response was returned.",
        })

    # --------------------------------------------------
    # Signal 2: Extremely short response
    # --------------------------------------------------

    if response_length > 0 and response_length < 20:

        score -= 25

        signals.append({
            "signal": "response_length",
            "passed": False,
            "penalty": 25,
            "detail": "Response is unusually short.",
        })

    elif response_length >= 20:

        signals.append({
            "signal": "response_length",
            "passed": True,
            "penalty": 0,
            "detail": "Response length is above the minimum threshold.",
        })

    # --------------------------------------------------
    # Signal 3: Code-related request
    # --------------------------------------------------

    if _contains_code(prompt):

        has_code_marker = (
            "```" in response
            or "def " in response
            or "function " in response
            or "class " in response
            or "import " in response
        )

        if has_code_marker:

            signals.append({
                "signal": "code_format",
                "passed": True,
                "penalty": 0,
                "detail": "Code-related output markers detected.",
            })

        else:

            score -= 20

            signals.append({
                "signal": "code_format",
                "passed": False,
                "penalty": 20,
                "detail": "The request appears code-related, but code markers were not detected.",
            })

    # --------------------------------------------------
    # Signal 4: List-related request
    # --------------------------------------------------

    if _asks_for_list(prompt):

        has_list_format = (
            "\n-" in response
            or "\n*" in response
            or "\n1." in response
            or "\n2." in response
            or "\n•" in response
        )

        if has_list_format:

            signals.append({
                "signal": "list_format",
                "passed": True,
                "penalty": 0,
                "detail": "List formatting detected.",
            })

        else:

            score -= 10

            signals.append({
                "signal": "list_format",
                "passed": False,
                "penalty": 10,
                "detail": "The request may benefit from structured list formatting.",
            })

    # --------------------------------------------------
    # Signal 5: Explanation-related request
    # --------------------------------------------------

    if _asks_for_explanation(prompt):

        sentence_indicators = [
            ".",
            "because",
            "therefore",
            "however",
            "for example",
        ]

        has_explanation_signal = any(
            indicator in response.lower()
            for indicator in sentence_indicators
        )

        if has_explanation_signal:

            signals.append({
                "signal": "explanation_structure",
                "passed": True,
                "penalty": 0,
                "detail": "Basic explanation indicators detected.",
            })

        else:

            score -= 10

            signals.append({
                "signal": "explanation_structure",
                "passed": False,
                "penalty": 10,
                "detail": "Limited explanation structure detected.",
            })

    # --------------------------------------------------
    # Signal 6: Obvious error indicators
    # --------------------------------------------------

    error_indicators = [
        "i cannot answer",
        "i don't know",
        "unable to provide",
        "an error occurred",
        "internal server error",
        "exception:",
        "traceback",
    ]

    detected_errors = [
        indicator
        for indicator in error_indicators
        if indicator in response.lower()
    ]

    if detected_errors:

        score -= 20

        signals.append({
            "signal": "error_indicators",
            "passed": False,
            "penalty": 20,
            "detail": "Potential failure indicators detected.",
            "matches": detected_errors,
        })

    else:

        signals.append({
            "signal": "error_indicators",
            "passed": True,
            "penalty": 0,
            "detail": "No obvious error indicators detected.",
        })

    # --------------------------------------------------
    # Normalize score
    # --------------------------------------------------

    score = max(0, min(100, score))

    # --------------------------------------------------
    # Risk-sensitive threshold
    # --------------------------------------------------

    risk_level = policy.get(
        "risk_level",
        "low"
    )

    thresholds = {
        "low": 60,
        "medium": 70,
        "high": 80,
        "critical": 90,
    }

    required_score = thresholds.get(
        risk_level,
        70
    )

    passed = score >= required_score

    # --------------------------------------------------
    # Escalation eligibility
    # --------------------------------------------------

    escalation_allowed = policy.get(
        "escalation_allowed",
        False
    )

    max_model_calls = policy.get(
        "max_model_calls",
        1
    )

    current_model_calls = policy.get(
        "current_model_calls",
        1
    )

    can_escalate = (
        not passed
        and escalation_allowed
        and current_model_calls < max_model_calls
    )

    # --------------------------------------------------
    # Decision
    # --------------------------------------------------

    if passed:

        decision = "pass"

    elif can_escalate:

        decision = "escalate"

    else:

        decision = "review"

    # --------------------------------------------------
    # Result
    # --------------------------------------------------

    return {
        "quality_gate_version": QUALITY_GATE_VERSION,

        "quality_score": score,
        "quality_score_method": "heuristic_signals",

        "required_score": required_score,

        "passed": passed,

        "decision": decision,

        "escalation_recommended": can_escalate,

        "escalation_allowed": escalation_allowed,

        "model_calls_used": current_model_calls,
        "model_call_limit": max_model_calls,

        "risk_level": risk_level,

        "signals": signals,

        "limitations": [
            "This gate evaluates observable response signals.",
            "It does not establish factual correctness.",
            "It does not perform semantic verification.",
        ],
    }
