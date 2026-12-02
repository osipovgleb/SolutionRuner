"""Independently verify distance geometry, each proof equality and native figures."""

import itertools
import re
from copy import deepcopy

import pytest
import sympy as sp
from bs4 import BeautifulSoup
from midpoint_source_cases import replay, section, solution_html
from spatial_distance_cases import CASES, GROUPS, plan, read

from solution_runner.pipelines.core.errors import ContentPlanError
from solution_runner.pipelines.core.group_profiles import get_group_profile
from solution_runner.pipelines.core.handler_registry import get_handler
from solution_runner.pipelines.equations.trig_parser import TrigonometricParser
from solution_runner.pipelines.solids.box_coordinates import VERTICES
from solution_runner.pipelines.solids.spatial_distance_model import read_question

EXPECTED = (
    sp.sqrt(15) / 5,
    sp.sqrt(5) / 5,
    2 * sp.sqrt(5) / 5,
    12,
    sp.Rational(60, 13),
    sp.Rational(120, 17),
)


def geometry(m):
    if m.mode == "pyramid_skew_midpoint":
        a, h = m.q["a"], m.q["H"]
        points = {
            "A": sp.Matrix([-a / 2, -a / 2, 0]),
            "B": sp.Matrix([a / 2, -a / 2, 0]),
            "C": sp.Matrix([a / 2, a / 2, 0]),
            "D": sp.Matrix([-a / 2, a / 2, 0]),
            "S": sp.Matrix([0, 0, h]),
            "H": sp.zeros(3, 1),
            "N": sp.Matrix([0, -a / 2, 0]),
            "M": sp.Matrix([0, a / 2, 0]),
        }
        points["T"] = (points["S"] + points["M"]) / 2
        u, v = points["T"] - points["N"], points["C"] - points["S"]
        distance = abs((points["S"] - points["N"]).dot(u.cross(v))) / u.cross(v).norm()
        p, q, r = points["T"], points["S"], points["C"]
        normal = (points["C"] - points["S"]).cross(points["D"] - points["S"])
        assert sp.simplify(u.cross(normal).norm()) == 0
    else:
        points = {
            n: sp.Matrix([sp.sqrt(s) * x for s, x in zip(m.squares, p, strict=True)])
            for n, p in VERTICES.items()
        }
        p, q, r = (points[n] for n in m.names)
        distance = (p - q).cross(r - q).norm() / (r - q).norm()
        assert distance < (p - q).norm()
    direction = r - q
    points["E"] = q + (p - q).dot(direction) / direction.dot(direction) * direction
    assert sp.simplify((p - points["E"]).dot(direction)) == 0
    return points, sp.simplify(distance)


def verify(html, m):
    points, independent = geometry(m)
    substitutions = {
        a + b: sp.simplify((p - q).norm())
        for a, p in points.items()
        for b, q in points.items()
        if a != b
    }
    for span in BeautifulSoup(html, "html.parser").select("[data-inline-latex]"):
        formula = span["data-inline-latex"]
        for name, number in sorted(substitutions.items(), key=lambda x: -len(x[0])):
            formula = re.sub(
                r"(?<![A-Za-z_])" + re.escape(name) + r"(?![A-Za-z_])",
                lambda _, v=number: "(" + sp.latex(v) + ")",
                formula,
            )
        values = [TrigonometricParser(p).parse().value for p in formula.split("=")]
        assert len(values) > 1, formula
        assert all(sp.simplify(v - values[0]) == 0 for v in values), formula
    return independent


@pytest.mark.parametrize(
    "case,expected", tuple(zip(CASES, EXPECTED)), ids=[c["task"] for c in CASES]
)
def test_native_proofs_geometry_replay_and_exact_roles(case, expected):
    original = deepcopy(case["context"])
    m = read(original)
    result = plan(case)
    assert sp.simplify(m.answer - expected) == 0
    html = solution_html(result)
    assert verify(html, m) == expected
    soup = BeautifulSoup(html, "html.parser")
    assert len(soup.select('ol[data-layout="source-subparts"] > li')) == 2
    assert [
        (i["data-asset-key"], i["data-asset-id"]) for i in soup.find_all("img")
    ] == [
        (a["asset_key"], a["asset_id"])
        for a in original["normalized_content"]["assets"]
    ]
    assert not get_handler(GROUPS[case["group"]]["rule"]).diagram_specs(original)
    replay(original, result.transformations)
    assert not plan(case, original).transformations
    for key in ("condition", "source", "criteria"):
        assert section(original, key) == section(case["context"], key)
    assert (
        original["normalized_content"]["assets"]
        == case["context"]["normalized_content"]["assets"]
    )


@pytest.mark.parametrize("case", CASES, ids=lambda c: c["task"])
@pytest.mark.parametrize("suffix", (" Найдите также объём.", " Уберите пункт а)."))
def test_extra_unread_request_refused(case, suffix):
    ctx = deepcopy(case["context"])
    section(ctx, "condition")["html"] += "<p>" + suffix + "</p>"
    with pytest.raises(ContentPlanError):
        plan(case, ctx)


@pytest.mark.parametrize("value", ("1", "2", "4", "0", "-3"))
def test_false_midpoint_or_impossible_pyramid_is_refused(value):
    ctx = deepcopy(CASES[0]["context"])
    sec = section(ctx, "condition")
    sec["html"] = (
        sec["html"]
        .replace("равна\u202f3.", "равна\u202f" + value + ".")
        .replace("равна\u202f3", "равна\u202f" + value)
    )
    # The actual source uses a narrow nonbreaking separator.
    assert sec["html"] != section(CASES[0]["context"], "condition")["html"]
    with pytest.raises((ContentPlanError, ValueError)):
        plan(CASES[0], ctx)


@pytest.mark.parametrize(
    "scale", (sp.Rational(1, 3), sp.Rational(7, 2), sp.Integer(11))
)
def test_scaled_pyramid_proof_and_distance(scale):
    ctx = deepcopy(CASES[2]["context"])
    sec = section(ctx, "condition")
    text = f"В правильной четырехугольной пирамиде SABCD сторона основания AB = {sp.latex(4 * scale)}, а боковое ребро SA={sp.latex(2 * sp.sqrt(5) * scale)}. Точки M и N — середины ребер CD и AB соответственно. Точка N — вершина пирамиды NSCD, NT — ее высота. Докажите, что точка T делит SM пополам. Найдите расстояние между прямыми NT и SC."
    for formula in (sp.latex(4 * scale), sp.latex(2 * sp.sqrt(5) * scale)):
        text = text.replace(
            formula, '<span data-inline-latex="' + formula + '"></span>', 1
        )
    sec["html"] = "<p>" + text + "</p>"
    m = read(ctx)
    result = plan(CASES[2], ctx)
    assert (
        sp.simplify(verify(solution_html(result), m) - scale * 2 * sp.sqrt(5) / 5) == 0
    )
    assert not get_handler(GROUPS["514520"]["rule"]).diagram_specs(ctx)


@pytest.mark.parametrize("a,c,h", tuple(itertools.product((2, 5), (3, 7), (4, 12))))
def test_box_altitude_independent_of_vertex_orientation(a, c, h):
    for p, q, r in (("A_1", "D_1", "B"), ("D_1", "A_1", "C"), ("B", "A", "C_1")):
        # The third orientation is a reflected edge/face right triangle.
        html = f"<p>Длины ребер AB, AD и AA_1 прямоугольного параллелепипеда ABCDA_1B_1C_1D_1 равны соответственно {a}, {c} и {h}. Докажите, что расстояние от вершины {q} до прямой {p + r} больше, чем расстояние от вершины {p} до прямой {q + r}. Найдите расстояние от вершины {p} до прямой {q + r}.</p>"
        m = read_question(html)
        _, independent = geometry(m)
        assert sp.simplify(independent - m.answer) == 0


@pytest.mark.parametrize("case", CASES, ids=lambda c: c["task"])
def test_missing_solution_assets_restore_only_exact_compatible_sources(case):
    ctx = deepcopy(case["context"])
    for sec in ctx["normalized_content"]["sections"]:
        soup = BeautifulSoup(sec["html"], "html.parser")
        for image in soup.find_all("img"):
            image.decompose()
        sec["html"], sec["asset_keys"] = str(soup), []
    ctx["normalized_content"]["assets"] = []
    result = plan(case, ctx)
    replay(ctx, result.transformations)
    assert [
        (a["asset_key"], a["asset_id"]) for a in ctx["normalized_content"]["assets"]
    ] == [
        (a["asset_key"], a["asset_id"])
        for a in case["context"]["normalized_content"]["assets"]
    ]
    assert not plan(case, ctx).transformations


@pytest.mark.parametrize("key", GROUPS)
def test_explicit_profiles_use_same_spatial_distance_runtime(key):
    profile = get_group_profile(key)
    handler = get_handler(profile.content_rule_key)
    assert (
        profile.category_key == "15" and profile.content_rule_key == GROUPS[key]["rule"]
    )
    assert (
        handler.resolve().__module__
        == "solution_runner.pipelines.solids.distance_parent"
    )


@pytest.mark.parametrize(
    ("givens", "expected"),
    [
        ("все рёбра равны 1", sp.sqrt(3) / 2),
        (r", все рёбра которой равны \sqrt{3}", sp.Rational(3, 2)),
    ],
)
def test_prism_skew_distance_equals_distance_to_vertical_face(givens, expected):
    model = read_question(
        "<p>В правильной треугольной призме ABCA_1B_1C_1 "
        f"{givens}. Докажите, что расстояние между прямыми AA_1 и BC_1 равно расстоянию "
        "между прямой AA_1 и плоскостью BCC_1. Найдите это расстояние.</p>"
    )
    assert model.answer == expected


@pytest.mark.parametrize(("edge_square", "half_square"), [(17, 5), (19, 6), (19, 5)])
def test_symmetric_tetrahedron_distance_between_opposite_edges(
    edge_square, half_square
):
    model = read_question(
        rf"<p>Дана пирамида SABC, в которой SC=SB=AB=AC=\sqrt{{{edge_square}}}, "
        rf"SA=BC=2\sqrt{{{half_square}}}. Докажите, что ребро SA перпендикулярно ребру BC. "
        "Найдите расстояние между ребрами BC и SA.</p>"
    )
    assert model.answer == sp.sqrt(edge_square - 2 * half_square)


def test_right_triangular_prism_face_distance_and_claim():
    question = (
        "Расстояние между боковыми рёбрами AA_1 и BB_1 прямой треугольной призмы "
        "ABCA_1B_1C_1 равно 3, а расстояние между боковыми рёбрами AA_1 и CC_1 равно 5. "
        "Двугранный угол призмы при ребре AA_1 равен 60°. "
        "Докажите, что расстояние между боковыми рёбрами BB_1 и CC_1 равно {}. "
        "Найдите расстояние от прямой AA_1 до плоскости BC_1C."
    )
    model = read_question("<p>" + question.format(r"\sqrt{19}") + "</p>")
    assert sp.simplify(model.answer - 15 * sp.sqrt(3) / (2 * sp.sqrt(19))) == 0
    with pytest.raises(ContentPlanError):
        read_question("<p>" + question.format(8) + "</p>")


def test_cube_face_diagonal_distance_for_different_edge():
    model = read_question(
        "<p>В кубе ABCDA_1B_1C_1D_1 все рёбра равны 3. Докажите, что угол между "
        "прямыми AC и BC_1 равен 60°. Найдите расстояние между прямыми AC и BC_1.</p>"
    )
    direction_a, direction_b = sp.Matrix((-3, 3, 0)), sp.Matrix((0, 3, 3))
    normal = direction_a.cross(direction_b)
    assert model.answer == abs(normal.dot(sp.Matrix((3, 0, 0)))) / normal.norm()


def test_right_prism_perpendicular_skew_distance_uses_given_legs():
    model = read_question(
        "<p>Основанием прямой треугольной призмы ABCA_1B_1C_1 является прямоугольный "
        "треугольник ABC с прямым углом C. Грань ACC_1A_1 является квадратом. "
        "Докажите, что прямые CA_1 и AB_1 перпендикулярны. Найдите расстояние между "
        "прямыми CA_1 и AB_1, если AC = 2, BC = 3.</p>"
    )
    direction_a, direction_b = sp.Matrix((0, 2, 2)), sp.Matrix((3, -2, 2))
    normal = direction_a.cross(direction_b)
    assert direction_a.dot(direction_b) == 0
    assert model.answer == abs(normal.dot(sp.Matrix((0, 2, 0)))) / normal.norm()


def test_regular_tetrahedron_distance_through_edge_midpoint():
    model = read_question(
        r"<p>Дан правильный тетраэдр MABC с ребром 2. Докажите, что CM\perp AB. "
        "Найдите расстояние между прямыми AL и MO, где L — середина ребра MC, O — центр грани ABC.</p>"
    )
    direction_a = sp.Matrix((1, 2 * sp.sqrt(3) / 3, sp.sqrt(6) / 3))
    direction_b = sp.Matrix((0, 0, 1))
    normal = direction_a.cross(direction_b)
    displacement = sp.Matrix((1, sp.sqrt(3) / 3, 0))
    assert model.answer == abs(normal.dot(displacement)) / normal.norm()


def test_regular_prism_distance_between_midpoint_line_and_face_diagonal():
    model = read_question(
        "<p>В правильной треугольной призме ABCA_1B_1C_1 все рёбра равны 4. "
        "Точка M — середина ребра AA_1. Докажите, что прямые MB и B_1C перпендикулярны. "
        "Найдите расстояние между прямыми MB и B_1C.</p>"
    )
    direction_a, direction_b = sp.Matrix((-4, 0, 2)), sp.Matrix((2, -2 * sp.sqrt(3), 4))
    normal = direction_a.cross(direction_b)
    displacement = sp.Matrix((-2, 2 * sp.sqrt(3), 0))
    assert direction_a.dot(direction_b) == 0
    assert model.answer == abs(normal.dot(displacement)) / normal.norm()


def test_cube_extended_skew_distance_scales_by_edge():
    model = read_question(
        "<p>В кубе ABCDA_1B_1C_1D_1 рёбра равны 3. На продолжении отрезка A_1C_1 за точку C_1 "
        "отмечена точка M так, что A_1C_1 = C_1M, а на продолжении отрезка B_1C за точку C "
        "отмечена точка N так, что B_1C = CN. Докажите, что MN = MB_1. "
        "Найдите расстояние между прямыми B_1C_1 и MN.</p>"
    )
    direction_a, direction_b = sp.Matrix((-3, 0, 0)), sp.Matrix((0, -3, -6))
    normal = direction_a.cross(direction_b)
    displacement = sp.Matrix((-6, 3, 0))
    assert model.answer == abs(normal.dot(displacement)) / normal.norm()


def test_square_pyramid_centroid_claim_requires_equilateral_section():
    question = (
        "В правильной четырёхугольной пирамиде PABCD сторона основания ABCD равна 12, боковое ребро PA ― {}. "
        "Через вершину A проведена плоскость α, перпендикулярная прямой PC и пересекающая ребро PC в точке K. "
        "Докажите, что плоскость α делит высоту PH пирамиды PABCD в отношении 2:1, считая от вершины P. "
        "Найдите расстояние между прямыми PH и BK."
    )
    model = read_question("<p>" + question.format(r"12\sqrt{2}") + "</p>")
    assert model.answer == 12 / sp.sqrt(10)
    with pytest.raises(ContentPlanError, match="equilateral"):
        read_question("<p>" + question.format(13) + "</p>")


@pytest.mark.parametrize(
    ("raw", "answer"),
    [
        (
            (
                "Дан куб ABCDA_1B_1C_1D_1 с ребром 3. Докажите, что плоскости "
                "A_1BD и B_1D_1C параллельны. Найдите расстояние между плоскостями A_1BD и B_1D_1C."
            ),
            sp.sqrt(3),
        ),
        (
            (
                "B прямоугольном параллелепипеде ABCDA_1B_1C_1D_1AB = 4, AA_1 = 4, AD = 2. "
                "Докажите, что прямые A_1B и B_1D перпендикулярны. "
                "Найдите расстояние между прямыми A_1B и B_1D."
            ),
            2 * sp.sqrt(2) / 3,
        ),
    ],
)
def test_cube_parallel_planes_and_box_perpendicular_lines(raw, answer):
    from solution_runner.pipelines.solids.spatial_plane_model import read

    assert read(raw).answer == answer


def test_box_distance_rejects_non_square_face():
    from solution_runner.pipelines.solids.spatial_plane_model import read

    with pytest.raises(ContentPlanError, match="square"):
        read(
            "B прямоугольном параллелепипеде ABCDA_1B_1C_1D_1AB = 4, AA_1 = 5, AD = 2. "
            "Докажите, что прямые A_1B и B_1D перпендикулярны. "
            "Найдите расстояние между прямыми A_1B и B_1D."
        )


def test_cube_face_centres_distance_reads_second_subscript():
    from solution_runner.pipelines.solids.spatial_distance_model import condition_text
    from solution_runner.pipelines.solids.spatial_plane_model import read

    centre = '<var data-math-identifier="O">O</var><sub>2</sub>'
    html = (
        "<p>В кубе ABCDA_1B_1C_1D_1 точка O_1 — центр квадрата ABCD, "
        f"точка {centre} — центр квадрата CC_1D_1D.</p>"
        f"<p>Докажите, что прямые A_1O_1 и B_1{centre} скрещиваются. "
        f"Найдите расстояние между прямыми A_1O_1 и B_1{centre}, если ребро куба равно 3.</p>"
    )
    result = read(condition_text(html, None))
    assert result.answer == sp.sqrt(3)
    with pytest.raises(ContentPlanError, match="subscript"):
        condition_text(html.replace('identifier="O">O', 'identifier="A">A'), None)


@pytest.mark.parametrize(
    ("a", "edge", "tail", "requested", "expected"),
    [
        (4, 8, 3, "AB в отношении 1: 3, считая от вершины A", sp.sqrt(210) / 15),
        (8, 10, 7, "SB в отношении 1: 7, считая от вершины S", sp.sqrt(357) / 21),
    ],
)
def test_square_pyramid_parallel_face_section_geometry(
    a, edge, tail, requested, expected
):
    from solution_runner.pipelines.solids.spatial_plane_model import read
    from solution_runner.pipelines.solids.square_pyramid_parallel_svg import geometry

    question = (
        f"B правильной четырехугольной пирамиде SABCD сторона основания AB равна {a}, "
        f"а боковое ребро SA = {edge}. На ребрах CD и SC отмечены точки N и K соответственно, "
        rf"причем DN\colon NC=SK\colon KC=1\colon {tail}. "
        "Плоскость α содержит прямую KN и параллельна прямой BC. "
        f"Докажите, что плоскость α делит ребро {requested}. "
        "Найдите расстояние между прямыми SA и KN."
    )
    model = read(question)
    p = geometry(model)
    assert model.answer == expected
    assert (p["N"] - p["D"]).norm() / (p["C"] - p["N"]).norm() == sp.Rational(1, tail)
    assert (p["K"] - p["S"]).norm() / (p["C"] - p["K"]).norm() == sp.Rational(1, tail)
    assert (p["SP"] if "SP" in p else p["S"] - p["P"]).dot(p["H"] - p["T"]) == 0
    assert sp.simplify((p["H"] - p["T"]).norm() / (tail + 1)) == expected
    with pytest.raises(ContentPlanError, match="ratio"):
        read(question.replace("в отношении 1:", "в отношении 2:"))


@pytest.mark.parametrize(
    ("question", "expected_first", "expected_distance"),
    [
        (
            (
                "B правильном тетраэдре ABCD точка K — середина ребра AB, точка E лежит на ребре CD "
                "и EC: ED = 1: 2. Найдите угол между прямыми BC и KE. "
                "Найдите расстояние между прямыми BC и KE, если ребро тетраэдра равно 3."
            ),
            sp.acos(7 * sp.sqrt(19) / 38),
            sp.sqrt(6) / 3,
        ),
        (
            (
                "B правильном тетраэдре MNPQ через биссектрисы NA и QB граней MNP и QNP "
                "проведены параллельные плоскости. Найдите отношение суммы объемов отсекаемых "
                "от MNPQ тетраэдров к объему MNPQ Найдите расстояние между NA и QB, "
                "если ребро тетраэдра равно 3."
            ),
            sp.Rational(11, 24),
            3 * sp.sqrt(70) / 35,
        ),
    ],
)
def test_two_part_tetrahedron_distance(question, expected_first, expected_distance):
    result = read_question(f"<p>{question}</p>")
    assert result.q["first_answer"] == expected_first
    assert result.answer == expected_distance


def test_extended_prism_distance_uses_both_dimensions():
    from solution_runner.pipelines.solids.additional_skew_distance import read

    question = (
        "B основании правильной треугольной призмы ABCA_1B_1C_1 лежит треугольник ABC. "
        "На прямой AA_1 отмечена точка D так, что A_1 — середина AD. "
        "На прямой B_1C_1 отмечена точка E так, что C_1 — середина B_1E. "
        "Докажите, что прямые A_1B_1 и DE перпендикулярны. "
        "Найдите расстояние между прямыми AB и DE, если AB = 3, а AA_1 = 2."
    )
    assert read(question).answer == 12 * sp.sqrt(93) / 31


def test_tetrahedron_claimed_angle_requires_compatible_vertical_edge():
    from solution_runner.pipelines.solids.additional_skew_distance import read

    question = (
        "Основанием пирамиды ABCD является равносторонний треугольник ABC, "
        "длина стороны которого равна 4. Боковое ребро CD перпендикулярно плоскости "
        r"основания и имеет длину \sqrt{2}. Пусть M — середина ребра BC, а N — середина ребра AB. "
        "Докажите, что угол между прямыми DM и CN равен 45°. Найдите расстояние между прямыми DM и CN."
    )
    assert read(question).answer == sp.sqrt(6) / 3
    with pytest.raises(ContentPlanError, match="angle"):
        read(question.replace("45°", "30°"))


def test_spatial_prism_subscript_can_follow_no_break_wrapper():
    from solution_runner.pipelines.solids.spatial_distance_model import condition_text

    html = (
        '<p><nobr><var data-math-identifier="AB">AB</var> и '
        '<var data-math-identifier="B">B</var></nobr><sub>1</sub>'
        '<var data-math-identifier="C">C</var><sub>1</sub></p>'
    )
    assert condition_text(html, None) == "AB и B_1C_1"


def test_equal_cosines_bisector_distance_checks_nondegenerate_projection():
    from solution_runner.pipelines.solids.spatial_dihedral_and_bisector import read

    question = (
        r"Дан правильный треугольник ABC. Точка D лежит вне плоскости ABC, "
        r"\cos \angle BAD=\cos \angle DAC=0{,}3. "
        "Докажите, что прямые AD и BC перпендикулярны. "
        "Найдите расстояние между прямыми AD и BC, если AC = 6."
    )
    assert read(question).answer == 3 * sp.sqrt(66) / 5
    with pytest.raises(ContentPlanError):
        read(question.replace("0{,}3", "0{,}9"))


def test_perpendicular_prism_section_distance_uses_both_legs():
    from solution_runner.pipelines.solids.prism_distance_sections import read

    question = (
        "B основании прямой призмы ABCA_1B_1C_1 лежит прямоугольный треугольник ABC с прямым углом C. "
        "Точка M — середина ребра B_1C_1, точка N лежит на ребре AC, причем AN: NC = 15: 1. "
        "Катет AC в четыре раза больше бокового ребра AA_1 призмы. "
        "Докажите, что прямая MN перпендикулярна прямой CA_1. "
        "Найдите расстояние между прямыми MN и CA_1, если AC = 16, BC=2."
    )
    assert read(question).answer == sp.sqrt(306) / 306
    with pytest.raises(ContentPlanError, match="fraction"):
        read(question.replace("15: 1", "14: 1"))


def test_parallel_prism_sections_require_midpoint_on_vertical_edge():
    from solution_runner.pipelines.solids.prism_distance_sections import read

    question = (
        "B правильной четырехугольной призме ABCDA_1B_1C_1D_1 с ребрами "
        "AB = BC = 6, AA_1 = 12 точки M и K — середины AB и BC соответственно, "
        "точка N лежит на ребре BB_1, причем BN = 6. Через точку D провели "
        "плоскость α параллельно плоскости KMN. Докажите, что плоскость α проходит "
        "через точки A_1 и C_1. Найдите расстояние между плоскостями KMN и α."
    )
    assert read(question).answer == 6
    with pytest.raises(ContentPlanError, match="midpoint"):
        read(question.replace("BN = 6", "BN = 5"))


def test_hexagonal_prism_distance_scales_with_the_edge():
    from solution_runner.pipelines.solids.spatial_skew_sections import read

    question = (
        "B правильной шестиугольной призме ABCDEFA_1B_1C_1D_1E_1F_1 все ребра равны 2. "
        "Докажите, что точки F и C равноудалены от плоскости BED_1. "
        "Найдите расстояние между прямыми ED_1 и FE_1."
    )
    assert read(question).answer == 2 * sp.sqrt(21) / 7


def test_pyramid_perpendicular_section_checks_the_rectangular_diagonal():
    from solution_runner.pipelines.solids.spatial_skew_sections import read

    question = (
        "Основанием пирамиды SABCD является прямоугольник ABCD со сторонами AB = 15 и BC = 25. "
        r"Боковые ребра пирамиды равны 5\sqrt{17}. "
        "На ребрах AD и BC отмечены соответственно точки K и N так, что AK = CN = 8. "
        "Через точки K и N проведена плоскость α, перпендикулярная ребру SB. "
        "Докажите, что плоскость α проходит через точку M — середину ребра SB. "
        "Найдите расстояние между прямыми SD и KM."
    )
    assert read(question).answer == 5 * sp.sqrt(17) / 2
    for invalid in (
        question.replace("CN = 8", "CN = 9"),
        question.replace(r"5\sqrt{17}", "21"),
    ):
        with pytest.raises(ContentPlanError):
            read(invalid)


def test_isosceles_prism_uses_complement_when_reference_plane_is_vertical():
    from solution_runner.pipelines.solids.spatial_dihedral_and_bisector import read

    question = (
        "B основании прямой призмы ABCA_1B_1C_1 лежит равнобедренный треугольник ABC в котором "
        r"AB = BC и AC = 16. На ребре BB_1 выбрана точка F так, что BF\colon B_1F=3\colon 5. "
        "Угол между плоскостями AA_1C и AFC равен 60°. "
        "Докажите, что расстояние между прямыми AB и A_1C_1 равно боковому ребру призмы. "
        "Найдите расстояние между прямыми AB и A_1C_1, если FC = 10."
    )
    assert read(question).answer == 8


def test_vertex_to_box_plane_distance_supports_unequal_base_edges():
    from solution_runner.pipelines.solids.additional_skew_distance import read

    question = (
        "Точка M — середина ребра BC параллелепипеда ABCDA_1B_1C_1D_1. "
        "Докажите, что плоскость AMB_1 параллельна прямой A_1C. "
        "Найдите расстояние между прямой A_1C и плоскостью AMB_1, если "
        "параллелепипед прямоугольный, AB = 3, AD = 8 и AA_1 = 4."
    )
    assert read(question).answer == sp.Rational(12, 5) * 4 / sp.sqrt(
        sp.Rational(144, 25) + 16
    )


def test_perpendicular_prism_converse_uses_the_same_distance_geometry():
    from solution_runner.pipelines.solids.spatial_plane_model import read

    question = (
        "Основанием прямой треугольной призмы ABCA_1B_1C_1 является прямоугольный треугольник ABC с прямым углом C. "
        "Прямые CA_1 и AB_1 перпендикулярны. Докажите, что AA_1 = AC. "
        "Найдите расстояние между прямыми CA_1 и AB_1, если AC = 4 и BC = 2."
    )
    assert read(question).answer == 2 * sp.sqrt(2) / 3


def test_regular_pyramid_requires_the_given_midpoint_to_be_the_altitude_foot():
    from solution_runner.pipelines.solids.additional_skew_distance import read

    question = (
        r"B правильной треугольной пирамиде SABC боковое ребро равно 9, а высота пирамиды SO равна 3\sqrt{5}, "
        "точки M и T — середины отрезков BC и SM соответственно. "
        "Докажите, что AT — высота пирамиды, проведенная к грани SBC. "
        "Найдите расстояние между прямыми AT и SB."
    )
    assert read(question).answer == 3 * sp.sqrt(2) / 2
    with pytest.raises(ContentPlanError, match="altitude"):
        read(question.replace(r"3\sqrt{5}", "6"))


def test_square_pyramid_height_division_scales_the_drawn_perpendicular():
    from solution_runner.pipelines.solids.square_pyramid_height_section import (
        geometry,
        read,
    )

    question = (
        "На высоте SO правильной четырехугольной пирамиды SABCD взяли точку M так, что SM: MO = 2: 3. "
        "Через точку M параллельно грани ADS провели плоскость α. Докажите, что расстояние от прямой BC "
        "до плоскости α относится к расстоянию между прямыми BC и AS как 4: 5. "
        "Найдите расстояние от прямой BC до плоскости α, если все ребра пирамиды равны 10."
    )
    m = read(question)
    p = geometry(m)
    assert (p["M"] - p["S"]).norm() / (p["O"] - p["M"]).norm() == sp.Rational(2, 3)
    assert (p["M"] - p["N"]).cross(p["S"] - p["P"]).norm() == 0
    assert (p["L"] - p["K"]).norm() == m.answer == 8 * sp.sqrt(6) / 3
    with pytest.raises(ContentPlanError, match="ratio"):
        read(question.replace("как 4: 5", "как 3: 5"))


def test_rhombus_pyramid_checks_the_claimed_perpendicular_against_all_lengths():
    from solution_runner.pipelines.solids.pyramid_section_skew_distances import read

    question = (
        "Дана четырехугольная пирамида SABCD, в основании которой лежит ромб ABCD со стороной 2. "
        r"Известно, что SA=SC=2\sqrt{2}, SB=4 и AC=2. "
        "Докажите, что ребро SD перпендикулярно плоскости основания пирамиды SABCD. "
        "Найдите расстояние между прямыми AC и SB."
    )
    assert read(question).answer == sp.sqrt(3) / 2
    with pytest.raises(ContentPlanError, match="perpendicular"):
        read(question.replace("SB=4", "SB=3"))


def test_pyramid_midpoint_section_preserves_the_cut_ratio():
    from solution_runner.pipelines.solids.pyramid_section_skew_distances import read

    question = (
        "B правильной четырехугольной пирамиде SABCD с вершиной S точки M и N середины ребер SC и AD соответственно. "
        "Плоскость α проходит через прямую BM параллельно SN. Докажите, что плоскость α делит ребро CD "
        "в отношении 1: 2. Найдите расстояние от прямой SN до плоскости α, "
        "если сторона основания пирамиды равна 3, а боковое ребро равно 6."
    )
    assert read(question).answer == 6 * sp.sqrt(14) / sp.sqrt(191)
    with pytest.raises(ContentPlanError, match="ratio"):
        read(question.replace("1: 2", "1: 3"))


def test_axial_hexagon_distance_uses_both_dimensions():
    from solution_runner.pipelines.solids.axial_and_oblique_prism_distances import read

    question = (
        "Диагонали BE и DF основания ABCDEF правильной шестиугольной призмы ABCDEFA_1B_1C_1D_1E_1F_1 "
        "пересекаются в точке P, а диагонали FE_1 и EF_1 боковой грани EFF_1E_1 пересекаются в точке Q. "
        "Докажите, что прямая QP параллельна плоскости CB_1E_1. Найдите расстояние между прямой QP "
        "и плоскостью CB_1E_1, если сторона основания призмы ABCDEFA_1B_1C_1D_1E_1F_1 равна "
        r"2\sqrt{3}, а ее высота равна 4."
    )
    assert read(question).answer == sp.Rational(12, 5)
    assert (
        read(question.replace("высота равна 4", "высота равна 3")).answer
        == 3 * sp.sqrt(2) / 2
    )


def test_oblique_prism_uses_the_vertical_diagonal_to_determine_height():
    from solution_runner.pipelines.solids.axial_and_oblique_prism_distances import read

    question = (
        "Основанием треугольной призмы ABC_1B_1C_1 является правильный треугольник ABC со стороной 2, "
        r"а боковое ребро равно 2\sqrt{2}. Диагональ боковой грани A_1B перпендикулярна плоскости основания. "
        "Точка M — середина стороны BC. Докажите, что прямые AM и A_1C перпендикулярны. "
        "Найдите расстояние между прямыми A_1C и BC_1."
    )
    assert read(question).answer == 2 * sp.sqrt(5) / 5
    with pytest.raises(ContentPlanError):
        read(question.replace(r"2\sqrt{2}", "1"))


def test_cylinder_midheight_distance_checks_the_claimed_volume_bound():
    from solution_runner.pipelines.solids.cylinder_midheight_distance import read

    question = (
        "Дан цилиндр с центрами нижнего и верхнего оснований O_1 и O_2 соответственно. "
        r"Объем цилиндра, равен 8\pi\sqrt{6}. На окружности нижнего основания выбраны точки A и B, "
        "а на боковой поверхности выбрана, точка C, равноудаленная от оснований. "
        r"Докажите, что объем тетраэдра O_1ABC не превосходит \frac{4}{\sqrt{6}}. "
        "Найдите расстояние между прямыми AO_1 и CO_2, если отрезки BO_2 и CO_1 пересекаются, "
        r"\angle AO_1B=120° и \angle O_2CA=90°."
    )
    m = read(question)
    assert m.q["r"] == 2 and m.answer == 2 * sp.sqrt(2)
    with pytest.raises(ContentPlanError, match="bound"):
        read(question.replace(r"\frac{4}{\sqrt{6}}", "1"))


def test_pyramid_altitude_at_a_requires_both_pythagorean_equalities():
    from solution_runner.pipelines.solids.pyramid_section_skew_distances import read

    question = (
        "B основании четырехугольной пирамиды SABCD лежит прямоугольник ABCD со сторонами AB = 3 и BC = 4. "
        r"Длины боковых ребер пирамиды равны SA=\sqrt{3}, SB=2\sqrt{3}, SD=\sqrt{19}. "
        "Докажите, что SA — высота пирамиды. Найдите длину ребра SC."
    )
    assert read(question).answer == 2 * sp.sqrt(7)
    with pytest.raises(ContentPlanError, match="altitude"):
        read(question.replace(r"SD=\sqrt{19}", "SD=4"))


def test_relabelled_tetrahedron_distance_checks_the_same_angle():
    from solution_runner.pipelines.solids.additional_skew_distance import read

    question = (
        r"Основанием треугольной пирамиды SABC является равносторонний треугольник ABC со стороной 4\sqrt{2}. "
        "Боковое ребро SC перпендикулярно плоскости основания и равно 2. "
        "Точки E и D — середины ребер BC и AB соответственно. Докажите, что угол между SE и CD равен 45°. "
        "Найдите расстояние между прямыми SE и CD."
    )
    assert read(question).answer == 2 * sp.sqrt(3) / 3
    with pytest.raises(ContentPlanError, match="angle"):
        read(question.replace("45°", "60°"))


def test_equal_inclination_tetrahedron_shows_foot_on_the_extension():
    from solution_runner.pipelines.solids.pyramid_equal_inclination import (
        geometry,
        read,
    )

    question = (
        "B основании пирамиды ABCD лежит правильный треугольник ABC. Все боковые ребра наклонены "
        "к основанию под одним и тем же углом. Докажите, что прямые AB и CD перпендикулярны. "
        r"Найдите расстояние между прямыми AB и CD, если AB=8\sqrt{3}, AD=5\sqrt{3}."
    )
    m = read(question)
    p = geometry(m)
    assert m.q["foot_fraction"] == sp.Rational(32, 25)
    assert (p["N"] - p["M"]).dot(p["D"] - p["C"]) == 0
    assert (p["N"] - p["M"]).norm() == m.answer == 4 * sp.sqrt(33) / 5


def test_stacked_prism_section_keeps_each_variant_endpoints():
    from solution_runner.pipelines.solids.box_and_prism_section_distances import (
        read,
        section_svg,
    )

    question = (
        "Через вершины A и B_1 правильной треугольной призмы ABCA_1B_1C_1 проведена плоскость α, "
        "параллельная прямой CA_1. Сторона основания призмы равна 6, а боковое ребро равно 2. "
        "Докажите, что плоскость α делит ребро BC пополам. Найдите расстояние от прямой CA_1 до плоскости α."
    )
    m = read(question)
    assert m.answer == 6 * sp.sqrt(13) / 13
    markup = BeautifulSoup(section_svg(m, "image_2"), "xml")
    assert markup.find(id="vertex-B_1").get_text() == "B₁"
    assert markup.find(id="vertex-C_1") is None


def test_cube_midpoint_skew_distance_scales_with_the_known_segment():
    from solution_runner.pipelines.solids.box_and_prism_section_distances import read

    question = (
        "B кубе ABCDA_1B_1C_1D_1 отмечены точки M и N — середины сторон AB и AD соответственно. "
        "Докажите, что прямые B_1N и CM перпендикулярны. "
        "Найдите расстояние между этими прямыми, если B_1N=3."
    )
    assert read(question).answer == 2 * sp.sqrt(5) / 5


def test_prism_right_angle_uniquely_determines_the_midpoint_and_tangent():
    from solution_runner.pipelines.solids.point_line_spatial_distances import read

    question = (
        "Основанием прямой треугольной призмы ABCA_1B_1C_1 является равнобедренный прямоугольный треугольник ABC, "
        "AB = BC = 3. На боковом ребре AA_1, равном 6, выбрана точка M такая, что угол BMC_1 — прямой. "
        r"Докажите, что тангенс угла между прямыми MC и BC_1 равен \sqrt{14}. "
        "Найдите расстояние между прямыми MC и BC_1."
    )
    assert read(question).answer == 3 * sp.sqrt(14) / 7
    with pytest.raises(ContentPlanError, match="unique"):
        read(question.replace("равном 6", "равном 7"))


def test_cube_midpoint_triangle_has_its_perpendicular_foot_at_t():
    from solution_runner.pipelines.solids.point_line_spatial_distances import read

    question = (
        "Дан куб ABCDA_1B_1C_1D_1 с ребром 6. Точки M и T — середины "
        r"ребер AD и A_1B_1 соответственно. Докажите, что A_1C_1\perp MT. "
        "Найдите расстояние от середины ребра B_1C_1 до прямой MT."
    )
    assert read(question).answer == 3 * sp.sqrt(2)
