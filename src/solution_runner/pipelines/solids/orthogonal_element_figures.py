"""Retain exact native roles and prepare only reviewed missing solution diagrams."""

from collections import defaultdict

from bs4 import BeautifulSoup

from ..core.errors import ContentPlanError
from ..probability.solution_diagrams import spec
from ..quadrilaterals.parallelogram.midpoint_figures import _attach
from ..quadrilaterals.quantity_content import read_content
from ..triangles.isosceles.planner import _section
from ..triangles.isosceles.side_altitude_figures import _identity, condition_changes
from .orthogonal_element_input import read as question
from .orthogonal_element_model import read
from .orthogonal_element_sources import DATA, source_bytes
from .orthogonal_element_svg import render

KEY = "orthogonal_element_solution"
STYLED = DATA.get("styled_figures", {})
ORIGINS = defaultdict(set)
for replacement, originals in DATA.get("previous_styled_conditions", {}).items():
    ORIGINS[replacement].update([originals] if isinstance(originals, str) else originals)
for original, pair in STYLED.items():
    ORIGINS[pair["condition"]].add(original)


def original_source(current, mode, requested):
    originals = ORIGINS.get(current)
    if not originals:
        return current
    matched = [
        source
        for source in originals
        if f"{source}:{mode}:{requested}" in DATA["proofs"]
    ]
    if len(matched) != 1:
        raise ContentPlanError(
            "the styled condition must identify one reviewed construction"
        )
    return matched[0]


def selection(context, method=None):
    content, assets, owners = read_content(context, {"image_1", "image_2", KEY})
    condition = _section(content, "condition")
    if condition is None or "image_1" not in assets or owners["image_1"] != "condition":
        raise ContentPlanError(
            "the complete own numerical condition drawing is required"
        )
    images = BeautifulSoup(condition["html"], "html.parser").find_all("img")
    if (
        len(images) != 1
        or len(assets) > 2
        or any(role != "solution" for key, role in owners.items() if key != "image_1")
    ):
        raise ContentPlanError(
            "one original condition and one solution diagram are supported"
        )
    current = assets["image_1"]["asset_id"]
    mode, requested = question(condition["html"], current)
    source = original_source(current, mode, requested)
    review = DATA["proofs"].get(source + ":" + mode + ":" + requested)
    model = read(source, mode, requested, method or (review or {}).get("method"))
    if source in STYLED and "image_2" not in assets:
        styled = STYLED[source]
        source_bytes(styled["condition"])
        source_bytes(styled["solution"])
        return model, assets, KEY, styled["solution"], None
    native = review["solution_source"]
    if native:
        source_bytes(native)
        if (
            KEY in assets
            or "image_2" in assets
            and assets["image_2"]["asset_id"] != native
        ):
            raise ContentPlanError(
                "the existing solution drawing has different dimensions or helpers"
            )
        return model, assets, "image_2", native, None
    if "image_2" in assets:
        raise ContentPlanError(
            "the missing helper drawing cannot reuse an unreviewed parent image"
        )
    return model, assets, KEY, source, spec(KEY, render(source, model))


def diagram_specs(context):
    diagram = selection(context)[-1]
    return (diagram,) if diagram else ()


def prepare(context, method, generated):
    model, assets, key, source, diagram = selection(context, method)
    identifier, url = _identity(key, source, diagram, generated)
    picture, changes = _attach(assets.get(key), key, identifier, url, "solution")
    current = assets["image_1"]
    original = original_source(current["asset_id"], model.mode, model.requested)
    styled = STYLED.get(original)
    if styled and source == styled["solution"]:
        condition = _section(context["normalized_content"], "condition")
        replacement = styled["condition"]
        changes.extend(
            condition_changes(
                context,
                condition,
                current,
                "image_1",
                replacement,
                "/assets/" + replacement,
                preserve_assets=(key,),
            )
        )
        if any(
            item.get("transformation_target_id") == "asset:" + key
            and item.get("operation") == "add"
            for item in (context.get("transformations") or {}).get("items", ())
        ):
            for change in changes:
                if change["transformation_target_id"] == "asset:" + key:
                    change["operation"] = "add"
    return model, picture, (key,), tuple(changes)
