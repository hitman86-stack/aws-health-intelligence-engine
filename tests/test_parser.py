import json
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from parser import parse_health_event


class ParserTests(unittest.TestCase):
    def test_demo_event(self):
        event = json.loads((Path(__file__).resolve().parents[1] / "events" / "demo_aws_health_event.json").read_text())
        result = parse_health_event(event)
        self.assertEqual(result["service"], "EC2")
        self.assertEqual(result["severity"], "High")
        self.assertEqual(result["account_alias"], "Production-Shared-Services")
        self.assertEqual(result["affected_resource_count"], 1)


if __name__ == "__main__":
    unittest.main()
