import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import conformance  # noqa: E402
from build_topic_profile import build  # noqa: E402


@unittest.skipUnless(conformance.app_available(), "NeuroDaily app not importable")
class ConformanceTests(unittest.TestCase):
    def test_committed_example_matches_app(self):
        self.assertEqual(
            conformance.check(str(ROOT / "examples" / "drug-delivery" / "profile.json")), [])

    def test_fresh_topic_build_matches_app(self):
        topic = json.loads((ROOT / "examples" / "drug-delivery" / "topic.json").read_text())
        self.assertEqual(conformance.check_document(build(topic)), [])


if __name__ == "__main__":
    unittest.main()
