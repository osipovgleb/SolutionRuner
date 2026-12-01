"""Draw the exact convex hull of a selected regular-prism vertex set."""

from functools import lru_cache
from itertools import combinations
from math import atan2

import sympy as sp

from .regular_prism_geometry import frame

SCREEN_X = sp.Matrix((92, 33, 0))
SCREEN_Y = sp.Matrix((-19, 28, -143))
VIEW = SCREEN_X.cross(SCREEN_Y)


def _faces(points, names):
    faces = {}
    for a, b, c in combinations(names, 3):
        origin = points[a]
        normal = (points[b] - origin).cross(points[c] - origin)
        if normal.is_zero_matrix:
            continue
        offsets = {n: normal.dot(points[n] - origin) for n in names}
        if min(offsets.values()) < 0 < max(offsets.values()):
            continue
        face = tuple(n for n in names if offsets[n] == 0)
        if max(offsets.values()) > 0:
            normal = -normal
        faces[face] = bool(normal.dot(VIEW) > 0)
    return faces


def _edges(faces):
    edges = {}
    for first, second in combinations(faces, 2):
        common = tuple(sorted(set(first) & set(second)))
        if len(common) == 2:
            edges[common] = faces[first] or faces[second]
    return edges


def _polygon(face, points):
    cx = sum(points[n][0] for n in face) / len(face)
    cy = sum(points[n][1] for n in face) / len(face)
    ordered = sorted(face, key=lambda n: atan2(points[n][1] - cy, points[n][0] - cx))
    coordinates = " ".join(f"{points[n][0]},{points[n][1]}" for n in ordered)
    return f'<polygon points="{coordinates}" fill="#e5eefb" fill-opacity=".82"/>'


@lru_cache(maxsize=64)
def render(body, names):
    points = {
        n: sp.Matrix((2 * x, 2 * y / sp.sqrt(3), z))
        for n, (x, y, z) in frame(body).items()
    }
    x = {n: int(SCREEN_X.dot(p)) for n, p in points.items()}
    y = {n: int(SCREEN_Y.dot(p)) for n, p in points.items()}
    left, right, top, bottom = (
        min(x.values()),
        max(x.values()),
        min(y.values()),
        max(y.values()),
    )
    width, height = right - left + 64, bottom - top + 64
    projected = {n: (x[n] - left + 32, y[n] - top + 32) for n in points}
    solid = _faces(points, names)
    display_width = min(width, 380)
    display_height = round(height * display_width / width)
    opening = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{display_width}" height="{display_height}" '
        'role="img" aria-label="Выделенный многогранник">'
    )
    drawing = [opening]
    for face, visible in solid.items():
        if visible:
            drawing.append(_polygon(face, projected))
    for edges, color, thickness in (
        (_edges(_faces(points, tuple(points))), "#818996", 1.4),
        (_edges(solid), "#24529b", 2.8),
    ):
        for (a, b), visible in sorted(edges.items(), key=lambda edge: edge[1]):
            x1, y1 = projected[a]
            x2, y2 = projected[b]
            dash = "" if visible else ' stroke-dasharray="6 4"'
            drawing.append(
                f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
                f'stroke="{color}" stroke-width="{thickness}"{dash}/>'
            )
    for n, (px, py) in projected.items():
        selected = n in names
        color = "#24529b" if selected else "#59616e"
        if selected:
            drawing.append(
                f'<circle data-vertex="{n}" cx="{px}" cy="{py}" r="3" fill="{color}"/>'
            )
        dx = -11 if px < width / 2 else 11
        if body == "triangle" and n[0] == "C":
            dx = 0
        dy = -12 if n.endswith("_1") else 18
        drawing.append(
            f'<text x="{px + dx}" y="{py + dy}" text-anchor="middle" fill="{color}" '
            f'font-family="Georgia, serif" font-size="17">{n.replace("_1", "₁")}</text>'
        )
    drawing.append("</svg>")
    return "".join(drawing)
