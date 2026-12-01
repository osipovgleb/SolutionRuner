"""Place marked lengths beside the corresponding projected edges."""

from math import dist, hypot

from ..core.errors import ContentPlanError
from .orthogonal_element_label_layout import intersects_edge, label_box, overlap

STEP = {
    "width": (("A", "B"), ("D", "C")),
    "depth": (
        ("A", "D"),
        ("B", "C"),
        ("A_2", "D_2"),
        ("B_2", "C_2"),
        ("A_1", "D_1"),
        ("B_1", "C_1"),
    ),
    "height": (("A", "A_2"), ("D", "D_2")),
    "upper_width": (("A_2", "B_2"), ("D_2", "C_2")),
    "rise": (("A_1", "B_2"), ("D_1", "C_2")),
}
RIDGE = {
    "width": (("A", "B"), ("D", "C")),
    "depth": (
        ("A", "D"),
        ("B", "C"),
        ("B_1", "C_1"),
        ("B_2", "C_2"),
        ("A_2", "D_2"),
        ("A_3", "D_3"),
        ("B_3", "C_3"),
    ),
    "base_height": (("A", "A_1"), ("B", "B_1"), ("C", "C_1"), ("D", "D_1")),
    "rise": (("A_2", "A_3"), ("B_2", "B_3"), ("C_2", "C_3"), ("D_2", "D_3")),
    "upper_width": (("D_3", "C_3"), ("A_3", "B_3")),
    "right_ledge": (("C_2", "C_1"), ("B_2", "B_1")),
}
ELBOW = {
    "width": (("F", "E"),),
    "depth": (("A", "F"),),
    "front_extension": (("A_1", "G_1"), ("B", "C"), ("B_1", "C_1")),
    "height": (("F", "D_2"),),
    "upper_width": (("D_2", "C_2"), ("A_2", "B_2")),
    "upper_depth": (("D_2", "A_2"), ("C_2", "B_2")),
    "rise": (("A_2", "G_1"), ("B_2", "C_1"), ("C_2", "F_1")),
}
FRAMES = {
    "step": STEP,
    "ridge": RIDGE,
    "ridge_visible_left_edge": RIDGE,
    "elbow": ELBOW,
    "elbow_visible_inner_edge": ELBOW,
}
# Distances are measured from the text box, in units of the displayed font size.
GAPS = (0.10, 0.20, 0.35, 0.50, 0.70, 0.90)
BASELINE = 0.345


def _candidates(text, original, segments, em):
    old_center = (original[0], original[1] - BASELINE * em)
    for start, end in segments:
        dx, dy = (b - a for a, b in zip(start, end, strict=True))
        length = hypot(dx, dy)
        if length == 0:
            continue
        tx, ty = dx / length, dy / length
        normal = (-ty, tx)
        delta = (old_center[0] - start[0], old_center[1] - start[1])
        along = (delta[0] * tx + delta[1] * ty) / length
        along = min(0.86, max(0.14, along))
        side = 1 if delta[0] * normal[0] + delta[1] * normal[1] >= 0 else -1
        half_width = (0.275 * len(text) + 0.12) * em
        support = abs(normal[0]) * half_width + abs(normal[1]) * 0.495 * em
        for fraction in (along, *(i / 16 for i in range(2, 15))):
            anchor = (start[0] + fraction * dx, start[1] + fraction * dy)
            for sign in (side, -side):
                for gap in GAPS:
                    offset = sign * (support + gap * em)
                    center = (
                        anchor[0] + offset * normal[0],
                        anchor[1] + offset * normal[1],
                    )
                    cost = (
                        dist(center, old_center)
                        + gap * em * 2
                        + (sign != side) * 0.35 * em
                    )
                    yield gap > 0.70, cost, (center[0], center[1] + BASELINE * em)


def place_dimensions(layout, given, points, edges, em):
    """Anchor every dimension to a reviewed side and reserve its space."""
    roles = FRAMES[layout["frame"]]
    labels = [
        (role, given[role], position)
        for role, position in layout["dimension_labels"].items()
    ]
    for text, position, *edge_role in layout.get("additional_labels", ()):
        labels.append((edge_role[0] if edge_role else "rise", text, position))
    numbers = []
    boxes = []
    for role, text, original in labels:
        segments = [
            (points[a], points[b])
            for a, b in roles[role]
            if a in points and b in points
        ]
        for _, _, position in sorted(_candidates(text, original, segments, em)):
            box = label_box(text, position, em, vertex=False)
            if any(overlap(box, used) for used in boxes) or any(
                intersects_edge(box, a, b) for a, b in edges
            ):
                continue
            numbers.append((text, position))
            boxes.append(box)
            break
        else:
            raise ContentPlanError(f"no clear position beside the {role} edge")
    return numbers, boxes
