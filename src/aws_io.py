"""AWS adapters for S3 evidence, SES formatted email and SNS canonical fan-out."""

from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timezone
from typing import Any

import boto3


def _safe_key(value: str) -> str:
    readable = re.sub(r"[^A-Za-z0-9._-]+", "-", value).strip("-")[:80]
    digest = hashlib.sha256(value.encode("utf-8")).hexdigest()[:12]
    return f"{readable or 'event'}-{digest}"


def _prefix(folder: str, event_key: str) -> str:
    now = datetime.now(timezone.utc)
    return f"{folder}/{now:%Y/%m/%d}/{_safe_key(event_key)}"


def save_raw(bucket: str, event_key: str, event: dict[str, Any]) -> str:
    key = f"{_prefix('raw-notifications', event_key)}.json"
    boto3.client("s3").put_object(
        Bucket=bucket,
        Key=key,
        Body=json.dumps(event, indent=2, default=str).encode("utf-8"),
        ContentType="application/json",
        ServerSideEncryption="AES256",
    )
    return key


def save_report(bucket: str, event_key: str, report_json: str, report_html: str) -> dict[str, str]:
    base = _prefix("ai-generated", event_key)
    json_key = f"{base}.json"
    html_key = f"{base}.html"
    s3 = boto3.client("s3")
    s3.put_object(Bucket=bucket, Key=json_key, Body=report_json.encode("utf-8"), ContentType="application/json", ServerSideEncryption="AES256")
    s3.put_object(Bucket=bucket, Key=html_key, Body=report_html.encode("utf-8"), ContentType="text/html; charset=utf-8", ServerSideEncryption="AES256")
    return {"json_key": json_key, "html_key": html_key}


def save_failure(bucket: str, event_key: str, stage: str, reason: str) -> str:
    key = f"{_prefix('failed-validations', event_key)}-{stage}.json"
    body = {"stage": stage, "reason": reason[:1200], "recorded_at": datetime.now(timezone.utc).isoformat()}
    boto3.client("s3").put_object(Bucket=bucket, Key=key, Body=json.dumps(body, indent=2).encode("utf-8"), ContentType="application/json", ServerSideEncryption="AES256")
    return key


def send_formatted_email(sender: str, recipients: list[str], report: dict[str, Any], html_body: str, text_body: str) -> str:
    recipients = [value.strip() for value in recipients if value and value.strip()]
    if not recipients:
        return ""
    subject = f"[{report['severity']}] AWS Health: {report['service']} · {report['region']}"[:200]
    response = boto3.client("sesv2").send_email(
        FromEmailAddress=sender,
        Destination={"ToAddresses": recipients},
        Content={
            "Simple": {
                "Subject": {"Data": subject, "Charset": "UTF-8"},
                "Body": {
                    "Html": {"Data": html_body, "Charset": "UTF-8"},
                    "Text": {"Data": text_body, "Charset": "UTF-8"},
                },
            }
        },
    )
    return str(response.get("MessageId", ""))


def publish_canonical_report(topic_arn: str, report: dict[str, Any], slack_payload: dict[str, Any]) -> str:
    payload = {"report": report, "slack_payload": slack_payload}
    response = boto3.client("sns").publish(
        TopicArn=topic_arn,
        Subject=f"[{report['severity']}] AWS Health: {report['service']} {report['region']}"[:100],
        Message=json.dumps(payload, ensure_ascii=False, default=str),
        MessageAttributes={
            "service": {"DataType": "String", "StringValue": report["service"][:256]},
            "region": {"DataType": "String", "StringValue": report["region"][:256]},
            "severity": {"DataType": "String", "StringValue": report["severity"][:256]},
        },
    )
    return str(response.get("MessageId", ""))
