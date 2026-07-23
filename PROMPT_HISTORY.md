# Prompt History

This file records the prompts and requirements used to design the prototype. It contains no company or customer data.

1. Build an AWS Health notification intelligence engine using AWS-native AI only.
2. Use EventBridge to capture AWS Health events and invoke Lambda.
3. Keep infrastructure simple: one Lambda resource with modular Python files.
4. Separate code into orchestration, parsing, prompting, Bedrock invocation, reporting, and AWS I/O modules.
5. Store raw notifications, AI-generated JSON/HTML reports, and validation failures in separate S3 prefixes.
6. Do not send full AWS account IDs, ARNs, IPs, emails, or resource IDs to Bedrock.
7. Preserve account ID and account alias in the authorized L1 report for multi-account operations.
8. Use deterministic severity rules and use AI only for narrative summary, impact, actions, and team involvement.
9. Generate one canonical report and render the same content for email, Freshservice, Slack, S3 HTML, and S3 JSON.
10. Produce a screenshot-style dark HTML email with an orange header.
11. Use SES for formatted email delivery and SNS for canonical report fan-out to future channel adapters.
12. Include a safe deterministic fallback when Bedrock fails or returns invalid JSON.
13. Require human review and prohibit automatic production remediation.
14. Keep the repository safe for public GitHub: synthetic data only, no credentials, no private URLs, and no company/customer notifications.
