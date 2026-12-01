import csv
import json
import unittest
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).parent


class AccessReviewTests(unittest.TestCase):
    def test_fixture_covers_lifecycle_without_claiming_live_evidence(self):
        with (ROOT / "access-review.csv").open(newline="") as stream:
            case_ids = [row["case"] for row in csv.DictReader(stream)]
        rows = json.loads((ROOT / "fixtures/access-observations.json").read_text())
        self.assertCountEqual([row["case"] for row in rows], case_ids)
        for row in rows:
            self.assertEqual(row["source"], "synthetic")
            self.assertIsNotNone(datetime.fromisoformat(row["at"].replace("Z", "+00:00")).utcoffset())
        facts = {row["case"]: row["observation"] for row in rows}
        self.assertFalse(facts["joiner"]["new_role_available"])
        self.assertEqual(facts["assigned-reader"]["evidence_read"], "allowed")
        self.assertEqual(facts["restricted-reader"]["containment_change"], "denied")
        self.assertFalse(facts["mover"]["new_role_available"])
        self.assertEqual(facts["mover"]["existing_session"], "active_until_expiry")
        self.assertEqual(facts["leaver"], {"new_sign_in": "blocked", "existing_session": "expired"})

    def test_read_policy_is_limited_to_one_example_prefix(self):
        policy = json.loads((ROOT / "permission-set-policy.json").read_text())
        self.assertEqual(len(policy["Statement"]), 1)
        rule = policy["Statement"][0]
        self.assertEqual(rule["Effect"], "Allow")
        self.assertEqual(rule["Action"], ["s3:GetObject"])
        self.assertEqual(rule["Resource"], "arn:aws:s3:::example-evidence-bucket/cases/training/*")
