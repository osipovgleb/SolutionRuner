"""Verify all native named questions, independently known answers and strict source pins."""

import hashlib
from copy import deepcopy

import pytest
import sympy as sp
from midpoint_source_cases import section
from orthogonal_element_cases import BOUND, CASES, PENDING
from sphere_formula_oracle import PiParser

from solution_runner.pipelines.core.errors import ContentPlanError
from solution_runner.pipelines.solids.orthogonal_element_geometry import (
    answer,
    frame,
    squared,
    symbolic_points,
)
from solution_runner.pipelines.solids.orthogonal_element_input import read
from solution_runner.pipelines.solids.orthogonal_element_model import read as read_model
from solution_runner.pipelines.solids.orthogonal_element_sources import (
    DATA,
    points,
    source_bytes,
)


def test_projected_tangent_reuses_the_endpoint_when_it_is_the_right_vertex(monkeypatch):
    source = next(
        key.split(":")[0] for key in DATA["proofs"] if key.endswith(":tangent:ABB_3")
    )
    monkeypatch.setitem(
        DATA["proofs"],
        f"{source}:tangent:CDC_1",
        {"method": "projected_tangent", "projection": "line"},
    )
    model = read_model(source, "tangent", "CDC_1", "projected_tangent")
    assert model.right == "C"
    assert model.value == sp.Rational(1, 3)


@pytest.mark.parametrize("case", CASES, ids=lambda c: c["task"])
def test_native_request_retains_every_vertex_index(case):
    assert read(section(case["context"], "condition")["html"], case["source"]) == (
        case["mode"],
        case["requested"],
    )


@pytest.mark.parametrize("case", BOUND, ids=lambda c: c["task"])
def test_named_geometry_matches_the_source_or_documented_answer_repair(case):
    expected = case.get("expected_answer")
    if expected is None:
        from bs4 import BeautifulSoup

        soup = BeautifulSoup(section(case["context"], "answer")["html"], "html.parser")
        node = soup.select_one("[data-inline-latex]")
        expected = node["data-inline-latex"] if node else soup.get_text(strip=True)
    else:
        assert case["correction_reason"]
    actual = answer(points(case["source"]), case["mode"], case["requested"])
    assert actual == PiParser(expected).parse().value
    assert actual == sp.sympify(case["geometry_answer"])


@pytest.mark.parametrize("case", BOUND, ids=lambda c: c["task"])
def test_unseen_rational_lengths_obey_distance_and_angle_scaling(case):
    record = DATA["figures"][case["source"]]
    factor = sp.Rational(7, 3)
    given = {k: str(factor * sp.Rational(v)) for k, v in record["given"].items()}
    original = answer(points(case["source"]), case["mode"], case["requested"])
    scaled = answer(frame(record["kind"], given), case["mode"], case["requested"])
    power = {"distance": 1, "distance_squared": 2, "angle": 0, "tangent": 0}[
        case["mode"]
    ]
    assert sp.simplify(scaled - original * factor**power) == 0


@pytest.mark.parametrize("case", CASES, ids=lambda c: c["task"])
def test_additional_statement_is_never_discarded(case):
    html = section(case["context"], "condition")["html"]
    with pytest.raises(ContentPlanError):
        read(html + "<p>Умножьте результат на два.</p>", case["source"])


@pytest.mark.parametrize("case", PENDING, ids=lambda c: c["task"])
def test_incomplete_old_png_cannot_use_its_stored_answer_as_a_measurement(case):
    with pytest.raises(ContentPlanError, match="PNG"):
        points(case["source"])
    assert case["source"] not in DATA["figures"]


@pytest.mark.parametrize("source", sorted(DATA["sources"]))
def test_every_numeric_condition_and_solution_image_has_exact_reviewed_bytes(source):
    raw = source_bytes(source)
    assert hashlib.sha256(raw).hexdigest() == DATA["sources"][source][1]


def test_transcription_revision_drift_cannot_silently_reuse_numbers(monkeypatch):
    source = BOUND[0]["source"]
    review = {**DATA["figures"][source], "sha256": "0" * 64}
    monkeypatch.setitem(DATA["figures"], source, review)
    with pytest.raises(ContentPlanError, match="revision"):
        points(source)


def test_missing_unmarked_base_depth_is_not_invented_for_another_request():
    review = next(
        r
        for r in DATA["figures"].values()
        if r["kind"] == "elbow" and "depth" not in r["given"]
    )
    vertices = frame(review["kind"], review["given"])
    assert "A" not in vertices
    with pytest.raises(ContentPlanError, match="measurements"):
        squared(vertices, "AE")


def test_unused_step_dimensions_can_remain_unmarked_in_a_reviewed_source():
    given = {"width": "10", "depth": "10", "height": "10"}
    with pytest.raises(ContentPlanError, match="dimensions"):
        frame("step", given)

    vertices = frame("step", given, unmarked_step=True)
    assert answer(vertices, "angle", "CAD_2") == 60
    assert answer(vertices, "angle", "BDA_2") == 60
    with pytest.raises(ContentPlanError, match="measurements"):
        squared(vertices, "AB_2")


@pytest.mark.parametrize(
    "given,origin,mode,requested,expected",
    [
        (
            {"depth": "4", "upper_width": "2", "rise": "2"},
            "B_2",
            "distance_squared",
            "B_2D_3",
            24,
        ),
        (
            {"depth": "3", "base_height": "1"},
            "B",
            "tangent",
            "B_1BC_1",
            3,
        ),
        (
            {"depth": "2", "base_height": "1", "rise": "4"},
            "C",
            "tangent",
            "BC_1C",
            2,
        ),
    ],
)
def test_ridge_constructions_cancel_unreadable_offsets(
    given, origin, mode, requested, expected
):
    with pytest.raises(ContentPlanError, match="incomplete"):
        frame("ridge", given)
    vertices = frame("ridge", given, ridge_origin=origin)
    symbols = symbolic_points("ridge", given, ridge_origin=origin)
    assert vertices.keys() == symbols.keys()
    assert answer(vertices, mode, requested) == expected
    assert {str(s) for p in symbols.values() for s in p.free_symbols} <= given.keys()
    with pytest.raises(ContentPlanError, match="measurements"):
        squared(vertices, "DC")


@pytest.mark.parametrize(
    "change", ["missing", "extra", "zero", "negative", "decimal", "overlap"]
)
def test_invalid_step_dimensions_are_rejected(change):
    given = deepcopy(DATA["figures"][BOUND[0]["source"]]["given"])
    if change == "missing":
        del given["rise"]
    elif change == "extra":
        given["guessed_length"] = "1"
    elif change == "overlap":
        given["upper_width"] = given["width"]
    else:
        given["rise"] = {"zero": "0", "negative": "-1", "decimal": "0.5"}[change]
    with pytest.raises(ContentPlanError):
        frame("step", given)


@pytest.mark.parametrize(
    "markup",
    [
        "<sub>4</sub>",
        '<sub class="x">2</sub>',
        '<var data-math-identifier="D">D</var><sub>4</sub>',
    ],
)
def test_unsupported_or_detached_vertex_indices_are_not_normalized(markup):
    with pytest.raises(ContentPlanError):
        read("<p>Найдите угол " + markup + ".</p>", None)


def test_pending_and_repaired_cases_remain_explicit():
    assert len({c["task"] for c in CASES}) == len(CASES) == len(BOUND) + len(PENDING)
    assert not PENDING
    repaired = {c["task"] for c in BOUND if "expected_answer" in c}
    assert {"275871", "277871", "279371", "279873"} <= repaired


@pytest.mark.parametrize(
    "names,expected",
    [
        (("B", "D_2"), 29),
        (("A", "C_2"), 45),
        (("C", "A_2"), 29),
        (("D", "B_2"), 45),
    ],
)
def test_ledge_distance_uses_a_right_triangle_for_each_base_vertex(names, expected):
    from solution_runner.pipelines.solids.orthogonal_element_model import (
        distance_right,
        perpendicular,
    )

    vertices = frame(
        "ridge",
        {
            "width": "6",
            "depth": "4",
            "base_height": "2",
            "rise": "3",
            "upper_width": "2",
            "right_ledge": "1",
        },
    )
    corner = distance_right(vertices, names, "ledge_distance", "ridge")
    assert perpendicular(vertices, names[0], corner, names[1])
    assert (
        squared(vertices, names[0] + corner) + squared(vertices, corner + names[1])
        == expected
    )


def test_recovered_277871_reuses_pixel_identical_reviewed_measurements():
    from io import BytesIO

    from PIL import Image

    source = next(c["source"] for c in CASES if c["task"] == "277871")
    reviewed = "67b86daf-2de6-4682-a317-382a9d8ad6ff"
    first, second = (
        Image.open(BytesIO(source_bytes(key))).convert("RGBA")
        for key in (source, reviewed)
    )
    assert first.size == second.size and first.tobytes() == second.tobytes()
    assert DATA["figures"][source]["given"] == DATA["figures"][reviewed]["given"]
    assert answer(points(source), "distance_squared", "C_2A_3") == 30


@pytest.mark.parametrize(
    ("source", "requested", "expected"),
    [
        pytest.param(
            "3d3f40c4-7de0-458f-b1ae-eeff3e76b721", "B_1BC_1", 3, id="279583"
        ),
        pytest.param(
            "2f698068-afe0-4318-85c1-4c03cdf418e0", "BC_1C", 2, id="279789"
        ),
    ],
)
def test_overlapping_ridge_png_uses_only_reviewed_measurements(source, requested, expected):
    assert source not in DATA["pending"]
    assert answer(points(source), "tangent", requested) == expected


def test_elbow_distance_can_use_lower_shelf_vertex():
    from solution_runner.pipelines.solids.orthogonal_element_model import distance_right

    given = {
        "width": "5",
        "height": "6",
        "upper_width": "4",
        "upper_depth": "4",
        "depth": "6",
        "rise": "5",
    }
    vertices = frame("elbow", given)

    assert vertices["B_1"] == sp.ImmutableMatrix((4, -6, 1))
    assert distance_right(vertices, ("B_1", "E"), "space_distance", "elbow") == "E_1"
    assert answer(vertices, "distance_squared", "B_1E") == 38


def test_elbow_distance_can_use_a_horizontal_leg():
    from solution_runner.pipelines.solids.orthogonal_element_model import distance_right

    vertices = frame(
        "elbow",
        {
            "width": "4",
            "height": "6",
            "upper_width": "1",
            "upper_depth": "2",
            "depth": "6",
            "rise": "2",
        },
    )
    assert distance_right(vertices, ("B_1", "D_2"), "space_distance", "elbow") == "C_2"
    assert answer(vertices, "distance_squared", "B_1D_2") == 41
