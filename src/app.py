"""Lambda entry point: parse → archive → Bedrock → report → S3 → SES/SNS."""

from __future__ import annotations

import hashlib
import logging
import os
from typing import Any

from aws_io import publish_canonical_report, save_failure, save_raw, save_report, send_formatted_email
from bedrock_client import generate_assessment
from parser import parse_health_event
from reporting import build_report, render_html, render_json, render_slack_payload, render_text

LOGGER = logging.getLogger()
LOGGER.setLevel(os.getenv("LOG_LEVEL", "INFO"))

BUCKET = os.environ["EVIDENCE_BUCKET"]
TOPIC_ARN = os.environ["NOTIFICATION_TOPIC_ARN"]
SENDER_EMAIL = os.environ["SENDER_EMAIL"]
NOTIFICATION_EMAIL = os.environ["NOTIFICATION_EMAIL"]
FRESHSERVICE_EMAIL = os.getenv("FRESHSERVICE_SUPPORT_EMAIL", "")
BEDROCK_REGION = os.getenv("BEDROCK_REGION", "us-east-1")
MODEL_ID = os.getenv("BEDROCK_MODEL_ID", "amazon.nova-micro-v1:0")


def _hash(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()[:12]


def lambda_handler(event: dict[str, Any], context: Any) -> dict[str, Any]:
    notification = parse_health_event(event)
    event_key = notification["event_key"]
    event_hash = _hash(event_key)

    raw_key = save_raw(BUCKET, event_key, event)
    LOGGER.info("notification_received service=%s region=%s severity=%s event_hash=%s", notification["service"], notification["region"], notification["severity"], event_hash)

    assessment, mode, failure_reason = generate_assessment(notification, model_id=MODEL_ID, bedrock_region=BEDROCK_REGION)
    failure_key = save_failure(BUCKET, event_key, "bedrock", failure_reason) if failure_reason else None

    report = build_report(notification, assessment, model_id=MODEL_ID, generation_mode=mode)
    report_json = render_json(report)
    report_html = render_html(report)
    report_text = render_text(report)
    slack_payload = render_slack_payload(report)

    stored = save_report(BUCKET, event_key, report_json, report_html)
    recipients = [NOTIFICATION_EMAIL, FRESHSERVICE_EMAIL]
    email_message_id = send_formatted_email(SENDER_EMAIL, recipients, report, report_html, report_text)
    sns_message_id = publish_canonical_report(TOPIC_ARN, report, slack_payload)

    LOGGER.info("report_delivered service=%s severity=%s mode=%s event_hash=%s", report["service"], report["severity"], mode, event_hash)

    return {
        "status": "success",
        "generation_mode": mode,
        "raw_key": raw_key,
        "json_key": stored["json_key"],
        "html_key": stored["html_key"],
        "failure_key": failure_key,
        "ses_message_id": email_message_id,
        "sns_message_id": sns_message_id,
    }
