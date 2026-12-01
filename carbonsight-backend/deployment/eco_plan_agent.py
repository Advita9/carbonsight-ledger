from bedrock_client import invoke_nova


def generate_plan(prompt: str):
    system_prompt = (
        "You are an execution planner for an AI system.\n"
        "Generate a practical execution plan for the user's request.\n\n"
        "Rules:\n"
        "- Generate exactly 3 to 6 steps.\n"
        "- Each step must be a concrete action.\n"
        "- Each step must begin with an action verb.\n"
        "- Keep each step concise, ideally under 15 words.\n"
        "- Do not include an introduction, conclusion, or explanation.\n"
        "- Put each step on its own line.\n"
        "- Do not number the steps.\n\n"
        f"User request: {prompt}\n\n"
        "Plan:"
    )

    plan_text = invoke_nova(
        "amazon.nova-micro-v1:0",
        prompt=system_prompt,
        max_tokens=1200
    )

    if not plan_text or not plan_text.strip():
        raise RuntimeError("Planner model returned an empty response")

    steps = [
        line.strip().lstrip("-•*0123456789. ").strip()
        for line in plan_text.splitlines()
        if line.strip()
    ]

    steps = [step for step in steps if step]

    if not steps:
        raise RuntimeError("Planner returned no usable steps")

    return steps[:6]