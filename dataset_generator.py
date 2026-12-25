"""Generate matched Turkish/English spatial reasoning cases and lexical traps."""
from __future__ import annotations

import argparse
import copy
import csv
import itertools
import json
import random
from pathlib import Path
from typing import Any

from answer_calculator import DIRECTIONS, LABELS, OPPOSITE, solve_case

DIRECTION_ORDER = ("N", "NE", "E", "SE", "S", "SW", "W", "NW")
DEFAULT_SEED = 42
CONDITIONS = (
    ("tr_normal", "tr", "normal"),
    ("tr_negation", "tr", "negation"),
    ("en_normal", "en", "normal"),
    ("en_negation", "en", "negation"),
)
CSV_FIELDS = (
    "case_id", "condition", "language", "variant", "prompt",
    "expected_direction", "expected_answer", "trap_direction",
)


def _coordinates(relations: list[dict[str, str]]) -> dict[str, tuple[int, int]]:
    """Build positions for the ordered A→B→C→D chain for validation."""
    positions = {"A": (0, 0)}
    for relation in relations:
        x, y = positions[relation["reference"]]
        dx, dy = DIRECTIONS[relation["direction"]]
        positions[relation["subject"]] = (x + dx, y + dy)
    return positions


def _is_valid_geometry(relations: list[dict[str, str]]) -> bool:
    positions = _coordinates(relations)
    if len(set(positions.values())) != 4:
        return False
    dx, dy = positions["D"]
    # Eight exact directions are supported: axis-aligned or diagonal.
    return (dx == 0 or dy == 0 or abs(dx) == abs(dy)) and (dx, dy) != (0, 0)


def _make_base(directions: tuple[str, ...]) -> dict[str, Any] | None:
    relations = [
        {"subject": subject, "reference": reference, "direction": direction}
        for subject, reference, direction in zip("BCD", "ABC", directions)
    ]
    if not _is_valid_geometry(relations):
        return None
    case: dict[str, Any] = {
        "case_id": "candidate",
        "relations": relations,
        "query": {"subject": "D", "reference": "A"},
    }
    answer = solve_case(case)
    # Counterfactual: read the one explicitly negated direction as true.
    # Keep only diagnostic cases with a valid, different counterfactual answer.
    hypothetical = copy.deepcopy(case)
    alternate_direction = OPPOSITE[relations[1]["direction"]]
    hypothetical["relations"][1]["direction"] = alternate_direction
    if not _is_valid_geometry(hypothetical["relations"]):
        return None
    trap_direction = solve_case(hypothetical)
    if answer == trap_direction:
        return None
    case.update(
        expected_direction=answer,
        trap_direction=trap_direction,
        negated_relation_index=1,
        negated_direction=alternate_direction,
        coordinates={entity: list(xy) for entity, xy in _coordinates(relations).items()},
    )
    return case


def generate_splits(seed: int = DEFAULT_SEED) -> tuple[list[dict], list[dict]]:
    """Create disjoint pilot (8) and full candidate (56) sets with a common seed."""
    buckets: dict[str, list[dict]] = {direction: [] for direction in DIRECTION_ORDER}
    for directions in itertools.product(DIRECTION_ORDER, repeat=3):
        case = _make_base(directions)
        if case is not None:
            buckets[case["expected_direction"]].append(case)

    rng = random.Random(seed)
    pilot: list[dict] = []
    full: list[dict] = []
    for direction in DIRECTION_ORDER:
        matches = buckets[direction]
        if len(matches) < 8:
            raise RuntimeError(f"Insufficient unique diagnostic cases for {direction}")
        rng.shuffle(matches)
        pilot.extend(matches[:1])
        full.extend(matches[1:8])

    rng.shuffle(pilot)
    rng.shuffle(full)
    for split_name, cases in (("pilot", pilot), ("full", full)):
        for index, case in enumerate(cases, 1):
            case["case_id"] = f"{split_name}_{index:03d}"
    return pilot, full


def generate_cases(split: str, seed: int = DEFAULT_SEED) -> list[dict]:
    """Generate either disjoint split. Use the same seed for both invocations."""
    if split not in {"pilot", "full"}:
        raise ValueError(f"Unknown split: {split}")
    pilot, full = generate_splits(seed)
    return pilot if split == "pilot" else full


# Explicit inflection tables avoid malformed forms of compound Turkish directions.
TR_LOCATIVE = {
    "N": "kuzeyinde", "NE": "kuzeydoğusunda", "E": "doğusunda",
    "SE": "güneydoğusunda", "S": "güneyinde", "SW": "güneybatısında",
    "W": "batısında", "NW": "kuzeybatısında",
}


TR_PREDICATE = {
    "N": "kuzeyindedir", "NE": "kuzeydoğusundadır", "E": "doğusundadır",
    "SE": "güneydoğusundadır", "S": "güneyindedir", "SW": "güneybatısındadır",
    "W": "batısındadır", "NW": "kuzeybatısındadır",
}


def _relation_text(relation: dict, language: str, negated: bool) -> str:
    subject, reference, direction = (
        relation["subject"], relation["reference"], relation["direction"]
    )
    opposite = OPPOSITE[direction]
    if language == "tr":
        prefix = f"{subject} noktası, {reference} noktasının bir kare "
        if negated:
            return (
                prefix + TR_LOCATIVE[opposite] + " değil, bir kare "
                + TR_PREDICATE[direction] + "."
            )
        return prefix + TR_PREDICATE[direction] + "."
    if language == "en":
        current = LABELS["en"][direction]
        if negated:
            return (
                f"Point {subject} is not one square {LABELS['en'][opposite]} "
                f"of point {reference}; it is one square {current} of point {reference}."
            )
        return f"Point {subject} is one square {current} of point {reference}."
    raise ValueError(f"Unsupported language: {language}")


def render_prompt(case: dict, language: str, variant: str) -> str:
    """Render identical facts/question, changing only the middle relation's wording."""
    if language not in LABELS:
        raise ValueError(f"Unsupported language: {language}")
    if variant not in {"normal", "negation"}:
        raise ValueError(f"Unsupported variant: {variant}")
    lines = [
        _relation_text(relation, language, variant == "negation" and i == 1)
        for i, relation in enumerate(case["relations"])
    ]
    query = case["query"]
    subject, reference = query["subject"], query["reference"]
    allowed = ", ".join(LABELS[language][direction] for direction in DIRECTION_ORDER)
    if language == "tr":
        lines.extend([
            f"{subject} noktası, {reference} noktasının hangi yönündedir?",
            f"Yalnızca şu yönlerden birini yaz: {allowed}.",
        ])
    elif language == "en":
        lines.extend([
            f"In which direction is point {subject} from point {reference}?",
            f"Respond with exactly one of these directions: {allowed}.",
        ])
    return "\n".join(lines)


def matched_rows(cases: list[dict]) -> list[dict[str, str]]:
    """Each case yields exactly four rows; canonical codes avoid language mismatch."""
    rows = []
    for case in cases:
        answer = case["expected_direction"]
        for condition, language, variant in CONDITIONS:
            rows.append({
                "case_id": case["case_id"],
                "condition": condition,
                "language": language,
                "variant": variant,
                "prompt": render_prompt(case, language, variant),
                "expected_direction": answer,
                "expected_answer": LABELS[language][answer],
                "trap_direction": case["trap_direction"],
            })
    return rows


def write_split(split: str, output_dir: Path, seed: int = DEFAULT_SEED) -> tuple[Path, Path]:
    cases = generate_cases(split, seed)
    output_dir.mkdir(parents=True, exist_ok=True)
    json_path = output_dir / ("pilot_cases.json" if split == "pilot" else "full_cases.json")
    csv_path = output_dir / ("pilot_dataset.csv" if split == "pilot" else "dataset.csv")
    with json_path.open("w", encoding="utf-8") as handle:
        json.dump(cases, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    with csv_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_FIELDS)
        writer.writeheader()
        writer.writerows(matched_rows(cases))
    return json_path, csv_path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", choices=("pilot", "full"), required=True)
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    parser.add_argument("--output-dir", type=Path, default=Path("data"))
    args = parser.parse_args()
    case_path, dataset_path = write_split(args.split, args.output_dir, args.seed)
    print(f"Written {case_path} and {dataset_path} using seed {args.seed}")


if __name__ == "__main__":
    main()
