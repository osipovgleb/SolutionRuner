"""Assemble condition and proof drawings from one spatial grid and projection."""

from itertools import combinations
from math import ceil, dist, floor, sqrt

from lxml import etree

from ..core.errors import ContentPlanError
from .orthogonal_element_dimensions import place_dimensions
from .orthogonal_element_label_layout import label_box, place
from .orthogonal_element_model import read
from .orthogonal_element_sources import DATA
from .orthogonal_element_svg import intersection

SVG = "http://www.w3.org/2000/svg"
INK = "#0d0f0f"
HELPER = "#143b8f"
FONT_SIZE = 13


def display_scale(canvas):
    width, height = canvas
    # The median SVG area and maximum sides of the reviewed 245371 fixtures.
    return max(sqrt(width * height / 29215), width / 254, height / 222)


def project(points, origin, axes):
    """Project named grid vertices onto the plane with the source's axis directions."""
    return {
        name: tuple(
            origin[i]
            + sum(
                float(value) * axis[i] for value, axis in zip(point, axes, strict=True)
            )
            for i in (0, 1)
        )
        for name, point in points.items()
    }


def _line(root, points, edge, scale, color):
    a, b, dashed = edge
    x1, y1 = points[a]
    x2, y2 = points[b]
    attributes = {
        "x1": f"{x1:.3f}",
        "y1": f"{y1:.3f}",
        "x2": f"{x2:.3f}",
        "y2": f"{y2:.3f}",
        "stroke": color,
        "stroke-width": f"{0.75 * scale:.3f}",
        "stroke-linecap": "round",
    }
    if dashed:
        attributes["stroke-dasharray"] = f"{7.5 * scale:.3f} {3 * scale:.3f}"
    etree.SubElement(root, f"{{{SVG}}}line", attributes)


def _label(root, text, position, scale, *, vertex):
    x, y = position
    attributes = {
        "x": f"{x:.3f}",
        "y": f"{y:.3f}",
        "text-anchor": "middle",
        "font-family": "Times New Roman, Times, serif",
        "font-size": f"{FONT_SIZE * scale:.3f}",
        "fill": INK,
    }
    if vertex:
        attributes["font-style"] = "italic"
    node = etree.SubElement(root, f"{{{SVG}}}text", attributes)
    letter, separator, index = text.partition("_") if vertex else (text, "", "")
    node.text = letter
    if separator:
        etree.SubElement(
            node,
            f"{{{SVG}}}tspan",
            {"font-size": f"{8.5 * scale:.3f}", "dy": f"{2.6 * scale:.3f}"},
        ).text = index


def render(
    points,
    edges,
    vertices,
    dimensions,
    viewport,
    scale,
    *,
    helpers=(),
    helper_vertices=None,
):
    """Draw the same spatial frame in both roles and add only the proof construction."""
    left, top, right, bottom = viewport
    width, height = right - left, bottom - top
    root = etree.Element(
        f"{{{SVG}}}svg",
        nsmap={None: SVG},
        width=f"{width / scale:.3f}",
        height=f"{height / scale:.3f}",
        viewBox=f"{left} {top} {width} {height}",
        role="img",
        attrib={
            "aria-label": "Многогранник с построением" if helpers else "Многогранник"
        },
    )
    highlighted = {frozenset(edge[:2]): edge for edge in helpers}
    for a, b, dashed in edges:
        helper = highlighted.pop(frozenset((a, b)), None)
        _line(
            root,
            points,
            (a, b, helper[2] if helper else dashed),
            scale,
            HELPER if helper else INK,
        )
    for edge in highlighted.values():
        _line(root, points, edge, scale, HELPER)
    for name, position in {**vertices, **(helper_vertices or {})}.items():
        _label(root, name, position, scale, vertex=True)
    for text, position in dimensions:
        _label(root, text, position, scale, vertex=False)
    return etree.tostring(root, encoding="unicode")


def build(layout, frames):
    """Render both roles from measurements verified against the source drawing."""
    source, mode, requested = layout["problem"]
    proof = DATA["proofs"][f"{source}:{mode}:{requested}"]
    model = read(source, mode, requested, proof["method"])
    overrides = layout.get("axis_samples", [{}, {}, {}])
    grid = {
        name: [
            axis.get(str(value), value)
            for axis, value in zip(overrides, point, strict=True)
        ]
        for name, point in model.points.items()
    }
    grid.update(layout.get("frame_vertices", {}))
    points = project(grid, layout["origin"], layout["axes"])
    split_edges = {}
    for name, a, b, c, d in layout.get("splits", ()):
        points[name] = intersection(points[a], points[b], points[c], points[d])
        split_edges[name] = frozenset((a, b))
    for name, a, b, fraction in layout.get("edge_splits", ()):
        if name in split_edges or not 0 < fraction < 1:
            raise ContentPlanError(
                "a styled helper split needs a distinct interior point"
            )
        position = tuple(
            start + fraction * (end - start)
            for start, end in zip(points[a], points[b], strict=True)
        )
        if name in points and dist(points[name], position) > 0.001:
            raise ContentPlanError("a styled split vertex must lie on its helper edge")
        points.setdefault(name, position)
        split_edges[name] = frozenset((a, b))
    sides = set()
    for a, b, _ in layout["helpers"]:
        edge = split_edges.get(a) or split_edges.get(b) or frozenset((a, b))
        if any(node not in edge and split_edges.get(node) != edge for node in (a, b)):
            raise ContentPlanError("a styled helper split does not meet its edge")
        sides.add(edge)
    triangle = (
        (model.names[0], model.right, model.names[1])
        if model.mode in {"distance", "distance_squared"}
        else model.names
    )
    edges = (*frames[layout["frame"]], *layout.get("extra_edges", ()))
    if model.method == "projected_tangent" and model.right == "K":
        a, b, c = model.names
        triangle = ("K", b, c)
        indices = [i for i, (u, v, _) in enumerate(edges) if {u, v} == {a, b}]
        ak = dist(points[a], points["K"])
        kb = dist(points["K"], points[b])
        ab = dist(points[a], points[b])
        if len(indices) != 1 or min(ak, kb) <= 0.001 or abs(ak + kb - ab) > 0.001:
            raise ContentPlanError("the tangent projection must split one base edge")
        index = indices[0]
        start, end, dashed = edges[index]
        edges = (
            *edges[:index],
            (start, "K", dashed),
            ("K", end, dashed),
            *edges[index + 1 :],
        )
    if sides != {frozenset(side) for side in combinations(triangle, 2)}:
        raise ContentPlanError("the styled helpers must show the reviewed triangle")
    vertices = layout["vertex_labels"]
    helper_labels = layout.get("helper_labels", {})
    canvas = layout["canvas"]
    width, height = canvas
    scale = display_scale(canvas)
    em = FONT_SIZE * scale
    lines = [(points[a], points[b]) for a, b, _ in (*edges, *layout["helpers"])]
    bounds = (-em, -em, width + em, height + em)
    vertex_labels = [
        (name, position, True)
        for name, position in (*vertices.items(), *helper_labels.items())
    ]
    numbers, occupied = place_dimensions(layout, model.given, points, lines, em)
    ascents = layout.get("vertex_label_ascents", {})
    labels = [(text, position, False) for text, position in numbers] + vertex_labels
    positions = [position for _, position in numbers] + place(
        vertex_labels, lines, bounds, em, occupied=occupied, ascents=ascents
    )
    boxes = [
        label_box(text, position, em, vertex=vertex, ascent=ascents.get(text, 0.84))
        for (text, _, vertex), position in zip(labels, positions, strict=True)
    ]
    viewport = (
        min(0, floor(min(box[0] for box in boxes))),
        min(0, floor(min(box[1] for box in boxes))),
        max(width, ceil(max(box[2] for box in boxes))),
        max(height, ceil(max(box[3] for box in boxes))),
    )
    positions = iter(positions)
    numbers = [(text, next(positions)) for text, _ in numbers]
    vertices = {name: next(positions) for name in vertices}
    helper_labels = {name: next(positions) for name in helper_labels}
    args = (points, edges, vertices, numbers, viewport, scale)
    return (
        render(*args),
        render(
            *args,
            helpers=layout["helpers"],
            helper_vertices=helper_labels,
        ),
    )
