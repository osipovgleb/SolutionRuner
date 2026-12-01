"""Keep labels clear of edges and other labels in a shared projection."""

from ..core.errors import ContentPlanError

OFFSETS = sorted(
    ((x, y) for x in range(-10, 11) for y in range(-10, 11)),
    key=lambda p: (p[0] ** 2 + p[1] ** 2, abs(p[1]), p),
)
EXTENDED_OFFSETS = sorted(
    ((x, y) for x in range(-20, 21) for y in range(-20, 21)),
    key=lambda p: (p[0] ** 2 + p[1] ** 2, abs(p[1]), p),
)


def label_box(text, position, em, *, vertex, ascent=0.84):
    x, y = position
    indexed = vertex and "_" in text
    width = (1.04 if indexed else 0.71) if vertex else 0.55 * len(text)
    half = (width / 2 + 0.12) * em
    return (
        x - half,
        y - ascent * em,
        x + half,
        y + (0.39 if indexed else 0.15) * em,
    )


def intersects_edge(box, a, b):
    start, end = 0.0, 1.0
    for axis in (0, 1):
        low, high = box[axis], box[axis + 2]
        delta = b[axis] - a[axis]
        if delta == 0:
            if not low <= a[axis] <= high:
                return False
            continue
        near, far = sorted(((low - a[axis]) / delta, (high - a[axis]) / delta))
        start, end = max(start, near), min(end, far)
        if start > end:
            return False
    return True


def overlap(a, b):
    return all(a[i] < b[i + 2] and b[i] < a[i + 2] for i in (0, 1))


def place(labels, edges, bounds, em, *, occupied=(), ascents=None):
    """Find the closest clear position for each label, starting with measurements."""
    used = list(occupied)
    result = []
    left, top, right, bottom = bounds
    extended_bounds = (left - em, top - em, right + em, bottom + em)
    candidates = [(offset, bounds) for offset in OFFSETS] + [
        (offset, extended_bounds) for offset in EXTENDED_OFFSETS
    ]
    ascents = ascents or {}
    for text, (x, y), vertex in labels:
        for (dx, dy), (left, top, right, bottom) in candidates:
            position = (x + dx * 0.22 * em, y + dy * 0.22 * em)
            box = label_box(
                text, position, em, vertex=vertex, ascent=ascents.get(text, 0.84)
            )
            if not (
                left <= box[0] < box[2] <= right and top <= box[1] < box[3] <= bottom
            ):
                continue
            if any(overlap(box, other) for other in used) or any(
                intersects_edge(box, a, b) for a, b in edges
            ):
                continue
            used.append(box)
            result.append(position)
            break
        else:
            raise ContentPlanError(f"no unobstructed position for solid label {text}")
    return result
