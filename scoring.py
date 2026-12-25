"""Predefined exact-match scoring for the model responses.

Scoring accepts only the canonical direction label in the requested language,
after Unicode normalization, surrounding whitespace removal, language-aware
case normalization and removal of one optional final period. It does not
accept explanations, punctuation other than the optional period, code labels
(e.g. NE), hyphenated/spaced alternatives or ASCII substitutes for Turkish
diacritics. No substring matching or manual answer repair is performed.
"""

import unicodedata

from answer_calculator import LABELS, DIRECTIONS


def normalize_answer(raw_response, language):
    """Return the direction code for a valid answer or None otherwise."""
    if language not in LABELS:
        raise ValueError(f"Unsupported language: {language!r}")
    if not isinstance(raw_response, str):
        return None
    answer = unicodedata.normalize("NFC", raw_response).strip()
    if answer.endswith("."):
        answer = answer[:-1].strip()
    if language == "tr":
        # Turkish has two distinct letters I/ı and İ/i.
        answer = answer.translate(str.maketrans({"I": "ı", "İ": "i"})).lower()
    else:
        answer = answer.casefold()
    return next((code for code, label in LABELS[language].items() if answer == label), None)


def score_answer(raw_response, expected_direction, language):
    """Return normalized direction, status and binary score.

    The missing and invalid categories both score zero; they remain in the
    denominator when calculating accuracy. A valid but different direction is
    incorrect, rather than invalid.
    """
    if language not in LABELS:
        raise ValueError(f"Unsupported language: {language!r}")
    if expected_direction not in DIRECTIONS:
        raise ValueError(f"Unsupported expected direction: {expected_direction!r}")

    if raw_response is None or (
        isinstance(raw_response, str) and not raw_response.strip()
    ):
        return {"normalized_direction": None, "status": "missing", "correct": 0}

    normalized_direction = normalize_answer(raw_response, language)
    if normalized_direction is None:
        return {"normalized_direction": None, "status": "invalid", "correct": 0}
    correct = int(normalized_direction == expected_direction)
    return {
        "normalized_direction": normalized_direction,
        "status": "correct" if correct else "incorrect",
        "correct": correct,
    }
