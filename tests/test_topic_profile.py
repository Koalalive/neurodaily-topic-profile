import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from build_topic_profile import build, quote, slug  # noqa: E402
from profile_draft import BUILTIN  # noqa: E402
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

    def test_any_field_can_review_all_sources_without_losing_aliases(self):
        aliases = [f"planning synonym {i}" for i in range(10)]
        profile = build({
            "topic": "urban planning", "aliases": aliases,
            "sources": {
                "openalex": {"enabled": True, "max_results": 0},
                "pubmed": {"enabled": False},
                "google_news_zh": {"enabled": True, "query": "城市规划 OR 城市更新"},
                "municipal_news": {"type": "rss", "url": "https://example.org/feed",
                                   "kind": "policy"},
            },
            "rules": {"policy": "housing"},
        })
        cfg = profile["config"]
        self.assertTrue(set(BUILTIN).issubset(cfg["sources"]))
        self.assertEqual(cfg["sources"]["openalex"]["max_results"], 0)
        self.assertFalse(cfg["sources"]["pubmed"]["enabled"])
        self.assertEqual(cfg["sources"]["google_news_zh"]["query"], "城市规划 OR 城市更新")
        self.assertEqual(cfg["sources"]["municipal_news"]["type"], "rss")
        self.assertEqual(cfg["search"]["rules"]["policy"], "housing")
        self.assertEqual(cfg["search"]["journal_mode"], "any")
        self.assertIn(aliases[-1], cfg["search"]["query"])

    def test_draft_rejects_invalid_source_before_export(self):
        with self.assertRaisesRegex(ValueError, "sources.pubmed.enabled"):
            build({"topic": "urban planning", "sources": {"pubmed": {"enabled": "no"}}})
        with self.assertRaisesRegex(ValueError, "sources.unknown_feed.type"):
            build({"topic": "urban planning", "sources": {"unknown_feed": {"enabled": True}}})

    def test_slug_normalizes(self):
        self.assertEqual(slug("CAR-T therapy"), "car-t-therapy")


if __name__ == "__main__":
    unittest.main()
