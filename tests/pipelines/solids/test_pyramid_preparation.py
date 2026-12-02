"""Verify every reviewed pyramid source, proof, correction, profile and stable replay."""

from copy import deepcopy

import pytest
from midpoint_source_cases import replay, section
from pyramid_formula_oracle import verify
from pyramid_source_cases import CASES, GROUPS, arguments, plan, read, saved_answer
from sphere_formula_oracle import PiParser

from solution_runner.pipelines.core.errors import ContentPlanError
from solution_runner.pipelines.core.group_profiles import get_group_profile
from solution_runner.pipelines.core.handler_registry import get_handler
from solution_runner.pipelines.solids.pyramid_proofs import render
from solution_runner.pipelines.solids.pyramid_reader import read as read_question


@pytest.mark.parametrize(
    "volume,height,side,answer",
    [(16, "2", "1,5", 72), (9, "1,5", "2", 54), (4, "3", "2", 48)],
)
def test_independent_pyramid_scaling_squares_only_the_base_side(
    volume, height, side, answer
):
    question = (
        f"<p>Даны две правильные четырёхугольные пирамиды. Объём первой пирамиды равен {volume}. "
        f"У второй пирамиды высота в {height} раза больше, а сторона основания в {side} раза "
        "больше, чем у первой. Найдите объём второй пирамиды.</p>"
    )
    model = read_question(question)
    assert model.kind == "independent_volume_scale" and model.answer == answer


@pytest.mark.parametrize(
    "base,edge,tangent,answer",
    [
        ("четырёхугольной", 22, r"\sqrt{14}", 11),
        ("треугольной", 5, r"0{,}25\sqrt{11}", 8),
    ],
)
def test_base_side_from_edge_and_face_tangent(base, edge, tangent, answer):
    question = (
        f"<p>В правильной {base} пирамиде боковое ребро равно {edge}, "
        "а тангенс угла между боковой гранью и плоскостью основания равен "
        f'<span data-inline-latex="{tangent}"></span>. Найти сторону основания пирамиды.</p>'
    )
    model = read_question(question)
    assert model.answer == answer
    assert r"\tg" in render(model, {})


@pytest.mark.parametrize("case", CASES, ids=lambda c: c["task"])
def test_native_answer_geometric_equalities_and_immutable_input(case):
    ctx = deepcopy(case["context"])
    s = section(ctx, "answer")
    if s:
        s["html"] = "<p>999</p>"
    before = deepcopy(ctx)
    result = plan(case, ctx)
    assert ctx == before
    assert (
        PiParser(result.answer).parse().value
        == PiParser(saved_answer(case)).parse().value
    )
    verify(result, read(case))
    replay(ctx, result.transformations)
    assert plan(case, ctx).transformations == ()
    assert section(ctx, "source") == section(before, "source")
    if section(before, "condition")["asset_keys"]:
        assert section(ctx, "condition") == section(before, "condition")


@pytest.mark.parametrize("group", GROUPS)
@pytest.mark.parametrize("field", ["html", "primary", "assets"])
def test_complete_parent_pins_and_actual_profile_indices(group, field):
    c = next(c for c in CASES if c["task"] == group)
    args = arguments(group)
    overrides = {
        "html": {
            "parent_solution_html": args["parent_solution_html"]
            + "<p>Другой метод.</p>"
        },
        "primary": {"parent_asset_id": "foreign"},
        "assets": {"parent_solution_assets": ({"asset_key": "foreign"},)},
    }
    with pytest.raises(ContentPlanError):
        plan(c, **overrides[field])
    p = get_group_profile(group)
    h = get_handler(GROUPS[group]["rule"])
    assert (
        p.group_order_index == GROUPS[group]["order_index"]
        and p.source_group_id == GROUPS[group]["group_uuid"]
    )
    assert (
        h.strict_frozen_input
        and h.requires_frozen_manifest
        and h.verify_content_readback
    )


@pytest.mark.parametrize("group", GROUPS)
def test_unknown_instruction_fails_closed(group):
    c = next(c for c in CASES if c["task"] == group)
    ctx = deepcopy(c["context"])
    section(ctx, "condition")["html"] += "<p>Округлите до сотых.</p>"
    with pytest.raises(ContentPlanError):
        plan(c, ctx)


@pytest.mark.parametrize(
    "text",
    [
        "Во сколько раз увеличится объем пирамиды, если все ее ребра увеличить в 3 раза?",
        "Стороны основания правильной шестиугольной пирамиды равны 10, боковые ребра равны 8. Найдите площадь боковой поверхности этой пирамиды.",
        "Стороны основания правильной четырехугольной пирамиды равны 10, боковые ребра равны 5. Найдите площадь поверхности этой пирамиды.",
        "В правильной четырехугольной пирамиде высота равна 10, боковое ребро равно 10. Найдите ее объем.",
        "Найдите объем правильной треугольной пирамиды, стороны основания которой равны 0, а высота равна 3.",
        "Основанием пирамиды является прямоугольник со сторонами 3 и 4. Ее объем равен -16. Найдите высоту этой пирамиды.",
        "В правильной треугольной пирамиде SABC точка R — середина ребра BC, S — вершина. Известно, что AB=12, а SR=1. Найдите площадь боковой поверхности.",
        "Объем треугольной пирамиды равен 15. Плоскость проходит через сторону основания этой пирамиды и пересекает противоположное боковое ребро в точке, делящей его в отношении 0:2, считая от вершины пирамиды. Найдите больший из объемов пирамид, на которые плоскость разбивает исходную пирамиду.",
    ],
)
def test_nonphysical_conditions_fail_closed(text):
    with pytest.raises(ContentPlanError):
        read_question("<p>" + text + "</p>")


def test_dihedral_angle_of_square_pyramid_base_midpoints():
    model = read_question(
        "<p>В правильной четырёхугольной пирамиде SABCD высота SO равна 13, "
        "диагональ основания BD равна 8. Точки K и <i>М</i> — середины ребер CD и "
        "<i>ВС</i> соответственно. Найдите тангенс угла между плоскостью SMK "
        "и плоскостью основания <i>AВС</i>.</p>"
    )
    assert model.q["OH"] == 2
    assert model.answer * 2 == 13
