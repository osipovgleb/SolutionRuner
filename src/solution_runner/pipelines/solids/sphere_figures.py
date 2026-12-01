"""Reuse exact one/two-sphere diagrams in the parent's condition role."""

from bs4 import BeautifulSoup

from ..core.errors import ContentPlanError
from ..quadrilaterals.quantity_content import read_content
from ..triangles.isosceles.planner import _section
from ..triangles.isosceles.side_altitude_figures import condition_changes
from ..word_problems.common import rewrite
from .sphere_model import read_question
from .sphere_sources import CORRECTIONS, MODE_SOURCES, source_bytes

REVERSED_COMPARISON = {
    "e9712e9a-600e-4298-b48f-b5ac287f039d",
    "4bc4a5ea-0709-4e75-a85a-4dba48a9b582",
    "d0366a83-3762-43b6-b4af-3ba7d073b874",
    "e55496f7-6188-4139-9f07-b68645ee862c",
}


def _correct_comparison(context, html):
    if context.get("problem_id") in REVERSED_COMPARISON:
        return html.replace(
            "шара боль\xadше пло\xadща\xadди", "шара меньше пло\xadща\xadди", 1
        )
    return html


def selection(context):
    content, assets, owners = read_content(context, {"image_1"})
    condition = _section(content, "condition")
    if condition is None:
        raise ContentPlanError("one complete sphere condition is required")
    images = BeautifulSoup(condition["html"], "html.parser").find_all("img")
    if len(images) > 1 or any(role != "condition" for role in owners.values()):
        raise ContentPlanError("the reviewed sphere picture belongs in the condition")
    current = assets.get("image_1", {})
    clarified = _correct_comparison(context, condition["html"])
    m = read_question(clarified, images[0].get("data-asset-id") if images else None)
    mode = (
        m.mode
        if m.mode != "combined_radius"
        else "combined_radius_" + ("volume" if m.degree == 3 else "area")
    )
    if current:
        if current["asset_id"] not in MODE_SOURCES[mode]:
            raise ContentPlanError(
                "the sphere diagram depicts another object or number of spheres"
            )
        source_bytes(current["asset_id"])
    return m, mode, condition, current


def prepare(context, generated):
    if generated:
        raise ContentPlanError("reviewed sphere diagrams need no generated copies")
    m, mode, condition, current = selection(context)
    if not MODE_SOURCES[mode]:
        return m, mode, ()
    source = current.get("asset_id", MODE_SOURCES[mode][0])
    source = CORRECTIONS.get(source, source)
    source_bytes(source)
    clarified = _correct_comparison(context, condition["html"])
    changes = condition_changes(
        context,
        {**condition, "html": clarified},
        current,
        "image_1",
        source,
        "/assets/" + source,
    )
    if clarified != condition["html"] and not changes:
        change = rewrite(
            condition, "condition", condition.get("title", "Условие"), clarified
        )
        change["value"]["asset_keys"] = condition["asset_keys"]
        changes = (change,)
    return m, mode, changes
