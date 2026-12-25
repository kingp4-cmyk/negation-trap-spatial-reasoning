"""Deterministic spatial answer oracle (no machine learning or model calls).

Coordinates use east = +x and north = +y. Every relation is a one-cell move
from the reference to the subject; each diagonal moves one cell on both axes.
"""

from collections import defaultdict, deque
from collections.abc import Mapping


DIRECTIONS = {
    "N": (0, 1),
    "NE": (1, 1),
    "E": (1, 0),
    "SE": (1, -1),
    "S": (0, -1),
    "SW": (-1, -1),
    "W": (-1, 0),
    "NW": (-1, 1),
}
OPPOSITE = {
    "N": "S", "NE": "SW", "E": "W", "SE": "NW",
    "S": "N", "SW": "NE", "W": "E", "NW": "SE",
}
LABELS = {
    "tr": {
        "N": "kuzey", "NE": "kuzeydoğu", "E": "doğu",
        "SE": "güneydoğu", "S": "güney", "SW": "güneybatı",
        "W": "batı", "NW": "kuzeybatı",
    },
    "en": {
        "N": "north", "NE": "northeast", "E": "east",
        "SE": "southeast", "S": "south", "SW": "southwest",
        "W": "west", "NW": "northwest",
    },
}


class SpatialCaseError(ValueError):
    """A malformed or geometrically invalid spatial case."""


def _entity_pair(value, context):
    if not isinstance(value, Mapping):
        raise SpatialCaseError(f"{context} must be a mapping.")
    subject = value.get("subject")
    reference = value.get("reference")
    if (
        not isinstance(subject, str) or not subject.strip()
        or not isinstance(reference, str) or not reference.strip()
    ):
        raise SpatialCaseError(f"{context} must contain non-empty subject and reference strings.")
    if subject == reference:
        raise SpatialCaseError(f"{context} must refer to two distinct entities.")
    return subject, reference


def reconstruct_coordinates(case):
    """Return a dictionary of object coordinates for a valid connected case.

    The origin is arbitrary; placing the alphabetically first entity at (0, 0)
    makes the result deterministic. Geometric contradictions, disconnected
    components and overlapping objects are rejected, not guessed.
    """
    if not isinstance(case, Mapping):
        raise SpatialCaseError("The case must be a mapping.")
    relations = case.get("relations")
    if not isinstance(relations, (list, tuple)) or not relations:
        raise SpatialCaseError("The case must contain at least one spatial relation.")

    adjacency = defaultdict(list)
    for index, relation in enumerate(relations, start=1):
        subject, reference = _entity_pair(relation, f"Relation {index}")
        direction = relation.get("direction")
        if not isinstance(direction, str) or direction not in DIRECTIONS:
            raise SpatialCaseError(f"Relation {index} has an unknown direction: {direction!r}.")
        dx, dy = DIRECTIONS[direction]
        adjacency[reference].append((subject, dx, dy))
        adjacency[subject].append((reference, -dx, -dy))

    origin = min(adjacency)
    coords = {origin: (0, 0)}
    queue = deque([origin])
    while queue:
        entity = queue.popleft()
        x, y = coords[entity]
        for neighbor, dx, dy in adjacency[entity]:
            candidate = (x + dx, y + dy)
            if neighbor in coords:
                if coords[neighbor] != candidate:
                    raise SpatialCaseError(f"Inconsistent relations for {neighbor!r}.")
                continue
            coords[neighbor] = candidate
            queue.append(neighbor)

    if len(coords) != len(adjacency):
        raise SpatialCaseError("Spatial relations form disconnected components.")

    occupied = {}
    for entity, position in coords.items():
        if position in occupied:
            raise SpatialCaseError(
                f"Entities {occupied[position]!r} and {entity!r} overlap at {position}."
            )
        occupied[position] = entity

    return coords


def direction_from_offset(dx, dy):
    """Classify a nonzero cardinal/45-degree diagonal displacement."""
    if dx == 0 and dy == 0:
        raise SpatialCaseError("A direction is undefined for overlapping positions.")
    if dx and dy and abs(dx) != abs(dy):
        raise SpatialCaseError("The displacement is not cardinal or an exact 45-degree diagonal.")
    unit_x = (dx > 0) - (dx < 0)
    unit_y = (dy > 0) - (dy < 0)
    return next(
        code for code, vector in DIRECTIONS.items() if vector == (unit_x, unit_y)
    )


def solve_case(case):
    """Return the canonical direction of query.subject relative to query.reference."""
    coords = reconstruct_coordinates(case)
    subject, reference = _entity_pair(case.get("query"), "Query")
    if subject not in coords or reference not in coords:
        raise SpatialCaseError("Both queried entities must occur in the spatial relations.")
    sx, sy = coords[subject]
    rx, ry = coords[reference]
    return direction_from_offset(sx - rx, sy - ry)


if __name__ == "__main__":
    # Small illustrative example with an independently known answer.
    example = {
        "case_id": "example",
        "relations": [
            {"subject": "A", "reference": "B", "direction": "N"},
            {"subject": "C", "reference": "A", "direction": "E"},
            {"subject": "D", "reference": "C", "direction": "S"},
        ],
        "query": {"subject": "D", "reference": "B"},
    }
    answer = solve_case(example)
    print(f"{answer}: {LABELS['tr'][answer]} / {LABELS['en'][answer]}")
