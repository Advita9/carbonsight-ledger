import json
import boto3
import os


def get_bedrock_client():
    """
    Lazily initialize the Bedrock Runtime client.
    This allows local imports and mocked tests without AWS configuration.
    """
    region = os.getenv("AWS_REGION") or os.getenv("AWS_DEFAULT_REGION")

    if region:
        return boto3.client(
            "bedrock-runtime",
            region_name=region
        )

    return boto3.client("bedrock-runtime")


# ---------------------------
# TITAN EMBEDDING FUNCTION
# ---------------------------

def embed_text(text: str):
    model_id = os.getenv("EMBED_MODEL_ID")

    if not model_id:
        raise ValueError("EMBED_MODEL_ID environment variable is not configured")

    bedrock = get_bedrock_client()

    body = {
        "inputText": text
    }

    response = bedrock.invoke_model(
        body=json.dumps(body),
        modelId=model_id,
        accept="application/json",
        contentType="application/json"
    )

    data = json.loads(response["body"].read())

    return data["embedding"]


# ---------------------------
# NOVA CHAT COMPLETION
# ---------------------------

def invoke_nova(model_id: str, prompt: str, max_tokens: int = 200):
    """
    Calls Amazon Nova using the Converse API.
    """

    bedrock = get_bedrock_client()

    messages = [
        {
            "role": "user",
            "content": [
                {"text": prompt}
            ]
        }
    ]

    response = bedrock.converse(
        modelId=model_id,
        messages=messages,
        inferenceConfig={
            "maxTokens": max_tokens,
            "temperature": 0.5,
            "topP": 0.9
        }
    )

    return response["output"]["message"]["content"][0]["text"]