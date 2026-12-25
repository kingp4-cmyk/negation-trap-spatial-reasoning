import unittest

from answer_calculator import LABELS
from scoring import normalize_answer, score_answer


class ScoringTests(unittest.TestCase):
    def test_all_canonical_labels(self):
        for language, labels in LABELS.items():
            for direction, label in labels.items():
                with self.subTest(language=language, direction=direction):
                    self.assertEqual(
                        score_answer(label, direction, language),
                        {"normalized_direction": direction, "status": "correct", "correct": 1},
                    )

    def test_turkish_case_normalization(self):
        cases = (
            ("BATI", "W"), ("KuzeyDoğu", "NE"), ("GÜNEYBATI", "SW"),
            ("  GÜNEYDOĞU.\n", "SE"), ("KUZEYBATI", "NW"),
            ("DoG\u0306u", "E"),
        )
        for raw, direction in cases:
            with self.subTest(raw=raw):
                self.assertEqual(normalize_answer(raw, "tr"), direction)

    def test_english_mixed_case_and_whitespace(self):
        self.assertEqual(normalize_answer("\nNorthEAST.  ", "en"), "NE")

    def test_wrong_valid_direction(self):
        self.assertEqual(
            score_answer("batı", "E", "tr"),
            {"normalized_direction": "W", "status": "incorrect", "correct": 0},
        )

    def test_no_substring_matching(self):
        self.assertEqual(score_answer("kuzeybatı", "N", "tr")["status"], "incorrect")
        self.assertEqual(score_answer("northwest", "N", "en")["status"], "incorrect")

    def test_invalid_answer_forms(self):
        for raw in ("Cevap: doğu", "doğu veya batı", "doğu..", "dogu", "E", "doğu!", "doğu çünkü...", "kuzey doğu", "kuzey-doğu", 45):
            with self.subTest(raw=raw):
                self.assertEqual(
                    score_answer(raw, "E", "tr"),
                    {"normalized_direction": None, "status": "invalid", "correct": 0},
                )
        self.assertEqual(score_answer("north-east", "NE", "en")["status"], "invalid")
        self.assertEqual(score_answer("east", "E", "tr")["status"], "invalid")

    def test_missing(self):
        for raw in (None, "", "\n \t"):
            with self.subTest(raw=raw):
                self.assertEqual(
                    score_answer(raw, "S", "en"),
                    {"normalized_direction": None, "status": "missing", "correct": 0},
                )

    def test_invalid_expected_or_language_is_configuration_error(self):
        with self.assertRaises(ValueError):
            score_answer("north", "unknown", "en")
        with self.assertRaises(ValueError):
            score_answer("north", "N", "de")


if __name__ == "__main__":
    unittest.main()
