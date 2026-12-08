import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from build_topic_profile import build, quote, slug  # noqa: E402
from validate import validate_document  # noqa: E402


class TopicProfileTests(unittest.TestCase):
    def test_builds_valid_wrapper(self):
        topic = json.loads((ROOT / "examples/drug-delivery/topic.json").read_text())
        profile = build(topic)
        self.assertEqual(profile["format"], "neurodaily.profile")
        self.assertIn("drug delivery", profile["config"]["search"]["query"])
        self.assertIn("AND NOT", profile["config"]["search"]["query"])
        errors, _ = validate_document(profile)
        self.assertEqual(errors, [])

    def test_rejects_empty_topic(self):
        with self.assertRaises(ValueError):
            build({})

    def test_windows_keep_daily_and_manual_trials_distinct(self):
        windows = build({"topic": "drug delivery"})["config"]["windows"]
        self.assertEqual(windows["daily_trials_hours"], 36)
        self.assertEqual(windows["trials_hours"], 168)
        self.assertEqual(windows["funding_hours"], 168)

    def test_supplied_profile_is_slugified(self):
        profile = build({"topic": "drug delivery", "profile": "Drug Delivery"})
        self.assertEqual(profile["config"]["profile"], "drug-delivery")

    def test_invalid_author_mode_is_rejected(self):
        with self.assertRaises(ValueError):
            build({"topic": "drug delivery", "author_mode": "bogus"})
        profile = build({"topic": "drug delivery", "author_mode": "TRACK"})
        self.assertEqual(profile["config"]["search"]["author_mode"], "track")

    def test_quote_escapes_boolean_and_special_terms(self):
        self.assertEqual(quote("drug delivery"), '"drug delivery"')
        self.assertEqual(quote("NOT"), '"NOT"')
        self.assertEqual(quote("PD-1/PD-L1"), "PD-1/PD-L1")
        self.assertEqual(quote("a=b"), '"a=b"')
        self.assertEqual(quote("#1"), '"#1"')
        self.assertEqual(quote("   "), "")

    def test_reserved_word_topic_builds_quoted_query(self):
        profile = build({"topic": "NOT"})
        self.assertEqual(profile["config"]["search"]["query"], '"NOT"')
        errors, _ = validate_document(profile)
        self.assertEqual(errors, [])

    def test_slug_normalizes(self):
        self.assertEqual(slug("CAR-T therapy"), "car-t-therapy")


if __name__ == "__main__":
    unittest.main()
