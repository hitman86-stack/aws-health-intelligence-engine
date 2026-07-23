"""Deterministic AWS Health event parsing and severity classification."""

from __future__ import annotations

import json
from typing import Any


def _text(value: Any, default: str = "Not specified") -> str:
    if value is None:
        return default
    if isinstance(value, (dict, list)):
        return json.dumps(value, default=str)
    value = str(value).strip()
    return value or default


def _description(detail: dict[str, Any]) -> str:
    descriptions = detail.get("eventDescription") or []
    if descriptions and isinstance(descriptions, list):
        latest = descriptions[-1]
        if isinstance(latest, dict):
            return _text(latest.get("latestDescription"))
    return _text(detail.get("description"))


def classify_severity(actionability: str, status: str, category: str) -> str:
    actionability = actionability.upper()
    status = status.lower()
    category = category.lower()
    if actionability == "ACTION_REQUIRED" and status in {"open", "upcoming"}:
        return "High"
    if actionability == "ACTION_MAY_BE_REQUIRED" or category in {"issue", "scheduledchange"}:
        return "Medium"
    return "Informational"


def parse_health_event(event: dict[str, Any]) -> dict[str, Any]:
    detail = event.get("detail") or {}
    if not isinstance(detail, dict):
        raise ValueError("Event detail must be a JSON object")

    account_id = _text(event.get("account") or detail.get("affectedAccount"))
    account_alias = _text(detail.get("accountAlias"), f"AWS Account {account_id[-4:]}")
    actionability = _text(detail.get("actionability"), "Not specified")
    status = _text(detail.get("statusCode"), "Not specified")
    category = _text(detail.get("eventTypeCategory"), "Not specified")
    communication_id = _text(detail.get("communicationId") or event.get("id"))
    event_id = _text(event.get("id") or communication_id)

    entities = detail.get("affectedEntities") or []
    if not isinstance(entities, list):
        entities = []
    affected_resources = [
        _text(item.get("entityValue"))
        for item in entities
        if isinstance(item, dict) and item.get("entityValue")
    ]

    return {
        "event_key": f"health:{communication_id}",
        "event_id": event_id,
        "communication_id": communication_id,
        "source": _text(event.get("source"), "aws.health"),
        "service": _text(detail.get("service")),
        "region": _text(detail.get("eventRegion") or event.get("region")),
        "account_id": account_id,
        "account_alias": account_alias,
        "status": status,
        "actionability": actionability,
        "event_type": _text(detail.get("eventTypeCode")),
        "event_category": category,
        "start_time": _text(detail.get("startTime")),
        "end_time": _text(detail.get("endTime")),
        "description": _description(detail),
        "affected_resources": affected_resources,
        "affected_resource_count": len(affected_resources),
        "severity": classify_severity(actionability, status, category),
        "owner": _text(detail.get("owner"), "Cloud Operations Team"),
    }
