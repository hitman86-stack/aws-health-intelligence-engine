# Architecture

`AWS Health / demo.health → EventBridge → one Lambda → Bedrock → S3 → SES + SNS`

The Lambda is one deployable resource but contains separate modules for parsing, prompting, model invocation, report rendering and AWS operations. This keeps infrastructure simple while retaining code-level separation of concerns.

SNS contains the canonical report plus a prebuilt Slack Block Kit payload. Direct SNS email subscriptions are intentionally not used because they do not preserve the custom HTML design. SES sends the formatted email to the L1/demo mailbox and, optionally, the Freshservice support mailbox.
