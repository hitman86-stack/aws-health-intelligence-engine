"""Canonical report creation plus JSON, HTML, email and Slack rendering."""

from __future__ import annotations

import html
import json
from datetime import datetime, timezone
from typing import Any


def build_report(
    notification: dict[str, Any],
    assessment: dict[str, Any],
    *,
    model_id: str,
    generation_mode: str,
) -> dict[str, Any]:
    return {
        "report_version": "1.0",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "generation_mode": generation_mode,
        "model_id": model_id,
        "event_key": notification["event_key"],
        "event_id": notification["event_id"],
        "service": notification["service"],
        "region": notification["region"],
        "aws_account_id": notification["account_id"],
        "aws_account_alias": notification["account_alias"],
        "severity": notification["severity"],
        "status": notification["status"],
        "owner": notification["owner"],
        "event_type": notification["event_type"],
        "start_time": notification["start_time"],
        "end_time": notification["end_time"],
        "affected_resources": notification["affected_resources"],
        "affected_resource_count": notification["affected_resource_count"],
        **assessment,
    }


def render_json(report: dict[str, Any]) -> str:
    return json.dumps(report, indent=2, ensure_ascii=False)


def _items(items: list[Any], tag: str) -> str:
    return "".join(f"<{tag}>{html.escape(str(item))}</{tag}>" for item in items)


def render_html(report: dict[str, Any]) -> str:
    resources = report["affected_resources"] or ["Not specified in notification."]
    return f"""<!doctype html>
<html><head><meta charset="utf-8"><title>{html.escape(report['title'])}</title></head>
<body style="margin:0;padding:24px;background:#202526;font-family:Arial,Helvetica,sans-serif;color:#e7e7e7">
<div style="max-width:760px;margin:0 auto;background:#171b1c;border:1px solid #303536;border-radius:8px;overflow:hidden">
  <div style="background:#b36b19;padding:18px 20px;color:#fff">
    <div style="font-size:11px;letter-spacing:1.4px">AWS HEALTH INTELLIGENCE REPORT</div>
    <div style="font-size:21px;font-weight:bold;margin-top:8px">{html.escape(report['service'])} · {html.escape(report['region'])}</div>
  </div>
  <div style="padding:22px 24px">
    <table role="presentation" style="width:100%;border-collapse:collapse;color:#e7e7e7;font-size:14px">
      <tr><td style="width:34%;padding:6px 0;color:#aeb3b4">Service</td><td>{html.escape(report['service'])}</td></tr>
      <tr><td style="padding:6px 0;color:#aeb3b4">Region</td><td>{html.escape(report['region'])}</td></tr>
      <tr><td style="padding:6px 0;color:#aeb3b4">AWS Account</td><td>{html.escape(report['aws_account_id'])}</td></tr>
      <tr><td style="padding:6px 0;color:#aeb3b4">Account Name</td><td>{html.escape(report['aws_account_alias'])}</td></tr>
      <tr><td style="padding:6px 0;color:#aeb3b4">Severity</td><td><span style="display:inline-block;background:#d58a25;color:#fff;border-radius:13px;padding:3px 10px;font-weight:bold">{html.escape(report['severity'])}</span></td></tr>
      <tr><td style="padding:6px 0;color:#aeb3b4">Status</td><td>{html.escape(report['status'])}</td></tr>
      <tr><td style="padding:6px 0;color:#aeb3b4">Owner</td><td>{html.escape(report['owner'])}</td></tr>
      <tr><td style="padding:6px 0;color:#aeb3b4">Event Type</td><td>{html.escape(report['event_type'])}</td></tr>
      <tr><td style="padding:6px 0;color:#aeb3b4">Scheduled Start</td><td>{html.escape(report['start_time'])}</td></tr>
      <tr><td style="padding:6px 0;color:#aeb3b4">Impacted Version</td><td>{html.escape(report['impacted_version'])}</td></tr>
      <tr><td style="padding:6px 0;color:#aeb3b4">Proposed Version</td><td>{html.escape(report['proposed_version'])}</td></tr>
    </table>

    <div style="margin-top:24px;font-size:11px;letter-spacing:1.4px;color:#aeb3b4">SUMMARY</div>
    <p style="line-height:1.6;margin-top:10px">{html.escape(report['summary'])}</p>

    <div style="margin-top:24px;font-size:11px;letter-spacing:1.4px;color:#aeb3b4">CUSTOMER IMPACT</div>
    <p style="line-height:1.6;margin-top:10px">{html.escape(report['customer_impact'])}</p>

    <div style="margin-top:24px;font-size:11px;letter-spacing:1.4px;color:#aeb3b4">RECOMMENDED ACTIONS</div>
    <ol style="line-height:1.8;padding-left:22px">{_items(report['recommended_actions'], 'li')}</ol>

    <div style="margin-top:24px;font-size:11px;letter-spacing:1.4px;color:#aeb3b4">REQUIRED TEAM INVOLVEMENT</div>
    <ul style="line-height:1.8;padding-left:22px">{_items(report['required_team_involvement'], 'li')}</ul>

    <div style="margin-top:24px;font-size:11px;letter-spacing:1.4px;color:#aeb3b4">AFFECTED RESOURCES ({report['affected_resource_count']})</div>
    <div style="margin-top:10px;background:#131617;border-left:3px solid #4b5152;padding:10px 12px;font-family:Consolas,monospace;font-size:12px;word-break:break-all">{_items(resources, 'div')}</div>

    <div style="margin-top:22px;background:#252a2b;border-left:4px solid #d58a25;padding:12px;line-height:1.5">
      <b>Human review required:</b> {html.escape(report['review_note'])}
    </div>
    <div style="margin-top:16px;color:#8f9697;font-size:11px">Generation mode: {html.escape(report['generation_mode'])} · Model: {html.escape(report['model_id'])}</div>
  </div>
</div>
</body></html>"""


def render_text(report: dict[str, Any]) -> str:
    actions = "\n".join(f"{i}. {item}" for i, item in enumerate(report["recommended_actions"], 1))
    return f"""AWS HEALTH INTELLIGENCE REPORT
{report['service']} · {report['region']}

AWS Account: {report['aws_account_alias']} ({report['aws_account_id']})
Severity: {report['severity']}
Status: {report['status']}
Owner: {report['owner']}
Event Type: {report['event_type']}
Scheduled Start: {report['start_time']}
Impacted Version: {report['impacted_version']}
Proposed Version: {report['proposed_version']}

SUMMARY
{report['summary']}

CUSTOMER IMPACT
{report['customer_impact']}

RECOMMENDED ACTIONS
{actions}

{report['review_note']}
"""


def render_slack_payload(report: dict[str, Any]) -> dict[str, Any]:
    actions = "\n".join(f"{i}. {item}" for i, item in enumerate(report["recommended_actions"], 1))
    return {
        "text": f"[{report['severity']}] AWS Health: {report['service']} {report['region']}",
        "blocks": [
            {"type": "header", "text": {"type": "plain_text", "text": "AWS Health Intelligence Report"}},
            {"type": "section", "text": {"type": "mrkdwn", "text": f"*{report['service']} · {report['region']}*\n*Severity:* {report['severity']} | *Status:* {report['status']}"}},
            {"type": "section", "fields": [
                {"type": "mrkdwn", "text": f"*Account*\n{report['aws_account_alias']} ({report['aws_account_id']})"},
                {"type": "mrkdwn", "text": f"*Owner*\n{report['owner']}"},
            ]},
            {"type": "section", "text": {"type": "mrkdwn", "text": f"*Summary*\n{report['summary']}"}},
            {"type": "section", "text": {"type": "mrkdwn", "text": f"*Customer Impact*\n{report['customer_impact']}"}},
            {"type": "section", "text": {"type": "mrkdwn", "text": f"*Recommended Actions*\n{actions}"}},
        ],
    }
