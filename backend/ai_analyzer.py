import os
import json
import httpx
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/interactions"

async def analyze_resources(resources: list, resource_group: str):
    prompt = f"""You are an Azure cloud cost optimization expert. Analyze the following resources in resource group "{resource_group}" and identify cost issues.

Resources:
{json.dumps(resources, indent=2)}

Return ONLY valid JSON with this exact structure:
{{
  "summary": "brief overall assessment",
  "estimated_savings": "$X/month",
  "issues_count": N,
  "issues": [
    {{
      "resource_name": "name",
      "issue_type": "over-provisioned | unused | misconfigured",
      "severity": "high | medium | low",
      "explanation": "why this is costly",
      "fix_command": "az cli command to fix"
    }}
  ]
}}"""

    payload = {
        "model": "gemini-3.5-flash-lite",
        "input": prompt,
        "store": False
    }

    async with httpx.AsyncClient(timeout=httpx.Timeout(connect=10, read=240, write=30, pool=10)) as client:
        resp = await client.post(
            GEMINI_URL,
            headers={
                "Content-Type": "application/json",
                "x-goog-api-key": GEMINI_API_KEY
            },
            json=payload
        )
        resp.raise_for_status()
        data = resp.json()

    # Extract text from Gemini Interactions response structure
    text = ""
    for step in data.get("steps", []):
        if step.get("type") == "model_output":
            for part in step.get("content", []):
                if part.get("type") == "text":
                    text += part.get("text", "")

    # Clean up possible markdown code blocks
    if "```json" in text:
        text = text.split("```json")[1].split("```")[0]
    elif "```" in text:
        text = text.split("```")[1].split("```")[0]

    return json.loads(text.strip())