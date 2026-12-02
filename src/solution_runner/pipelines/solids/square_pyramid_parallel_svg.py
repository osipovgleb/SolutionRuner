"""Draw the parallel section and the perpendicular in the source projection."""

import itertools
import xml.etree.ElementTree as ET

import sympy as sp

from ..triangles.general.angle_label_positions import _position
from ..triangles.isosceles.basic_figures import canvas_svg
from ..triangles.right.construction_svg import _line, _tag
from .spatial_plane_svg import marker

LABEL_POSITIONS = {
    "S": (-3, -11),
    "A": (2, 4),
    "B": (4, -4),
    "C": (-2, 5),
    "D": (-12, 4),
    "K": (-13, -4),
    "L": (4, -6),
    "M": (4, 3),
    "N": (-13, 3),
    "P": (-9, 4),
    "H": (-3, 5),
    "Q": (0, 3),
    "R": (0, 5),
    "T": (-13, -1),
}
BLACK = {
    "fill": "none",
    "stroke": "#0D0F0F",
    "stroke-width": "0.75",
    "stroke-linecap": "round",
    "stroke-linejoin": "round",
}


def geometry(model):
    a, height, f = (model.q[k] for k in ("a", "H", "fraction"))
    d, a_vertex = sp.zeros(3, 1), sp.Matrix([0, a, 0])
    c, b = sp.Matrix([a, 0, 0]), sp.Matrix([a, a, 0])
    s = sp.Matrix([a / 2, a / 2, height])
    p, h = (d + a_vertex) / 2, (b + c) / 2
    n, m = d + f * (c - d), a_vertex + f * (b - a_vertex)
    k, l = s + f * (c - s), s + f * (b - s)
    axis = s - p
    t = p + (h - p).dot(axis) / axis.dot(axis) * axis
    return {
        "S": s,
        "A": a_vertex,
        "B": b,
        "C": c,
        "D": d,
        "K": k,
        "L": l,
        "M": m,
        "N": n,
        "P": p,
        "H": h,
        "Q": (m + n) / 2,
        "R": (k + l) / 2,
        "T": t,
    }


def render(model):
    points = geometry(model)
    a, height = (model.q[k] for k in ("a", "H"))

    def project(p):
        x, y, z = (float(p[0] / a), float(p[1] / a), float(p[2] / height))
        return 12.1 + 48.8 * x + 129.0 * y, 224.8 - 39.8 * x - 191.7 * z

    screen = {name: project(p) for name, p in points.items()}
    root = ET.Element(_tag("svg"), {"viewBox": "0 0 200 242"})
    ET.SubElement(
        root,
        _tag("polygon"),
        {
            "id": "section-NKLM",
            "fill": "#143B8F",
            "opacity": "0.5",
            "points": " ".join(
                f"{screen[n][0]:.6f},{screen[n][1]:.6f}" for n in "NKLM"
            ),
        },
    )
    for edges, color, dashed in (
        (("SA", "SB", "SD", "DA", "AB"), "#0D0F0F", False),
        (("SC", "DC", "CB", "TH", "QR"), "#0D0F0F", True),
        (("SP",), "#007EA5", False),
        (("SH", "PH"), "#007EA5", True),
        (("LM",), "#143B8F", False),
        (("NK", "KL", "NM"), "#143B8F", True),
    ):
        style = BLACK | {"stroke": color}
        if dashed:
            style["stroke-dasharray"] = "7.5,3"
        for first, last in edges:
            _line(root, screen[first], screen[last], style, f"edge-{first}{last}")
    if model.q["PT"] > model.q["l"]:
        _line(
            root,
            screen["S"],
            screen["T"],
            BLACK | {"stroke-dasharray": "7.5,3"},
            "edge-ST",
        )
    corners = marker(points, project, "T", "H", "P", a / 35)
    for i, (start, end) in enumerate(itertools.pairwise(corners)):
        _line(root, start, end, BLACK, f"right-T-{i}")
    boxes = []
    for name, (dx, dy) in LABEL_POSITIONS.items():
        x, y = screen[name]
        width, height_label = 9, 10
        tx, ty = _position(root, (x, y), width, height_label, boxes, (x + dx, y + dy))
        ET.SubElement(
            root,
            _tag("text"),
            {
                "id": f"vertex-{name}",
                "x": f"{tx:.6f}",
                "y": f"{ty + height_label:.6f}",
                "font-family": "Times New Roman, serif",
                "font-size": "13",
                "font-style": "italic",
                "fill": "#0D0F0F",
            },
        ).text = name
        boxes.append((tx, ty, width, height_label))
    return canvas_svg(root, boxes + [(x, y, 0, 0) for x, y in screen.values()])
