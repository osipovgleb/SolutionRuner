"""Derive pyramid scale and cut ratios from the geometric relation in the question."""

import sympy as sp

from ..core.errors import ContentPlanError
from .measurements import positive
from .pyramid_model import Pyramid


def scaling(body, target, raw, height_only=False, *, decrease=False):
    if target == "volume" and not height_only and body != "правильного тетраэдра":
        raise ContentPlanError(
            "the reviewed volume-similarity parent uses a regular tetrahedron"
        )
    k = positive(raw, words=True)
    if k <= 1:
        raise ContentPlanError("the growth factor must exceed one")
    power = 1 if height_only else 3 if target == "volume" else 2
    return Pyramid(
        "scale_height"
        if height_only
        else "scale_volume"
        if power == 3
        else "scale_area",
        (k,),
        k**power,
        body,
        {"k": k, "power": sp.Integer(power)},
        ("decrease",) if decrease else (),
    )


def independent_volume_scale(given):
    volume, height, side = map(positive, given)
    if height <= 1 or side <= 1:
        raise ContentPlanError("both pyramid growth factors must exceed one")
    return Pyramid(
        "independent_volume_scale",
        (volume, height, side),
        volume * height * side**2,
        "square",
    )


def cut(kind, given, *, names=()):
    values = tuple(positive(v) for v in given)
    volume = values[0]
    if kind == "edge_cut":
        a, b = values[1:]
        ratio = sp.Max(a, b) / (a + b)
    else:
        ratio = {
            "hex_whole": sp.Integer(3 if names == ("SABD",) else 6),
            "square_midpoint": sp.Rational(1, 4),
            "midline_cut": sp.Rational(1, 4),
            "box_tetrahedron": sp.Rational(1, 6),
            "box_from_tetrahedron": sp.Integer(6),
            "cube_center": sp.Rational(1, 6),
        }[kind]
    return Pyramid(
        kind,
        values,
        sp.simplify(volume * ratio),
        q={"V_0": volume, "k": ratio, "V": sp.simplify(volume * ratio)},
        names=names,
    )


def reduced_lateral_area(given):
    area, divisor = (positive(v, words=True) for v in given)
    if divisor <= 1:
        raise ContentPlanError("the reduction factor must exceed one")
    return Pyramid("reduced_lateral_area", (area, divisor), area / divisor**2)


def section(kind, given):
    a = positive(given[0])
    side = a / 2
    return Pyramid(kind, (a,), side * side, q={"a": a, "t": side, "S": side * side})
