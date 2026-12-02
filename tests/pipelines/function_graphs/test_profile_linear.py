"""Shared affine graphs, inspected lattice points and the parents' proof methods."""

import hashlib
import json
from copy import deepcopy
from fractions import Fraction
from pathlib import Path

import pytest
from bs4 import BeautifulSoup
from test_profile_hyperbolas import plan, replay

from solution_runner.pipelines.core.errors import ContentPlanError
from solution_runner.pipelines.core.group_profiles import get_group_profile
from solution_runner.pipelines.core.numbers import parse_rational
from solution_runner.pipelines.function_graphs import linear_models as model
from solution_runner.pipelines.function_graphs import linear_svg

ROOT = Path(__file__).resolve().parents[3]
DATA = json.loads(
    (Path(__file__).parent / "fixtures/category_12_linear.json").read_text()
)
CASES = DATA["cases"]


def case_for(task):
    return next(c for c in CASES if c["task"] == task)


def data_for(case):
    return (ROOT / case["condition_file"]).read_bytes()


def changed(case, old, new):
    context = deepcopy(case["context"])
    condition = next(
        s for s in context["normalized_content"]["sections"] if s["key"] == "condition"
    )
    assert old in condition["html"]
    condition["html"] = condition["html"].replace(old, new)
    return context


@pytest.mark.parametrize("group", DATA["groups"], ids=lambda g: g["key"])
def test_five_groups_register_one_affine_graph_rule(group):
    profile = get_group_profile(group["key"])
    assert profile.content_rule_key == group["rule"] == "linear-function-graph"
    assert profile.source_group_id == group["uuid"]
    assert profile.snapshot_theme_id == group["theme_uuid"]
    assert profile.group_order_index == group["order"]
    assert profile.catalog_snapshot_id == "41bc4d03-40cd-4407-8dea-df76e3f47ea8"
    assert (
        profile.category_key == "12" and profile.existing_solution_policy == "rewrite"
    )


@pytest.mark.parametrize("case", CASES, ids=lambda c: c["task"])
def test_sources_replay_without_saved_answers_or_solution_numbers(case):
    context = deepcopy(case["context"])
    original = deepcopy(context)
    p = plan(case, context)
    saved = next(
        s["html"]
        for s in context["normalized_content"]["sections"]
        if s["key"] == "answer"
    )
    assert parse_rational(p.answer) == parse_rational(
        BeautifulSoup(saved, "html.parser").get_text()
    )
    assert context == original
    for s in context["normalized_content"]["sections"]:
        if s["key"] in {"answer", "solution"}:
            s["html"] = "<p>999999999</p>"
    assert plan(case, context).answer == p.answer
    updated = replay(original, p.transformations)
    assert plan(case, updated).transformations == ()
    assert (
        updated["normalized_content"]["assets"]
        == original["normalized_content"]["assets"]
    )
    original_condition = next(
        s for s in original["normalized_content"]["sections"] if s["key"] == "condition"
    )
    assert original_condition == next(
        s for s in updated["normalized_content"]["sections"] if s["key"] == "condition"
    )
    assert all(
        t["transformation_target_id"].startswith(("section:solution", "section:answer"))
        for t in p.transformations
    )


@pytest.mark.parametrize("case", CASES, ids=lambda c: c["task"])
def test_raw_svg_geometry_and_exact_affine_equations_agree(case):
    data = data_for(case)
    digest = hashlib.sha256(data).hexdigest()
    assert digest == case["condition_sha256"]
    entry = model.registry()[digest]
    assert entry["grid_unit"] == [1, 1]
    assert linear_svg.read(data) == entry["lines"]
    a = model.calculate(case["context"], data, "image/svg+xml")
    for one in a.lines:
        assert all(one.value(x) == y for x, y in one.points)
    if a.kind == "value":
        assert a.result == a.lines[0].value(a.target)
    elif a.kind == "argument":
        assert a.lines[0].value(a.result) == a.target
    else:
        x, y = a.intersection
        assert all(one.value(x) == y for one in a.lines)
        assert a.result == (x if a.kind == "intersection_x" else y)
    with pytest.raises(ContentPlanError, match="inspected registration"):
        plan(case, data=data + b" ")


@pytest.mark.parametrize("case", CASES, ids=lambda c: c["task"])
@pytest.mark.parametrize(
    "mode", ["leading", "trailing", "extra_math", "extra_image", "wrong_image"]
)
def test_full_questions_and_figure_identity_cannot_ignore_changes(case, mode):
    context = deepcopy(case["context"])
    condition = next(
        s for s in context["normalized_content"]["sections"] if s["key"] == "condition"
    )
    if mode in {"leading", "trailing"}:
        extra = "<p>Ответ округлите до целого числа.</p>"
        condition["html"] = (
            extra + condition["html"]
            if mode == "leading"
            else condition["html"] + extra
        )
    elif mode == "extra_math":
        condition["html"] += '<span data-inline-latex="x=0"></span>'
    elif mode == "extra_image":
        condition["html"] += '<img src="/assets/foreign"/>'
    else:
        soup = BeautifulSoup(condition["html"], "html.parser")
        soup.img["src"] = "/assets/foreign"
        condition["html"] = str(soup)
    with pytest.raises(ContentPlanError):
        plan(case, context)


@pytest.mark.parametrize("case", CASES, ids=lambda c: c["task"])
def test_foreign_solution_figures_and_rasters_fail_closed(case):
    context = deepcopy(case["context"])
    next(
        s for s in context["normalized_content"]["sections"] if s["key"] == "solution"
    )["html"] += '<img src="/assets/foreign"/>'
    with pytest.raises(ContentPlanError, match="only the original"):
        plan(case, context)
    with pytest.raises(ContentPlanError, match="inspected SVG"):
        plan(case, mime="image/png")


@pytest.mark.parametrize("case", CASES, ids=lambda c: c["task"])
def test_parent_methods_are_selected_by_the_question_and_use_actual_graph_colors(case):
    p = plan(case)
    updated = replay(case["context"], p.transformations)
    html = next(
        s["html"]
        for s in updated["normalized_content"]["sections"]
        if s["key"] == "solution"
    )
    if case["group"] == "508895":
        methods = BeautifulSoup(html, "html.parser").select(
            'section[data-content-kind="solution"]'
        )
        assert len(methods) == 2
        assert "любом участке" in methods[0].get_text()
        assert "свободный член" in methods[1].get_text()
    elif case["group"] == "508903":
        assert "решим систему" in html and r"\begin{cases}" in html
    else:
        assert "тёмно-синим" in html and "бирюзовым" in html
        assert "оранжевым" not in html
        assert "приращений" in html and "тангенс" in html
        assert ("найти ординату" in html) == (case["group"] != "509197")


def test_wrong_saved_positive_argument_is_replaced_with_the_requested_negative_one():
    case = case_for("508898")
    updated = replay(case["context"], plan(case).transformations)
    html = next(
        s["html"]
        for s in updated["normalized_content"]["sections"]
        if s["key"] == "solution"
    )
    assert "f(-10)" in html and "f(10)" not in html


def test_requested_marked_value_uses_the_other_reference_point_without_zero_denominator():
    case = case_for("508895")
    p = plan(case, changed(case, "f(-5)", "f(-1)"))
    assert p.answer == "-3"
    case = case_for("508903")
    assert plan(case, changed(case, "f(x)=-13{,}5", "f(x)=4")).answer == "3"


def test_constant_inverse_parallel_lines_and_vertical_graphs_are_not_unique_functions():
    constant = model.Line(
        "#143B8F", ((Fraction(0), Fraction(1)), (Fraction(1), Fraction(1)))
    )
    assert model.analyze("value", Fraction(5), (constant,)).result == 1
    with pytest.raises(ContentPlanError, match="no unique inverse"):
        model.analyze("argument", Fraction(1), (constant,))
    with pytest.raises(ContentPlanError, match="nonparallel"):
        model.analyze("intersection_x", None, (constant, constant))
    vertical = model.Line(
        "#143B8F", ((Fraction(0), Fraction(1)), (Fraction(0), Fraction(2)))
    )
    with pytest.raises(ContentPlanError, match="vertical"):
        model.analyze("value", Fraction(1), (vertical,))


def test_audited_point_data_must_agree_with_independently_read_geometry(monkeypatch):
    case = case_for("508895")
    original = model.registry()
    original[case["condition_sha256"]]["lines"][0]["points"][0][0] += 1
    monkeypatch.setattr(model, "registry", lambda: original)
    with pytest.raises(ContentPlanError, match="disagrees"):
        plan(case)


@pytest.mark.parametrize(
    "graphs",
    ["линейных функций", 'функций вида <span data-inline-latex="f(x)=kx+b"></span>'],
)
def test_question_with_named_intersection_point_selects_the_requested_coordinate(
    graphs,
):
    from solution_runner.pipelines.function_graphs.linear_questions import parse

    example = case_for("509197")
    context = deepcopy(example["context"])
    condition = next(
        s for s in context["normalized_content"]["sections"] if s["key"] == "condition"
    )
    image = BeautifulSoup(condition["html"], "html.parser").img
    condition["html"] = (
        f"<p>{image}На рисунке изображены графики {graphs}, которые пересекаются "
        'в точке <var data-math-identifier="A">A</var>. Найдите абсциссу точки '
        '<var data-math-identifier="A">A</var>.</p>'
    )
    assert parse(context) == ("intersection_x", None)
    condition["html"] = condition["html"].replace("абсциссу", "ординату")
    assert parse(context) == ("intersection_y", None)


def test_reviewed_raster_replaces_only_the_condition_picture():
    context = deepcopy(case_for("509197")["context"])
    content = context["normalized_content"]
    condition = next(s for s in content["sections"] if s["key"] == "condition")
    asset = content["assets"][0]
    source_id = "d3fd9b9d-d6a6-4ccb-9faa-cbe065c65fe1"
    entry = next(v for v in model.registry().values() if source_id in v["asset_ids"])
    original = (model.ASSET_DIR / entry["source_file"]).read_bytes()
    condition["html"] = condition["html"].replace(asset["asset_id"], source_id)
    condition["html"] = (
        condition["html"].replace("\u00ad", "").replace("абсциссу", "ординату")
    )
    soup = BeautifulSoup(condition["html"], "html.parser")
    del soup.img["data-transformation-target-id"]
    condition["html"] = str(soup)
    asset.update(asset_id=source_id, url=f"/assets/{source_id}")
    (diagram,) = model.diagram_specs(context, condition_asset_bytes=original)
    prepared = {
        "asset_key": "image_1",
        "sha256": diagram["sha256"],
        "source_asset_id": "reviewed-vector",
        "url": "/assets/reviewed-vector",
    }

    planned = model.build_context_repair_plan(
        context,
        condition_asset_bytes=original,
        current_asset_content_type="image/png",
        generated_solution_assets=(prepared,),
    )
    assert planned.answer == "26"
    by_target = {t["transformation_target_id"]: t for t in planned.transformations}
    assert by_target["asset:image_1"]["value"]["asset_id"] == "reviewed-vector"
    updated = next(
        t["value"]["html"]
        for key, t in by_target.items()
        if key.startswith("section:condition")
    )
    assert BeautifulSoup(updated, "html.parser").get_text() == soup.get_text()
    assert linear_svg.read(diagram["svg_text"].encode()) == entry["lines"]
    assert model.diagram_specs(context, condition_asset_bytes=original + b" ") == ()


def test_unmarked_line_accepts_only_reviewed_points_on_the_lattice():
    context = deepcopy(case_for("508895")["context"])
    asset = context["normalized_content"]["assets"][0]
    condition = next(
        s for s in context["normalized_content"]["sections"] if s["key"] == "condition"
    )
    source_id = "c6795cc3-87b7-4de1-99b9-e6efcb9fffba"
    entry = next(v for v in model.registry().values() if source_id in v["asset_ids"])
    data = (model.ASSET_DIR / entry["source_file"]).read_bytes()
    condition["html"] = condition["html"].replace(asset["asset_id"], source_id)
    asset.update(asset_id=source_id, url=f"/assets/{source_id}")
    result = model.build_context_repair_plan(
        context, condition_asset_bytes=data, current_asset_content_type="image/svg+xml"
    )
    assert all("отмеченн" not in t["value"]["html"] for t in result.transformations)
    assert "узл" in result.solution_html
    line = {**entry["lines"][0], "points": [[-2, 1], [0, -1]]}
    with pytest.raises(ContentPlanError, match="lie on"):
        linear_svg.read(data, reference_lines=(line,))
