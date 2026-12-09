#!/usr/bin/env python3
"""公共层回归测试：数据规模、schema、play/drill 约束与全站领域顺序一致性。"""
import copy
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import layout
from core import DOMAIN_ORDER, DOMAINS, ROOT, load_all, load_links, load_people, load_roster, validate, validate_person


class CoreTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.models = load_all()
        cls.people, cls.by_name, cls.duplicates = load_people()
        cls.links = load_links()
        cls.roster = load_roster()

    def test_data_counts(self):
        self.assertEqual(len(self.models), 114)
        self.assertEqual(len(self.people), 232)
        self.assertEqual(len(self.links), 84)
        self.assertEqual(len(self.roster), 100)
        self.assertEqual(self.duplicates, [])

    def test_all_models_valid(self):
        for slug, model in self.models.items():
            with self.subTest(slug=slug):
                self.assertEqual(validate(model, self.models), [])

    def test_all_people_valid(self):
        for slug, person in self.people.items():
            with self.subTest(slug=slug):
                self.assertEqual(validate_person(person), [])

    def test_play_and_drill_are_exclusive(self):
        base = copy.deepcopy(next(iter(self.models.values())))
        base.pop('play', None)
        base.pop('drill', None)
        self.assertTrue(any('二选一' in p for p in validate(base, self.models)))

        both = copy.deepcopy(next(iter(self.models.values())))
        both['play'] = {'kind': 'gamble', 'title': '测试', 'takeaway': '测试'}
        both['drill'] = []
        self.assertTrue(any('二选一' in p for p in validate(both, self.models)))

    def test_person_required_name(self):
        person = copy.deepcopy(next(iter(self.people.values())))
        person.pop('name', None)
        self.assertTrue(any('name' in p for p in validate_person(person)))

    def test_domain_order_is_consistent(self):
        expected = list(DOMAIN_ORDER)
        self.assertEqual(list(DOMAINS), expected)
        self.assertEqual(list(layout.GLYPHS), expected)
        self.assertEqual(list(layout.DOMAIN_INTRO), expected)
        self.assertEqual(list(layout.ORDERS), expected)

        js = (ROOT / 'static' / 'site.js').read_text('utf-8')
        match = re.search(r'var DOMS = \[(.*?)\];', js)
        self.assertIsNotNone(match)
        self.assertEqual(re.findall(r"'([^']+)'", match.group(1)), expected)

        css = (ROOT / 'static' / 'style.css').read_text('utf-8')
        for i, name in enumerate(expected, 1):
            self.assertRegex(css, rf'--pele-series-{i}:\s*var\(--d-{name}\)')
        self.assertEqual(re.findall(r'\.dom-([a-z]+) \{ --dc:', css), expected)


if __name__ == '__main__':
    unittest.main()
