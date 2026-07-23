# AWS Health Intelligence — Modular Final

A simple, explainable AWS-native prototype:

`AWS Health / Demo Event → EventBridge → one modular Lambda → Bedrock → S3 → SES email + SNS canonical fan-out`

## Python modules

- `app.py` — orchestration only
- `parser.py` — deterministic extraction and severity
- `prompting.py` — redaction and prompt construction
- `bedrock_client.py` — Converse API, validation and fallback
- `reporting.py` — canonical report and channel renderers
- `aws_io.py` — S3, SES and SNS adapters

## Output parity

One canonical report object generates:

- screenshot-style HTML email through SES
- S3 HTML and JSON artifacts
- canonical SNS message with a prebuilt Slack Block Kit payload
- Freshservice email-to-ticket content when its support address is configured

## Security

- Use only synthetic data in personal AWS accounts.
- Full AWS account ID is excluded from the Bedrock prompt but retained in the authorized report.
- No secrets or credentials are stored in code.
- Raw events are stored privately and encrypted in S3 with a 30-day lifecycle.
- AI recommendations require human review and do not perform remediation.

## Deploy

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force
.\scripts\deploy.ps1 `
  -SenderEmail "verified-sender@example.com" `
  -NotificationEmail "verified-demo-recipient@example.com"
```

In SES sandbox, sender and every recipient must be verified.

## Demo

```powershell
.\scripts\send_demo_event.ps1
Start-Sleep -Seconds 20
.\scripts\tail_logs.ps1
.\scripts\show_outputs.ps1
```
