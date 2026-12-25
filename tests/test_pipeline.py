"""Integration tests for Pelin's data-generation and scoring contract."""
import csv
import json
import subprocess
import sys
import tempfile
import unittest
from collections import Counter, defaultdict
from pathlib import Path

from answer_calculator import LABELS, OPPOSITE, solve_case
from scoring import score_answer

ROOT = Path(__file__).resolve().parents[1]
CONDITIONS = {"tr_normal", "tr_negation", "en_normal", "en_negation"}
COLUMNS = {"case_id", "condition", "language", "variant", "prompt",
           "expected_direction", "expected_answer", "trap_direction"}


class PipelineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.out = Path(cls.tmp.name)
        for split in ("pilot", "full"):
            subprocess.run([sys.executable, str(ROOT / "dataset_generator.py"),
                            "--split", split, "--output-dir", str(cls.out)],
                           check=True, capture_output=True, text=True)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def read_cases(self, split):
        data = json.loads((self.out / f"{split}_cases.json").read_text(encoding="utf-8"))
        return data if isinstance(data, list) else data["cases"]

    def read_rows(self, split):
        path = self.out / ("pilot_dataset.csv" if split == "pilot" else "dataset.csv")
        with path.open(encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            self.assertTrue(COLUMNS.issubset(reader.fieldnames))
            return list(reader)

    def test_dataset_contract(self):
        for split, n, per_label in (("pilot", 8, 1), ("full", 56, 7)):
            with self.subTest(split=split):
                cases, rows = self.read_cases(split), self.read_rows(split)
                self.assertEqual(len(cases), n)
                self.assertEqual(len(rows), n * 4)
                answers = {c["case_id"]: solve_case(c) for c in cases}
                self.assertEqual(len(answers), n)
                self.assertEqual(Counter(answers.values()),
                                 Counter({d: per_label for d in OPPOSITE}))
                groups = defaultdict(list)
                for row in rows:
                    groups[row["case_id"]].append(row)
                    self.assertEqual(row["expected_direction"], answers[row["case_id"]])
                    self.assertEqual(row["expected_answer"],
                                     LABELS[row["language"]][row["expected_direction"]])
                    self.assertEqual(score_answer(row["expected_answer"],
                                                  row["expected_direction"],
                                                  row["language"])["correct"], 1)
                    self.assertTrue(row["prompt"].strip())
                self.assertEqual(set(groups), set(answers))
                for group in groups.values():
                    self.assertEqual(len(group), 4)
                    self.assertEqual({r["condition"] for r in group}, CONDITIONS)
                    self.assertEqual(len({r["expected_direction"] for r in group}), 1)
                    self.assertEqual(len({r["trap_direction"] for r in group}), 1)
                    for language in ("tr", "en"):
                        self.assertEqual(len({r["prompt"] for r in group
                                              if r["language"] == language}), 2)

    def test_pilot_is_disjoint_from_full(self):
        def signatures(cases):
            return {json.dumps({"relations": c["relations"], "query": c["query"]},
                               sort_keys=True) for c in cases}
        pilot, full = self.read_cases("pilot"), self.read_cases("full")
        self.assertTrue(signatures(pilot).isdisjoint(signatures(full)))
        self.assertTrue({c["case_id"] for c in pilot}.isdisjoint(
                        {c["case_id"] for c in full}))

    def test_determinism(self):
        with tempfile.TemporaryDirectory() as other:
            subprocess.run([sys.executable, str(ROOT / "dataset_generator.py"),
                            "--split", "full", "--output-dir", other],
                           check=True, capture_output=True, text=True)
            for name in ("full_cases.json", "dataset.csv"):
                self.assertEqual((self.out / name).read_bytes(),
                                 (Path(other) / name).read_bytes())


if __name__ == "__main__":
    unittest.main()
