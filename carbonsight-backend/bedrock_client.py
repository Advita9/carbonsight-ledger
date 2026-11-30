import json
import boto3
import os
import urllib.request
import urllib.error


def get_bedrock_client():
    """
    Lazily initialize the Bedrock Runtime client.
    Retained for embedding functionality.
    """
    region = os.getenv("AWS_REGION") or os.getenv("AWS_DEFAULT_REGION")

    if region:
        return boto3.client("bedrock-runtime", region_name=region)

    return boto3.client("bedrock-runtime")


# ---------------------------
# TITAN EMBEDDING FUNCTION
# ---------------------------

def embed_text(text: str):
    """
    Generate semantic embeddings using Gemini.
    """
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY environment variable is not configured")

    from google import genai

    client = genai.Client(api_key=api_key)
    response = client.models.embed_content(
        model="gemini-embedding-001",
        contents=text
    )

    return response.embeddings[0].values

# ---------------------------
# GROQ CHAT COMPLETION
# ---------------------------

def invoke_nova(model_id: str, prompt: str, max_tokens: int = 200):
    """
    Calls Groq using its OpenAI-compatible Chat Completions API.

    Keeps the original invoke_nova() interface so the existing
    CarbonSight execution pipeline does not need to change.
    """

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError("GROQ_API_KEY environment variable is not configured")

    # Allow explicit override through environment configuration.
    configured_model = os.getenv("GROQ_MODEL")

    if configured_model:
        groq_model = configured_model

    else:
        # Preserve CarbonSight's model-tier routing approximately.
        requested_model = str(model_id or "").lower()

        if "micro" in requested_model or "lite" in requested_model:
            groq_model = "openai/gpt-oss-20b"
        else:
            groq_model = "openai/gpt-oss-120b"

    payload = {
        "model": groq_model,
        "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ],
        "max_tokens": max_tokens,
        "temperature": 0.5
    }

    request = urllib.request.Request(
        url="https://api.groq.com/openai/v1/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "User-Agent": "CarbonSight/1.0"
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(request, timeout=45) as response:
            data = json.loads(response.read().decode("utf-8"))

        return data["choices"][0]["message"]["content"]

    except urllib.error.HTTPError as e:
        error_body = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(
            f"Groq API HTTP {e.code}: {error_body}"
        )

    except urllib.error.URLError as e:
        raise RuntimeError(
            f"Unable to connect to Groq API: {e.reason}"
        )

    except (KeyError, IndexError, TypeError) as e:
        raise RuntimeError(
            f"Unexpected Groq API response format: {e}"
        )
