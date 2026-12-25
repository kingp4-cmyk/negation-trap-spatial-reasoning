import unittest

from answer_calculator import (
    DIRECTIONS, OPPOSITE, LABELS, SpatialCaseError, reconstruct_coordinates,
    direction_from_offset, solve_case,
)


def case(relations, subject="C", reference="A"):
    return {
        "relations": [
            {"subject": s, "reference": r, "direction": d} for s, r, d in relations
        ],
        "query": {"subject": subject, "reference": reference},
    }


class AnswerCalculatorTests(unittest.TestCase):
    def test_all_directions_and_inverse(self):
        expected_vectors = {
            "N": (0, 1), "NE": (1, 1), "E": (1, 0), "SE": (1, -1),
            "S": (0, -1), "SW": (-1, -1), "W": (-1, 0), "NW": (-1, 1),
        }
        self.assertEqual(DIRECTIONS, expected_vectors)
        for direction, vector in expected_vectors.items():
            with self.subTest(direction=direction):
                self.assertEqual(direction_from_offset(*vector), direction)
                self.assertEqual(direction_from_offset(vector[0]*3, vector[1]*3), direction)
                self.assertEqual(solve_case(case([("B", "A", direction)], "B", "A")), direction)
                self.assertEqual(
                    solve_case(case([("B", "A", direction)], "A", "B")),
                    OPPOSITE[direction],
                )
                self.assertEqual(DIRECTIONS[OPPOSITE[direction]], (-vector[0], -vector[1]))
                self.assertEqual(OPPOSITE[OPPOSITE[direction]], direction)

    def test_three_step_path(self):
        puzzle = case([("B", "A", "N"), ("C", "B", "E"), ("D", "C", "S")], "D")
        self.assertEqual(solve_case(puzzle), "E")
        self.assertEqual(
            reconstruct_coordinates(puzzle),
            {"A": (0, 0), "B": (0, 1), "C": (1, 1), "D": (1, 0)},
        )

    def test_reverse_and_shuffled_relation_order(self):
        puzzle = case([("B", "C", "W"), ("A", "B", "S"), ("D", "C", "S")], "D")
        self.assertEqual(solve_case(puzzle), "E")

    def test_consistent_triangle(self):
        puzzle = case([("B", "A", "N"), ("C", "B", "E"), ("C", "A", "NE")])
        self.assertEqual(solve_case(puzzle), "NE")

    def test_contradiction_rejected(self):
        puzzle = case([("B", "A", "N"), ("C", "B", "E"), ("C", "A", "S")])
        with self.assertRaisesRegex(SpatialCaseError, "Inconsistent"):
            solve_case(puzzle)

    def test_nonqueried_overlap_rejected(self):
        puzzle = case([("B", "A", "N"), ("C", "A", "N")], "B")
        with self.assertRaisesRegex(SpatialCaseError, "overlap"):
            solve_case(puzzle)

    def test_invalid_slope_rejected(self):
        puzzle = case([("B", "A", "N"), ("C", "B", "NE")])
        with self.assertRaisesRegex(SpatialCaseError, "exact 45-degree"):
            solve_case(puzzle)

    def test_disconnected_rejected(self):
        puzzle = case([("B", "A", "N"), ("D", "C", "N")], "B")
        with self.assertRaisesRegex(SpatialCaseError, "disconnected"):
            solve_case(puzzle)

    def test_invalid_direction_rejected(self):
        with self.assertRaisesRegex(SpatialCaseError, "unknown direction"):
            solve_case(case([("B", "A", "foo")], "B"))

    def test_query_unknown_entity_rejected(self):
        with self.assertRaisesRegex(SpatialCaseError, "queried entities"):
            solve_case(case([("B", "A", "N")]))

    def test_same_entity_invalid(self):
        with self.assertRaises(SpatialCaseError):
            solve_case(case([("A", "A", "N")], "A", "B"))

    def test_zero_displacement_invalid(self):
        with self.assertRaises(SpatialCaseError):
            direction_from_offset(0, 0)

    def test_all_labels_are_unique_and_cover_directions(self):
        for lang in ("tr", "en"):
            with self.subTest(language=lang):
                self.assertEqual(set(LABELS[lang]), set(DIRECTIONS))
                self.assertEqual(len(set(LABELS[lang].values())), 8)


if __name__ == "__main__":
    unittest.main()
