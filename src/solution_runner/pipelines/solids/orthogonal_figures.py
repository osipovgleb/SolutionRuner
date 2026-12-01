"""Retain each child's exact numerical drawing in its condition role."""

from bs4 import BeautifulSoup

from ..core.errors import ContentPlanError
from ..quadrilaterals.quantity_content import read_content
from ..triangles.isosceles.planner import _section
from ..triangles.isosceles.side_altitude_figures import condition_changes
from .orthogonal_reader import read
from .orthogonal_sources import DATA, RULES, source_bytes


def selection(context, rule):
    content, assets, owners = read_content(context, {"image_1"})
    condition = _section(content, "condition")
    if condition is None:
        raise ContentPlanError("one complete numeric solid condition is required")
    images = BeautifulSoup(condition["html"], "html.parser").find_all("img")
    if len(images) != 1 or len(assets) != 1 or owners != {"image_1": "condition"}:
        raise ContentPlanError(
            "the numerical solid requires its original condition drawing"
        )
    model, kind = read(
        condition["html"], images[0]["data-asset-id"], quantity=DATA["quantities"][rule]
    )
    accepted = {RULES[rule], *DATA.get("alternate_topologies", {}).get(rule, ())}
    if kind not in accepted:
        raise ContentPlanError(
            "the diagram differs from the parent's reviewed solid topology"
        )
    return model


def condition_svg(context):
    content = context["normalized_content"]
    asset = content["assets"][0]
    source = asset["asset_id"]
    replacement = DATA.get("condition_svg", {}).get(source)
    if replacement is None:
        return ()
    figures = DATA["figures"]
    if any(
        figures[source][key] != figures[replacement][key] for key in ("shape", "given")
    ):
        raise ContentPlanError("the SVG must depict the same solid and dimensions")
    source_bytes(replacement)
    condition = _section(content, "condition")
    markup = BeautifulSoup(condition["html"], "html.parser")
    markup.img["data-transformation-target-id"] = "asset:image_1"
    return condition_changes(
        context,
        {**condition, "html": str(markup)},
        asset,
        "image_1",
        replacement,
        "/assets/" + replacement,
    )
