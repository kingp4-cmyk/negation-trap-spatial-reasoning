"""Tests for deterministic generation, geometry, language matching and output."""
from collections import Counter
import copy
import csv
import json
from pathlib import Path
import tempfile
import unittest

from answer_calculator import DIRECTIONS, LABELS, OPPOSITE, solve_case
from dataset_generator import (
    CONDITIONS, CSV_FIELDS, DIRECTION_ORDER, generate_cases, generate_splits,
    matched_rows, render_prompt, write_split,
)


def signature(case):
    return tuple(r["direction"] for r in case["relations"])


class DatasetTests(unittest.TestCase):
    def setUp(self):
        self.pilot, self.full = generate_splits()

    def test_balanced_disjoint_unique_cases(self):
        self.assertEqual(len(self.pilot), 8)
        self.assertEqual(len(self.full), 56)
        for cases, count in ((self.pilot, 1), (self.full, 7)):
            self.assertEqual(
                Counter(c["expected_direction"] for c in cases),
                Counter({d: count for d in DIRECTION_ORDER}),
            )
            self.assertEqual(len({signature(c) for c in cases}), len(cases))
        self.assertFalse({signature(c) for c in self.pilot} & {signature(c) for c in self.full})
        self.assertEqual(len({c["case_id"] for c in self.pilot + self.full}), 64)

    def test_geometry_and_diagnostic(self):
        for case in self.pilot + self.full:
            positions = {k: tuple(v) for k, v in case["coordinates"].items()}
            self.assertEqual(len(set(positions.values())), 4)
            for relation in case["relations"]:
                s, r = positions[relation["subject"]], positions[relation["reference"]]
                self.assertEqual((s[0]-r[0], s[1]-r[1]), DIRECTIONS[relation["direction"]])
            self.assertEqual(solve_case(case), case["expected_direction"])
            changed = copy.deepcopy(case)
            changed["relations"][1]["direction"] = OPPOSITE[changed["relations"][1]["direction"]]
            self.assertEqual(solve_case(changed), case["trap_direction"])
            self.assertNotEqual(case["expected_direction"], case["trap_direction"])

    def test_fixed_seed_and_variant_matching(self):
        self.assertEqual(generate_cases("pilot"), self.pilot)
        self.assertEqual(generate_cases("full"), self.full)
        self.assertNotEqual(generate_cases("full", 17), self.full)
        for case in self.pilot + self.full:
            for language in ("tr", "en"):
                original = render_prompt(case, language, "normal").splitlines()
                variant = render_prompt(case, language, "negation").splitlines()
                self.assertEqual(len(original), 5)
                self.assertEqual([i for i, (a,b) in enumerate(zip(original, variant)) if a != b], [1])
                self.assertIn("değil" if language == "tr" else "not", variant[1])

    def test_row_contract(self):
        for cases, row_count in ((self.pilot, 32), (self.full, 224)):
            rows = matched_rows(cases)
            self.assertEqual(len(rows), row_count)
            self.assertEqual(Counter(r["case_id"] for r in rows), Counter({c["case_id"]: 4 for c in cases}))
            self.assertEqual(set(r["condition"] for r in rows), set(c[0] for c in CONDITIONS))
            for row in rows:
                self.assertEqual(tuple(row), CSV_FIELDS)
                self.assertEqual(row["expected_answer"], LABELS[row["language"]][row["expected_direction"]])

    def test_export(self):
        with tempfile.TemporaryDirectory() as location:
            path1, path2 = write_split("pilot", Path(location))
            self.assertEqual(path1.name, "pilot_cases.json")
            self.assertEqual(path2.name, "pilot_dataset.csv")
            with path1.open(encoding="utf-8") as f:
                self.assertEqual(len(json.load(f)), 8)
            with path2.open(encoding="utf-8", newline="") as f:
                self.assertEqual(len(list(csv.DictReader(f))), 32)


if __name__ == "__main__":
    unittest.main()
