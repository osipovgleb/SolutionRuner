"""Native full solutions, every formula, immutable input and repeat preparation."""

from copy import deepcopy

import pytest
from bs4 import BeautifulSoup
from midpoint_source_cases import replay, section, solution_html
from plane_angle_equation_oracle import verify
from plane_angle_source_cases import CASES, plan, read


@pytest.mark.parametrize("case", CASES, ids=lambda c: c["task"])
def test_native_equations_and_idempotency(case):
    ctx = deepcopy(case["context"])
    result = plan(case, ctx)
    verify(solution_html(result), read(ctx))
    assert ctx == case["context"]
    plain = BeautifulSoup(solution_html(result), "html.parser").get_text()
    assert not any(x in plain for x in (r"\frac", r"\sqrt", "{,}"))
    replay(ctx, result.transformations)
    assert not plan(case, ctx).transformations
    for key in ("condition", "criteria", "source"):
        assert section(ctx, key) == section(case["context"], key)
    assert section(ctx, "answer")["asset_keys"] == []


def scaled_condition(raw, m, factor):
    import re

    import sympy as sp

    g = dict(m.given)
    if m.mode.startswith("cube_parallel"):
        raw = re.sub(
            r"(все ребра равны |Ребро куба ABCDA_1B_1C_1D_1 равно ).+?\.",
            lambda x: x[1] + sp.latex(g["a"] * factor) + ".",
            raw,
            count=1,
        )
        return re.sub(
            r"KB\s*=\s*.+?\.",
            lambda _: "KB=" + sp.latex(g["k"] * factor) + ".",
            raw,
            count=1,
        )
    if m.mode.startswith("triangle_prism_endpoint"):
        return re.sub(
            r"(все ребра которой равны ).+?\.",
            lambda x: x[1] + sp.latex(g["a"] * factor) + ".",
            raw,
            count=1,
        )
    labels = (
        (("AB", "a"), ("SC", "edge"))
        if "edge" in g
        else (("AB", "a"), ("AD", "b"), ("AA_1", "height"))
    )
    for label, key in labels:
        raw = re.sub(
            r"\b" + label + r"\s*=\s*.+?(?=,|\.)",
            lambda _, label=label, key=key: label + "=" + sp.latex(g[key] * factor),
            raw,
            count=1,
        )
    return raw


@pytest.mark.parametrize("case", CASES, ids=lambda c: c["task"])
@pytest.mark.parametrize("factor", ("3/2", "3"))
def test_changed_lengths_have_independent_geometry_and_expected_dimension(case, factor):
    import sympy as sp

    from solution_runner.pipelines.solids.spatial_distance_model import condition_text

    ctx = deepcopy(case["context"])
    original = read(ctx)
    factor = sp.Rational(factor)
    raw = condition_text(section(ctx, "condition")["html"], None)
    changed = scaled_condition(raw, original, factor)
    assert raw != changed
    section(ctx, "condition")["html"] = "<p>" + changed + "</p>"
    m = read(ctx)
    result = plan(case, ctx)
    verify(solution_html(result), m)
    assert (
        sp.simplify(
            m.answer
            - original.answer * factor ** (3 if m.mode.endswith("volume") else 0)
        )
        == 0
    )


@pytest.mark.parametrize("case", CASES, ids=lambda c: c["task"])
def test_extra_requirements_and_changed_parent_method_refuse(case):
    from solution_runner.pipelines.core.errors import ContentPlanError

    ctx = deepcopy(case["context"])
    section(ctx, "condition")["html"] += "<p>Найдите также объём.</p>"
    with pytest.raises(ContentPlanError):
        plan(case, ctx)
    with pytest.raises(ContentPlanError):
        plan(case, parent_solution_html="changed")


@pytest.mark.parametrize(
    "task,old,new",
    (
        ("509502", "KB = 3", "KB = 2"),
        ("509502", "KB = 3", "KB = 4"),
        ("509502", "2: 1", "3: 1"),
        ("509502", "параллельная прямой BD_1", "параллельная прямой B_1D_1"),
        ("514243", "большей из двух частей", "меньшей из двух частей"),
        ("507705", "SC = 6", "SC = 4"),
        ("507705", "середина ребра SC", "середина ребра SD"),
        ("512336", "1: 5", "2: 5"),
        ("512378", "середина ребра B_1C_1", "середина ребра A_1B_1"),
        ("513428", "все ребра которой равны 4", "все ребра которой равны -4"),
        ("513428", "плоскостью ABC", "плоскостью ABB_1"),
    ),
)
def test_false_claims_degeneracy_and_wrong_reference_face_refuse(task, old, new):
    from solution_runner.pipelines.core.errors import ContentPlanError
    from solution_runner.pipelines.solids.spatial_distance_model import condition_text

    case = next(c for c in CASES if c["task"] == task)
    ctx = deepcopy(case["context"])
    raw = condition_text(section(ctx, "condition")["html"], None)
    assert old in raw
    section(ctx, "condition")["html"] = "<p>" + raw.replace(old, new) + "</p>"
    with pytest.raises(ContentPlanError):
        plan(case, ctx)


@pytest.mark.parametrize("task", ("509586", "512336"))
def test_non_isosceles_transverse_sections_keep_projection_and_all_equations(task):
    from solution_runner.pipelines.solids.spatial_distance_model import condition_text

    case = next(c for c in CASES if c["task"] == task)
    ctx = deepcopy(case["context"])
    m = read(ctx)
    raw = condition_text(section(ctx, "condition")["html"], None)
    old = "AD = " + str(m.q["b"])
    assert old in raw
    section(ctx, "condition")["html"] = "<p>" + raw.replace(old, "AD = 7") + "</p>"
    result = plan(case, ctx)
    verify(solution_html(result), read(ctx))
    html = solution_html(result)
    assert "равнобедренной трапеции" not in html and "L — середина" not in html


def test_cube_parallel_cut_accepts_a_true_midpoint_claim():
    import sympy as sp

    from solution_runner.pipelines.core.errors import ContentPlanError

    case = next(case for case in CASES if case["task"] == "509502")
    ctx = deepcopy(case["context"])
    condition = section(ctx, "condition")
    raw = (
        "В кубе ABCDA_1B_1C_1D_1 все ребра равны 3. На ребре BB_1 отмечена точка K так, что KB = 2. "
        "Через точки K и C_1 проведена плоскость α, параллельная прямой BD_1. "
        "Докажите, что плоскость α проходит через середину ребра A_1B_1. "
        "Найдите угол наклона плоскости α к плоскости грани BB_1C_1C."
    )
    condition["html"] = f"<p>{raw}</p>"
    assert read(ctx).answer == sp.atan(sp.sqrt(10) / 2)
    result = plan(case, ctx)
    assert "P — середина ребра" in solution_html(result)
    wrong_claim = raw.replace("равны 3", "равны 4").replace("KB = 2", "KB = 3")
    condition["html"] = f"<p>{wrong_claim}</p>"
    with pytest.raises(ContentPlanError, match="claimed top-edge ratio"):
        read(ctx)


def test_transverse_incidence_can_ask_for_the_angle_to_the_first_face():
    import sympy as sp

    case = next(case for case in CASES if case["task"] == "509586")
    ctx = deepcopy(case["context"])
    section(ctx, "condition")["html"] = (
        "<p>На ребре AA_1 прямоугольного параллелепипеда ABCDA_1B_1C_1D_1 взята точка E "
        "так, что A_1E: EA = 2: 3, на ребре BB_1 — точка F так, что B_1F: FB = 1: 4, "
        "а точка T — середина ребра B_1C_1. Известно, что AB = 6, AD = 4, AA_1 = 10. "
        "Докажите, что плоскость EFT проходит через вершину D_1. "
        "Найдите угол между плоскостью EFT и плоскостью AA_1B_1.</p>"
    )
    assert read(ctx).answer == sp.atan(sp.sqrt(10) / 3)
    old = ctx["normalized_content"]["assets"][0]
    source = "c50a79db-0056-4ed1-ace9-d02a8dab9b86"
    for section_data in ctx["normalized_content"]["sections"]:
        section_data["html"] = section_data["html"].replace(old["asset_id"], source)
    old.update(asset_id=source, url="/assets/" + source)
    result = plan(case, ctx)
    html = solution_html(result)
    assert source in html
    assert "на EF — линию пересечения" in html
    assert "D₁ лежит в плоскости EFT" in html
    assert verify(html, read(ctx)) == sp.atan(sp.sqrt(10) / 3)


@pytest.mark.parametrize(
    "claim,measurements,angle,proof_phrase",
    (
        (
            "Докажите, что прямые AS и BD перпендикулярны.",
            "AB = 4, SC = 7",
            82,
            "AS на плоскость основания",
        ),
        (
            "Докажите, что ребро SD делится плоскостью MKB в отношении 1: 2, считая от вершины S.",
            "AB = 8, SC = 10",
            34,
            "теорему Менелая",
        ),
    ),
)
def test_pyramid_midpoint_angle_supports_alternative_claims(
    claim, measurements, angle, proof_phrase
):
    import sympy as sp

    case = next(case for case in CASES if case["task"] == "507705")
    ctx = deepcopy(case["context"])
    section(ctx, "condition")["html"] = (
        "<p>В правильной четырехугольной пирамиде SABCD точка S — вершина. "
        "Точка M — середина ребра SA, точка K — середина ребра SC. "
        f"{claim} Найдите угол между плоскостями BMK и ABC, если {measurements}.</p>"
    )
    expected = sp.atan(sp.sqrt(angle) / 8)
    m = read(ctx)
    assert m.answer == expected
    html = solution_html(plan(case, ctx))
    assert proof_phrase in html
    assert verify(html, m) == expected
