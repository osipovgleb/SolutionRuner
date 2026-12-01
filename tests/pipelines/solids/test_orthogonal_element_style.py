"""Check the shared grid renderer against the exact reviewed catalog assets."""

import json
from importlib.resources import files
from itertools import combinations

import pytest
from lxml import etree

from solution_runner.pipelines.solids.orthogonal_element_dimensions import (
    place_dimensions,
)
from solution_runner.pipelines.solids.orthogonal_element_figures import (
    STYLED,
    original_source,
)
from solution_runner.pipelines.solids.orthogonal_element_label_layout import (
    intersects_edge,
    label_box,
    overlap,
)
from solution_runner.pipelines.solids.orthogonal_element_sources import source_bytes
from solution_runner.pipelines.solids.orthogonal_element_style import HELPER, SVG, build

LAYOUTS = json.loads(
    files("solution_runner.pipelines.solids")
    .joinpath("assets/orthogonal_element_style_layouts.json")
    .read_text()
)


def test_tangent_projection_highlights_only_the_part_of_the_base_edge_in_the_triangle():
    layout = {
        "problem": ["e34e7730-0744-4c38-8deb-3e29e283c874", "tangent", "ABB_3"],
        "frame": "ridge",
        "origin": [20, 120],
        "axes": [[30, 0], [14, -10], [0, -27]],
        "canvas": [250, 180],
        "helpers": [["K", "B", True], ["B", "B_3", False], ["B_3", "K", True]],
        "vertex_labels": {"A": [68, 96], "B": [160, 96]},
        "helper_labels": {"K": [94, 107]},
        "dimension_labels": {},
    }
    condition, solution = build(layout, {"ridge": [("A", "B", True)]})
    expected = [(62, 122), (122, 152)]
    for svg, strokes in [(condition, [False, False]), (solution, [False, True])]:
        base = etree.fromstring(svg.encode()).findall(f"{{{SVG}}}line")[:2]
        assert [
            (float(edge.get("x1")), float(edge.get("x2"))) for edge in base
        ] == expected
        assert [edge.get("stroke") == HELPER for edge in base] == strokes


def test_shared_condition_diagram_keeps_both_reviewed_constructions():
    first, second = (
        LAYOUTS["layouts"][task]["problem"] for task in ("275599", "275661")
    )
    condition = STYLED[first[0]]["condition"]
    assert STYLED[second[0]]["condition"] == condition
    for source, mode, requested in (first, second):
        assert original_source(condition, mode, requested) == source


def test_width_label_stays_by_its_edge_when_another_edge_is_closer():
    layout = {"frame": "step", "dimension_labels": {"width": (58, 47)}}
    points = {"A": (10, 80), "B": (110, 80)}
    width = (points["A"], points["B"])
    other = ((10, 45), (110, 45))
    numbers, boxes = place_dimensions(
        layout, {"width": "6"}, points, (width, other), 10
    )
    assert [text for text, _ in numbers] == ["6"]
    ((left, _top, right, bottom),) = boxes
    assert 10 < left < right < 110
    assert 0 < 80 - bottom <= 9
    assert not intersects_edge(boxes[0], *other)


@pytest.mark.parametrize("task", LAYOUTS["layouts"])
def test_common_style_keeps_frame_and_matches_published_assets(task):
    layout = LAYOUTS["layouts"][task]
    condition, solution = build(layout, LAYOUTS["frames"])
    archived = STYLED[layout["problem"][0]]
    assert condition.encode() == source_bytes(archived["condition"])
    assert solution.encode() == source_bytes(archived["solution"])
    line = f"{{{SVG}}}line"
    base = etree.fromstring(condition.encode()).findall(line)
    proof = etree.fromstring(solution.encode()).findall(line)
    coordinates = ("x1", "y1", "x2", "y2")
    assert [tuple(edge.get(k) for k in coordinates) for edge in base] == [
        tuple(edge.get(k) for k in coordinates) for edge in proof[: len(base)]
    ]
    assert any(edge.get("stroke") == HELPER for edge in proof)
    assert all(edge.get("stroke") == HELPER for edge in proof[len(base) :])
    edges = [
        frozenset((edge.get("x" + i), edge.get("y" + i)) for i in ("1", "2"))
        for edge in proof
    ]
    assert len(edges) == len(set(edges))
    assert len({edge.get("stroke-width") for edge in proof}) == 1

    root = etree.fromstring(solution.encode())
    boxes = []
    for label in root.findall(f"{{{SVG}}}text"):
        text = label.text
        vertex = label.get("font-style") == "italic"
        if len(label):
            text += "_" + label[0].text
        position = tuple(float(label.get(axis)) for axis in ("x", "y"))
        boxes.append(
            label_box(
                text,
                position,
                float(label.get("font-size")),
                vertex=vertex,
                ascent=layout.get("vertex_label_ascents", {}).get(text, 0.84),
            )
        )
    assert not any(overlap(a, b) for a, b in combinations(boxes, 2))
    for edge in proof:
        start, end = [
            tuple(float(edge.get(axis + str(i))) for axis in ("x", "y")) for i in (1, 2)
        ]
        assert not any(intersects_edge(box, start, end) for box in boxes)
