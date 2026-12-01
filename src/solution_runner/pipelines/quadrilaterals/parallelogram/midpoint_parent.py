"""Prepare the reviewed midpoint-area methods without network side effects."""

from ...core.content_readback import _presentation_html
from ...core.errors import ContentPlanError
from ...probability.solution_diagrams import repair
from ...triangles.isosceles.planner import RepairPlan, _section
from ...triangles.right.altitude_parent import exact_answer
from ...triangles.right.basic_parent import _targeted
from .midpoint_figures import prepare as prepare_figures
from .midpoint_model import HEIGHT, RULES
from .midpoint_proofs import render
from .midpoint_sources import review_parent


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
    model, height_only, changes, pictures, keys = prepare_figures(
        context, generated_solution_assets
    )
    if RULES.get(content_rule_key) != model.mode:
        raise ContentPlanError("the complete midpoint question differs from its rule")
    if height_only != (content_rule_key == HEIGHT):
        raise ContentPlanError("the midpoint figures differ from the parent methods")
    content = context["normalized_content"]
    solution = _targeted(_section(content, "solution"))
    solution_html = render(model, content_rule_key, pictures)
    if solution and _presentation_html(solution["html"]) == _presentation_html(
        solution_html
    ):
        solution_html = solution["html"]
    plan = repair(
        _section(content, "condition"),
        _targeted(_section(content, "answer")),
        solution,
        exact_answer(model.answer),
        solution_html,
        keys,
        changes,
    )
    return RepairPlan(plan.answer, plan.transformations)
