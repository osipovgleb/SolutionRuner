"""Prepare orthogonal volume methods through the shared frozen content runtime."""

from ..core.errors import ContentPlanError
from ..quadrilaterals.quantity_repair import repair_quantity
from . import orthogonal_element_parent, orthogonal_proofs, orthogonal_surface_proofs
from .orthogonal_element_sources import PARENTS as ELEMENTS
from .orthogonal_figures import condition_svg, selection
from .orthogonal_sources import DATA, review_parent


def prepare(
    context,
    *,
    parent_condition_asset_id,
    parent_solution_html,
    parent_solution_assets=(),
    generated_solution_assets=(),
    content_rule_key,
):
    if content_rule_key in ELEMENTS:
        return orthogonal_element_parent.prepare(
            context,
            parent_condition_asset_id=parent_condition_asset_id,
            parent_solution_html=parent_solution_html,
            parent_solution_assets=parent_solution_assets,
            generated_solution_assets=generated_solution_assets,
            content_rule_key=content_rule_key,
        )
    review_parent(
        content_rule_key,
        parent_condition_asset_id,
        parent_solution_html,
        parent_solution_assets,
    )
    if generated_solution_assets:
        raise ContentPlanError("the exact numerical condition drawings must be reused")
    model = selection(context, content_rule_key)
    changes = condition_svg(context)
    quantity = DATA["quantities"][content_rule_key]
    source = context["normalized_content"]["assets"][0]["asset_id"]
    shape = DATA["figures"][source]["shape"]
    if shape == "unit_cross":
        return repair_quantity(
            context,
            model.solid.surface if quantity == "surface" else model.answer,
            orthogonal_proofs.unit_cross(model, quantity),
            changes=changes,
        )
    if quantity == "surface":
        alternatives = DATA.get("alternate_surface_styles", {}).get(
            content_rule_key, {}
        )
        style = alternatives.get(shape, DATA["surface_styles"][content_rule_key])
        return repair_quantity(
            context,
            model.solid.surface,
            orthogonal_surface_proofs.render(model, style),
            changes=changes,
        )
    return repair_quantity(
        context,
        model.answer,
        orthogonal_proofs.render(model, DATA["orders"][content_rule_key]),
        changes=changes,
    )
