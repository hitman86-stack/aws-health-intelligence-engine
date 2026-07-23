import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from reporting import build_report, render_html, render_slack_payload


class ReportingTests(unittest.TestCase):
    def test_renderers_use_same_report(self):
        notification = {
            "event_key": "health:1", "event_id": "1", "service": "EC2", "region": "ap-south-1",
            "account_id": "123456789012", "account_alias": "Prod", "severity": "High", "status": "open",
            "owner": "Cloud Operations Team", "event_type": "TEST", "start_time": "now", "end_time": "none",
            "affected_resources": [], "affected_resource_count": 0,
        }
        assessment = {
            "title": "Test", "summary": "Summary", "customer_impact": "Impact",
            "recommended_actions": ["Action"], "required_team_involvement": ["Cloud Ops"],
            "impacted_version": "v1", "proposed_version": "v2", "known_limitations": [],
            "review_note": "Review required",
        }
        report = build_report(notification, assessment, model_id="model", generation_mode="test")
        self.assertIn("AWS HEALTH INTELLIGENCE REPORT", render_html(report))
        self.assertEqual(render_slack_payload(report)["text"], "[High] AWS Health: EC2 ap-south-1")


if __name__ == "__main__":
    unittest.main()
