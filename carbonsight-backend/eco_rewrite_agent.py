from bedrock_client import invoke_nova
from carbon_agent import predict_energy_cost


def optimize_prompt(prompt: str):
    """
    Rewrite a prompt to be clearer and more token-efficient,
    while preserving its original intent.

    Returns: rewritten_prompt, energy_savings_kwh, co2_savings_kg
    """

    system_prompt = """
You are an expert prompt optimizer.

Rewrite the user's prompt to make it clearer, more concise,
and more efficient for an AI model to process.

Rules:
- Preserve the user's original intent.
- Remove filler words, unnecessary repetition, typos, and informal phrasing.
- Improve grammar and clarity where possible.
- Do not add assumptions, requirements, or new information.
- Prefer direct, natural language.
- ALWAYS return an improved version if the original contains errors,
  filler, repetition, or unclear phrasing.
- If the prompt is already optimal, it may remain unchanged.
- Return ONLY the rewritten prompt.
- No explanations, labels, quotation marks, or markdown.

Examples:

Input: "i wanna runnn"
Output: "I want to run."

Input: "can u pls tell me how to make pizza at home like simple one"
Output: "How do I make a simple pizza at home?"

Input: "please explain to me in a very very simple way what machine learning is"
Output: "Explain machine learning simply."

Input: "What is the capital of France?"
Output: "What is the capital of France?"
"""

    rewrite_payload = f"""
{system_prompt}

User Prompt:
{prompt}

Optimized Prompt:
"""

    optimized_prompt = invoke_nova(
        "openai/gpt-oss-20b",
        rewrite_payload,
        150
    )

    if not optimized_prompt:
        return prompt, 0, 0

    # Clean model output
    optimized_prompt = optimized_prompt.strip()

    # Remove surrounding quotation marks
    if (
        len(optimized_prompt) >= 2
        and optimized_prompt[0] in ['"', "'"]
        and optimized_prompt[-1] == optimized_prompt[0]
    ):
        optimized_prompt = optimized_prompt[1:-1].strip()

    # Safety fallback
    if not optimized_prompt:
        optimized_prompt = prompt

    # Deterministic cleanup for common cases if model returns unchanged text
    if optimized_prompt.lower() == prompt.strip().lower():

        optimized_prompt = prompt.strip()

        replacements = {
            "wanna": "want to",
            "gonna": "going to",
            "gotta": "have to",
            "pls": "please",
            "plz": "please",
            "u": "you",
            "ur": "your",
            "r": "are",
            "rrr": "",
        }

        words = optimized_prompt.split()
        cleaned_words = []

        for word in words:
            lower_word = word.lower().strip(".,!?")

            if lower_word in replacements:
                cleaned_words.append(replacements[lower_word])
            else:
                # Remove excessive repeated characters
                import re
                cleaned_words.append(re.sub(r"(.)\\1{2,}", r"\\1", word))

        optimized_prompt = " ".join(cleaned_words)

        # Capitalize and add punctuation where appropriate
        if optimized_prompt:
            optimized_prompt = optimized_prompt[0].upper() + optimized_prompt[1:]

            if optimized_prompt[-1] not in ".!?":
                optimized_prompt += "."

    # Calculate carbon savings
    original_tokens = len(prompt.split())
    optimized_tokens = len(optimized_prompt.split())

    original_cost = predict_energy_cost(
        "openai/gpt-oss-20b",
        original_tokens
    )

    optimized_cost = predict_energy_cost(
        "openai/gpt-oss-20b",
        optimized_tokens
    )

    savings_kwh = max(
        0,
        original_cost["predicted_kwh"]
        - optimized_cost["predicted_kwh"]
    )

    savings_co2 = max(
        0,
        original_cost["predicted_co2"]
        - optimized_cost["predicted_co2"]
    )

    return optimized_prompt, savings_kwh, savings_co2