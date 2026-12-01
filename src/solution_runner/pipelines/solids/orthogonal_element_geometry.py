"""Bind named vertices to marked lengths without assuming unmarked offsets."""

import re

import sympy as sp

from ..core.errors import ContentPlanError
from .orthogonal_geometry import OrthogonalSolid
from .orthogonal_shapes import block, step_rise
from .regular_prism_geometry import cosine, degrees

VERTEX = r"[A-G](?:_[123])?"
POINT = rf"(?:{VERTEX}|K)"
STEP_MEASUREMENTS = {"width", "depth", "height", "rise", "upper_width"}
RIDGE_MEASUREMENTS = {
    "width",
    "depth",
    "base_height",
    "rise",
    "upper_width",
    "right_ledge",
}


def rectangle(x0, x1, y0, y1, z, names):
    return {
        name: sp.ImmutableMatrix(p)
        for name, p in zip(
            names,
            ((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)),
            strict=True,
        )
    }


def step_points(g):
    x, y, h, rise, w = (
        g[k] for k in ("width", "depth", "height", "rise", "upper_width")
    )
    points = rectangle(0, x, 0, y, 0, ("A", "B", "C", "D"))
    points.update(rectangle(0, w, 0, y, h, ("A_2", "B_2", "C_2", "D_2")))
    points.update(rectangle(w, x, 0, y, h - rise, ("A_1", "B_1", "C_1", "D_1")))
    return points


def ridge_points(g):
    x, y, low, rise, w, right = (
        g[k]
        for k in ("width", "depth", "base_height", "rise", "upper_width", "right_ledge")
    )
    left = x - w - right
    points = rectangle(0, x, 0, y, 0, ("D", "C", "B", "A"))
    points.update(rectangle(0, x, 0, y, low, ("D_1", "C_1", "B_1", "A_1")))
    points.update(rectangle(left, left + w, 0, y, low, ("D_2", "C_2", "B_2", "A_2")))
    points.update(
        rectangle(left, left + w, 0, y, low + rise, ("D_3", "C_3", "B_3", "A_3"))
    )
    return points


def elbow_points(g):
    x, h, w, d = (g[k] for k in ("width", "height", "upper_width", "upper_depth"))
    points = {
        "F": (0, 0, 0),
        "E": (x, 0, 0),
        "D": (x, -d, 0),
        "C": (w, -d, 0),
        "D_2": (0, 0, h),
        "C_2": (w, 0, h),
        "B_2": (w, -d, h),
        "A_2": (0, -d, h),
    }
    if "depth" in g:
        points.update(A=(0, -g["depth"], 0), B=(w, -g["depth"], 0))
    if "rise" in g:
        low = h - g["rise"]
        points.update(
            C_1=(w, -d, low),
            D_1=(x, -d, low),
            E_1=(x, 0, low),
            F_1=(w, 0, low),
            G_1=(0, -d, low),
        )
        if "depth" in g:
            points.update(A_1=(0, -g["depth"], low), B_1=(w, -g["depth"], low))
    return {name: sp.ImmutableMatrix(p) for name, p in points.items()}


def step(g):
    solid = step_rise(
        tuple(g[k] for k in ("width", "depth", "height", "rise", "upper_width"))
    ).solid
    points = step_points(g)
    if any(not solid.on_boundary(tuple(p)) for p in points.values()):
        raise ContentPlanError("a step vertex lies outside its actual boundary")
    return points


def ridge(g):
    x, y, low, rise, w, right = (
        g[k]
        for k in ("width", "depth", "base_height", "rise", "upper_width", "right_ledge")
    )
    left = x - w - right
    if left <= 0:
        raise ContentPlanError("the upper ridge must leave both marked shoulders")
    solid = OrthogonalSolid((block((x, y, low)), block((w, y, rise), (left, 0, low))))
    points = ridge_points(g)
    if any(not solid.on_boundary(tuple(p)) for p in points.values()):
        raise ContentPlanError("a ridge vertex lies outside its actual boundary")
    return points


def elbow(g):
    if (
        g["upper_width"] >= g["width"]
        or "depth" in g
        and g["depth"] <= g["upper_depth"]
    ):
        raise ContentPlanError("the elbow arms must extend beyond the tower")
    if "rise" in g and g["rise"] >= g["height"]:
        raise ContentPlanError("the upper tower must leave a positive lower shelf")
    return elbow_points(g)


def _relative_ridge(lengths, origin):
    vertices = ridge_points(lengths)
    if origin not in vertices:
        raise ContentPlanError("the ridge reference must be a named vertex")
    return {name: point - vertices[origin] for name, point in vertices.items()}


def symbolic_points(kind, given, *, unmarked_step=False, ridge_origin=None):
    actual = frame(kind, given, unmarked_step=unmarked_step, ridge_origin=ridge_origin)
    names = {"step": STEP_MEASUREMENTS, "ridge": RIDGE_MEASUREMENTS}.get(kind, given)
    symbols = {k: sp.Symbol(k, positive=True) for k in names}
    vertices = {"step": step_points, "ridge": ridge_points, "elbow": elbow_points}[
        kind
    ](symbols)
    if ridge_origin is not None:
        vertices = _relative_ridge(symbols, ridge_origin)
    return {name: point for name, point in vertices.items() if name in actual}


def frame(kind, given, *, unmarked_step=False, ridge_origin=None):
    factories = {"step": step, "ridge": ridge, "elbow": elbow}
    if kind not in factories or not isinstance(given, dict):
        raise ContentPlanError(
            "an explicitly reviewed named orthogonal figure is required"
        )
    allowed = {
        "step": STEP_MEASUREMENTS,
        "ridge": RIDGE_MEASUREMENTS,
        "elbow": {"width", "height", "upper_width", "upper_depth", "depth", "rise"},
    }[kind]
    required = allowed - ({"depth", "rise"} if kind == "elbow" else set())
    if kind == "step" and unmarked_step:
        required = {"width", "depth", "height"}
    if ridge_origin is not None:
        if kind != "ridge":
            raise ContentPlanError("only a ridge supports a reviewed reference vertex")
        required = set()
    if not required <= set(given) <= allowed:
        raise ContentPlanError(
            "the named figure dimensions are incomplete or unreviewed"
        )
    if any(
        not isinstance(v, str) or re.fullmatch(r"[1-9]\d*(?:/[1-9]\d*)?", v) is None
        for v in given.values()
    ):
        raise ContentPlanError(
            "reviewed positive rational diagram lengths are required"
        )
    lengths = {k: sp.Rational(v) for k, v in given.items()}
    if ridge_origin is not None:
        if "width" in lengths and lengths["width"] <= (
            lengths.get("upper_width", 0) + lengths.get("right_ledge", 0)
        ):
            raise ContentPlanError("the upper ridge must leave both marked shoulders")
        unknown = {k: sp.Symbol(k, positive=True) for k in allowed - lengths.keys()}
        return {
            name: point
            for name, point in _relative_ridge(
                {**lengths, **unknown}, ridge_origin
            ).items()
            if not point.free_symbols
        }
    if kind == "step" and lengths.keys() != allowed:
        for mark, whole in (("upper_width", "width"), ("rise", "height")):
            if mark in lengths and lengths[mark] >= lengths[whole]:
                raise ContentPlanError(
                    "the given step dimensions cannot form the solid"
                )
        unknown = {k: sp.Symbol(k) for k in allowed - lengths.keys()}
        return {
            name: point
            for name, point in step_points({**lengths, **unknown}).items()
            if not point.free_symbols
        }
    return factories[kind](lengths)


def requested(points, raw, count):
    if (
        not isinstance(raw, str)
        or re.fullmatch(rf"(?:{POINT}){{{count}}}", raw) is None
    ):
        raise ContentPlanError("complete canonical named vertices are required")
    names = tuple(re.findall(POINT, raw))
    if len(set(names)) != count or any(n not in points for n in names):
        raise ContentPlanError(
            "the requested vertices need explicit diagram measurements"
        )
    return tuple(points[n] for n in names)


def squared(points, segment):
    a, b = requested(points, segment, 2)
    delta = b - a
    return sp.expand(delta.dot(delta))


def answer(points, mode, raw):
    if mode in {"distance", "distance_squared"}:
        total = squared(points, raw)
        return sp.sqrt(total) if mode == "distance" else total
    if mode not in {"angle", "tangent"}:
        raise ContentPlanError("one reviewed named geometric quantity is required")
    a, b, c = requested(points, raw, 3)
    cos = cosine(a - b, c - b)
    if mode == "angle":
        return degrees(cos)
    if cos <= 0:
        raise ContentPlanError("the parent tangent method requires an acute angle")
    return sp.simplify(sp.sqrt(1 - cos * cos) / cos)
