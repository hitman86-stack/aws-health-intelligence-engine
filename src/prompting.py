"""Sensitive-data redaction and grounded Bedrock prompt construction."""

from __future__ import annotations

import json
import re
from typing import Any

PATTERNS = [
    (re.compile(r"\b\d{12}\b"), "[REDACTED_ACCOUNT]"),
    (re.compile(r"arn:(aws[a-zA-Z-]*)?:[^\s,\"']+"), "[REDACTED_ARN]"),
    (re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b"), "[REDACTED_IP]"),
    (re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"), "[REDACTED_EMAIL]"),
    (re.compile(r"\b(?:i|ami|vpc|subnet|vol|sg)-[0-9a-fA-F]{8,17}\b"), "[REDACTED_RESOURCE]"),
]


def redact_text(value: str) -> str:
    output = value
    for pattern, replacement in PATTERNS:
        output = pattern.sub(replacement, output)
    return output


def sanitize_for_ai(notification: dict[str, Any]) -> dict[str, Any]:
    """Keep useful account alias but exclude the full account ID from AI input."""
    return {
        "service": notification["service"],
        "region": notification["region"],
        "account_context": notification["account_alias"],
        "severity": notification["severity"],
        "status": notification["status"],
        "actionability": notification["actionability"],
        "event_type": notification["event_type"],
        "event_category": notification["event_category"],
        "start_time": notification["start_time"],
        "end_time": notification["end_time"],
        "description": redact_text(notification["description"]),
        "affected_resource_count": notification["affected_resource_count"],
    }


def build_prompt(notification: dict[str, Any]) -> str:
    payload = json.dumps(sanitize_for_ai(notification), indent=2, ensure_ascii=False)
    return f"""You are an AWS Cloud Operations analyst.
Convert the sanitized AWS Health event below into an actionable operational report.

Rules:
- Use only supplied facts. Do not invent versions, dates, causes, resources, or impact.
- Keep wording concise and suitable for L1 operations engineers.
- Recommendations must be verification, coordination, planning, or change-preparation steps.
- Never propose automatic production remediation.
- Missing information must be written as: Not specified in notification.
- Return valid JSON only, with exactly these keys:
  title, summary, customer_impact, recommended_actions,
  required_team_involvement, impacted_version, proposed_version,
  known_limitations, review_note.
- recommended_actions, required_team_involvement, and known_limitations must be JSON arrays.

Sanitized event:
{payload}
"""
