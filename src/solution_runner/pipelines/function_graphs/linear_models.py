"""One exact affine model for value, inverse and intersection graph questions."""

import hashlib
import json
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

from bs4 import BeautifulSoup

from ..calculus.common import answer
from ..core.errors import ContentPlanError
from ..probability.common import finish
from ..probability.solution_diagrams import spec
from ..triangles.isosceles.planner import _normalized_content, _section
from . import graph_questions, linear_questions, linear_svg

ASSET_DIR = Path(__file__).parent / "assets/linear"


def registry():
    return json.loads((ASSET_DIR / "source-evidence.json").read_text())


def diagram_specs(context, *, condition_asset_bytes=None):
    if not condition_asset_bytes:
        return ()
    evidence = registry()
    source = evidence.get(hashlib.sha256(condition_asset_bytes).hexdigest(), {})
    replacement = source.get("replacement_sha256")
    if not replacement:
        return ()
    assets = _normalized_content(context)["assets"]
    if len(assets) != 1 or assets[0]["asset_id"] not in source["asset_ids"]:
        raise ContentPlanError("the reviewed raster belongs to a different condition")
    entry = evidence[replacement]
    drawing = spec("image_1", (ASSET_DIR / entry["source_file"]).read_text())
    if drawing["sha256"] != replacement or entry["lines"] != source["lines"]:
        raise ContentPlanError(
            "the replacement differs from the reviewed raster geometry"
        )
    return (drawing,)


@dataclass(frozen=True)
class Line:
    color: str
    points: tuple
    marked: bool = True

    @property
    def slope(self):
        p, q = self.points
        if p[0] == q[0]:
            raise ContentPlanError("a linear-function graph cannot be vertical")
        return (q[1] - p[1]) / (q[0] - p[0])

    @property
    def intercept(self):
        x, y = self.points[0]
        return y - self.slope * x

    def value(self, x):
        return self.slope * x + self.intercept


@dataclass(frozen=True)
class Analysis:
    kind: str
    target: Fraction | None
    lines: tuple[Line, ...]
    intersection: tuple | None
    result: Fraction


def analyze(kind, target, lines):
    if kind in {"value", "argument"}:
        if len(lines) != 1:
            raise ContentPlanError(
                "one linear graph is required for a function value or argument"
            )
        one = lines[0]
        if kind == "argument" and one.slope == 0:
            raise ContentPlanError("a constant function has no unique inverse argument")
        result = (
            one.value(target)
            if kind == "value"
            else (target - one.intercept) / one.slope
        )
        return Analysis(kind, target, lines, None, result)
    if len(lines) != 2 or lines[0].slope == lines[1].slope:
        raise ContentPlanError(
            "two nonparallel lines are required for a unique intersection"
        )
    first, second = lines
    x = (second.intercept - first.intercept) / (first.slope - second.slope)
    y = first.value(x)
    return Analysis(kind, None, lines, (x, y), x if kind == "intersection_x" else y)


def calculate(context, data, mime):
    content = _normalized_content(context)
    kind, target = linear_questions.parse(context)
    for section in content["sections"]:
        if section.get("key") != "condition" and (
            section.get("asset_keys")
            or BeautifulSoup(section.get("html", ""), "html.parser").select(
                "img, [data-asset-id], [data-asset-key]"
            )
        ):
            raise ContentPlanError(
                "these linear graph methods use only the original condition image"
            )
    if (
        len(content["assets"]) != 1
        or str(mime).split(";")[0].lower() != "image/svg+xml"
        or not data
    ):
        raise ContentPlanError("one inspected SVG condition image is required")
    entry = registry().get(hashlib.sha256(data).hexdigest())
    if not entry or entry["grid_unit"] != [1, 1]:
        raise ContentPlanError(
            "the graph bytes and coordinate units require an inspected registration"
        )
    geometry = linear_svg.read(
        data,
        reference_lines=entry["lines"] if entry.get("reviewed_reference_line") else (),
    )
    if geometry != entry["lines"]:
        raise ContentPlanError(
            "the current SVG geometry disagrees with the inspected lattice points"
        )
    lines = tuple(
        Line(
            g["color"],
            tuple(tuple(map(Fraction, p)) for p in g["points"]),
            entry.get("marked", True),
        )
        for g in geometry
    )
    return analyze(kind, target, lines)


def build_context_repair_plan(
    context,
    *,
    condition_asset_bytes,
    current_asset_content_type,
    generated_solution_assets=(),
):
    from .linear_proof import proof

    drawings = diagram_specs(context, condition_asset_bytes=condition_asset_bytes)
    if drawings:
        if str(current_asset_content_type).split(";", 1)[0].lower() != "image/png":
            raise ContentPlanError("the reviewed conversion requires the original PNG")
        (drawing,) = drawings
        data, mime = drawing["svg_text"].encode(), "image/svg+xml"
    else:
        if generated_solution_assets:
            raise ContentPlanError("the native SVG needs no generated replacement")
        data, mime = condition_asset_bytes, current_asset_content_type
    a = calculate(context, data, mime)
    content = _normalized_content(context)
    condition, ans, solution = (
        _section(content, k) for k in ("condition", "answer", "solution")
    )
    plan = finish(condition, ans, solution, answer(a.result), proof(a))
    if not drawings:
        return plan
    return graph_questions.replace_figure(
        context, plan, condition, drawing, generated_solution_assets
    )
