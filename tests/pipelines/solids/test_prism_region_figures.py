"""Check highlighted native vertex sets, exact restoration and unknown source rejection."""

from copy import deepcopy

import pytest
from bs4 import BeautifulSoup
from midpoint_source_cases import replay, section
from prism_region_source_cases import CASES, GROUPS, plan, read

from solution_runner.pipelines.core.errors import ContentPlanError
from solution_runner.pipelines.core.handler_registry import get_handler
from solution_runner.pipelines.solids.prism_model import read_question
from solution_runner.pipelines.solids.prism_region import solve
from solution_runner.pipelines.solids.prism_region_figures import validate
from solution_runner.pipelines.solids.prism_sources import DATA, source_bytes


def test_half_of_the_hexagonal_prism_keeps_the_reviewed_highlight():
    vertices = ("A", "B", "C", "D", "A_1", "B_1", "C_1", "D_1")
    model = solve("hexagon", vertices, ("6", "2"))
    assert model.answer == 6
    asset = {"asset_id": "8e1d2127-5dc4-4e76-a751-2593023f6e70"}
    validate(model, {"image_2": asset}, {"image_2": "solution"})
    other_half = ("B", "C", "D", "E", "B_1", "C_1", "D_1", "E_1")
    with pytest.raises(ContentPlanError, match="highlighted prism vertices"):
        validate(
            solve("hexagon", other_half, ("6", "2")),
            {"image_2": asset},
            {"image_2": "solution"},
        )


def test_plain_vertex_letters_with_subscripts_in_the_source_question():
    model = read_question(
        "<p>Найдите объем многогранника, вершинами которого являются точки "
        "A, B, C, D, A<sub>1</sub>, B<sub>1</sub>, C<sub>1</sub>, D<sub>1</sub> "
        "правильной шестиугольной призмы "
        "<i>ABCDEFA<sub>1</sub>B<sub>1</sub>C<sub>1</sub>D<sub>1</sub>E<sub>1</sub>F<sub>1</sub></i>, "
        "площадь основания которой равна 6, а боковое ребро равно 2.</p>"
    )
    assert model.vertices == ("A", "B", "C", "D", "A_1", "B_1", "C_1", "D_1")
    assert model.answer == 6


@pytest.mark.parametrize("case", CASES, ids=lambda c: c["task"])
def test_native_sources_roles_and_missing_exact_scene_restoration(case):
    ctx = deepcopy(case["context"])
    before = deepcopy(ctx)
    m = read(case)
    assert get_handler(GROUPS[case["group"]]["rule"]).diagram_specs(ctx) == ()
    result = plan(case, ctx)
    replay(ctx, result.transformations)
    for a in before["normalized_content"]["assets"]:
        assert a in ctx["normalized_content"]["assets"]
    assets = {a["asset_key"]: a for a in ctx["normalized_content"]["assets"]}
    assert set(assets) == {"image_1", "image_2"}
    assert section(ctx, "condition")["asset_keys"] == ["image_1"]
    assert section(ctx, "solution")["asset_keys"] == ["image_2"]
    assert (
        len(
            BeautifulSoup(section(ctx, "solution")["html"], "html.parser").find_all(
                "img"
            )
        )
        == 1
    )
    src = assets["image_2"]["asset_id"]
    assert source_bytes(src)
    assert any(
        s["source"] == src
        and s["body"] == m.body
        and s["vertices"] == sorted(m.vertices)
        for s in DATA["region_scenes"]
    )
    assert plan(case, ctx).transformations == ()


def test_explicit_vertices_word_is_accepted_in_the_source_question():
    case = deepcopy(CASES[0])
    condition = section(case["context"], "condition")
    condition["html"] = condition["html"].replace("точки", "вершины")
    assert read(case).vertices == ("A", "B", "C", "A_1")


@pytest.mark.parametrize("task", ["245340", "245341", "245342", "245343", "245344"])
@pytest.mark.parametrize("change", ["foreign", "url", "role", "duplicate"])
def test_native_figure_identity_and_roles_are_strict(task, change):
    c = next(c for c in CASES if c["task"] == task)
    ctx = deepcopy(c["context"])
    a = ctx["normalized_content"]["assets"][0]
    if change == "foreign":
        a["asset_id"] = "foreign"
    elif change == "url":
        a["url"] = "https://example.com/foreign.svg"
    elif change == "duplicate":
        ctx["normalized_content"]["assets"].append(deepcopy(a))
    else:
        section(ctx, "solution")["asset_keys"].append(a["asset_key"])
    with pytest.raises(ContentPlanError):
        plan(c, ctx)


def test_changed_vertices_cannot_reuse_old_highlighted_solution():
    c = CASES[0]
    ctx = deepcopy(c["context"])
    s = section(ctx, "condition")
    s["html"] = s["html"].replace(
        'data-math-identifier="A">A</var><sub>1</sub> пра',
        'data-math-identifier="B">B</var><sub>1</sub> пра',
    )
    assert s["html"] != section(c["context"], "condition")["html"]
    with pytest.raises(ContentPlanError):
        plan(c, ctx)


def test_redundant_generated_copy_is_rejected():
    with pytest.raises(ContentPlanError):
        plan(CASES[0], generated_solution_assets=({"asset_key": "foreign"},))


def test_missing_prism_scene_generates_the_requested_pyramid():
    case = CASES[0]
    ctx = deepcopy(case["context"])
    ctx["normalized_content"]["assets"] = []
    for key in ("condition", "solution"):
        target = section(ctx, key)
        soup = BeautifulSoup(target["html"], "html.parser")
        for picture in soup.find_all("img"):
            picture.decompose()
        target["html"] = str(soup)
        target["asset_keys"] = []
    condition = section(ctx, "condition")
    condition["html"] = condition["html"].replace(
        'data-math-identifier="A">A</var><sub>1</sub> пра',
        'data-math-identifier="C">C</var><sub>1</sub> пра',
    )
    handler = get_handler(GROUPS[case["group"]]["rule"])
    (drawing,) = handler.diagram_specs(ctx)
    svg = BeautifulSoup(drawing["svg_text"], "xml")
    assert int(svg.svg["width"]) > 0 and int(svg.svg["height"]) > 0
    assert {point["data-vertex"] for point in svg.select("circle[data-vertex]")} == {
        "A",
        "B",
        "C",
        "C_1",
    }
    result = plan(case, ctx)
    replay(ctx, result.transformations)
    assert section(ctx, "condition")["asset_keys"] == ["image_1"]
    assert section(ctx, "solution")["asset_keys"] == [drawing["asset_key"]]
    assert plan(case, ctx).transformations == ()
