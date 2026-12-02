"""Prepare actual polyhedron volumes through pinned parent methods and shared figures."""

from ..quadrilaterals.quantity_repair import repair_quantity
from . import polyhedron_figures, polyhedron_proofs
from .polyhedron_sources import STYLES, review_parent


def prepare(
    context,
    *,
    parent_condition_asset_id,
    parent_solution_html,
    parent_solution_assets=(),
    generated_solution_assets=(),
    content_rule_key,
):
    review_parent(
        content_rule_key,
        parent_condition_asset_id,
        parent_solution_html,
        parent_solution_assets,
    )
    m, changes, picture, keys = polyhedron_figures.prepare(
        context, generated_solution_assets, rule=content_rule_key
    )
    style = STYLES[content_rule_key]
    figure = ""
    reviewed = polyhedron_figures.RECTANGULAR_CONDITIONS.get(context.get("problem_id"))
    if picture and (
        style.get("center_solution_figure")
        or reviewed
        and reviewed[0] == content_rule_key
    ):
        figure = "<center>" + picture + "</center>"
        picture = ""
    return repair_quantity(
        context,
        m.answer,
        figure
        + polyhedron_proofs.render(
            m,
            picture,
            note=style["note"],
            relative=style.get("relative", False),
        ),
        keys,
        changes,
    )
