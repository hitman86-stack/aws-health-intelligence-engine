"""Amazon Bedrock invocation, response validation and safe fallback."""

from __future__ import annotations

import json
from typing import Any

import boto3

from prompting import build_prompt

REQUIRED_KEYS = {
    "title",
    "summary",
    "customer_impact",
    "recommended_actions",
    "required_team_involvement",
    "impacted_version",
    "proposed_version",
    "known_limitations",
    "review_note",
}


def _fallback(notification: dict[str, Any]) -> dict[str, Any]:
    return {
        "title": f"{notification['service']} AWS Health Event",
        "summary": notification["description"],
        "customer_impact": "Not specified in notification.",
        "recommended_actions": [
            "Review the original AWS Health notification and confirm the affected account and Region.",
            "Validate affected workloads, monitoring, redundancy, and maintenance readiness.",
            "Coordinate any required change with the application owner and follow the approved change process.",
        ],
        "required_team_involvement": ["Cloud Operations Team", "Application Owner"],
        "impacted_version": "Not specified in notification.",
        "proposed_version": "Not specified in notification.",
        "known_limitations": ["AI assessment was unavailable; deterministic fallback content was used."],
        "review_note": "Human review is required before any operational action.",
    }


def _validate(value: Any) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError("Model output is not a JSON object")
    missing = REQUIRED_KEYS.difference(value)
    if missing:
        raise ValueError(f"Model output missing keys: {sorted(missing)}")
    for key in ("recommended_actions", "required_team_involvement", "known_limitations"):
        if not isinstance(value[key], list):
            raise ValueError(f"Model output field {key} must be a list")
    return value


def generate_assessment(
    notification: dict[str, Any], *, model_id: str, bedrock_region: str
) -> tuple[dict[str, Any], str, str | None]:
    try:
        client = boto3.client("bedrock-runtime", region_name=bedrock_region)
        response = client.converse(
            modelId=model_id,
            messages=[{"role": "user", "content": [{"text": build_prompt(notification)}]}],
            inferenceConfig={"maxTokens": 1200, "temperature": 0.1},
        )
        text = response["output"]["message"]["content"][0]["text"]
        assessment = _validate(json.loads(text))
        return assessment, "amazon-bedrock", None
    except Exception as exc:  # fallback is intentional: AI must not be a single point of failure
        return _fallback(notification), "deterministic-fallback", f"{type(exc).__name__}: {exc}"
