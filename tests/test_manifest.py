"""Catalog consistency and offline documentation checks."""
import json
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.build_manifest import build, unique
from engine.version import VERSION


class Inventory(unittest.TestCase):
    def test_catalog(self):
        actual = build()
        saved = json.loads((ROOT/'CONTENT_MANIFEST.json').read_text(encoding='utf-8'))
        self.assertEqual(actual, saved)
        self.assertEqual(actual['version'], VERSION)
        self.assertEqual(sum(c['lessons'] for c in actual['courses']), actual['revision_cards'])
        self.assertEqual(actual['output_exercises'], actual['coding_lab']['exercises'])
        self.assertEqual(actual['assessment_questions'], actual['revision_cards'])
        self.assertTrue(all(c['full_curriculum'] for c in actual['courses']))
        self.assertEqual(actual['learning_journeys'], 6)

    def test_duplicate_data(self):
        with self.assertRaises(ValueError):
            json.loads('{"duplicate":1,"duplicate":2}', object_pairs_hook=unique)

    def test_local_links(self):
        for name in ('README.md','KNOWN_LIMITATIONS.md','CHANGELOG.md','DEVELOPMENT_PROGRESS.md'):
            doc = (ROOT/name).read_text(encoding='utf-8')
            for link in re.findall(r'\]\(([^)]+)\)', doc):
                if not link.startswith(('https://','http://','#')):
                    self.assertTrue((ROOT/link.split('#')[0]).exists(), (name,link))
        self.assertFalse(list((ROOT/'docs').glob('PART*_TEST_REPORT.md')))
        self.assertTrue(list((ROOT/'docs/history').glob('PART*_TEST_REPORT.md')))
