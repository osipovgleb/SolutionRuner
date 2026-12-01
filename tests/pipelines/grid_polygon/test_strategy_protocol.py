"""Protect shared strategy rendering over validated legacy SVG geometry."""

from __future__ import annotations

import pytest

from solution_runner.pipelines.grid_polygon.strategies.protocol import (
    StrategyError,
    svg_coordinate_mapper,
)


def test_mapper_accepts_a_validated_legacy_grid_with_small_interval_drift() -> None:
    """Render a snapped polygon when legacy grid intervals drift under one eighth cell."""

    logical = ((1, 4), (3, 1), (8, 10), (1, 5))
    actual = (
        (21.795, 59.215),
        (62.458, 0.779),
        (163.921, 182.065),
        (21.795, 79.82),
    )
    points = " ".join(f"{x},{y}" for x, y in actual)
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" '
        'viewBox="0 -19.267 184.824 222.066">'
        f'<polygon points="{points}" fill="#143B8F" stroke="#0D0F0F"/>'
        "</svg>"
    ).encode()

    mapper, cell_size = svg_coordinate_mapper(svg, logical)

    mapped = tuple(mapper(point) for point in logical)
    assert cell_size > 20
    assert all(
        max(abs(mx - ax), abs(my - ay)) <= cell_size * 0.12
        for (mx, my), (ax, ay) in zip(mapped, actual, strict=True)
    )


def test_mapper_accepts_an_extra_anchor_on_a_straight_triangle_edge():
    svg = b'<svg viewBox="0 -102 84 225"><polygon points="61.743,-80.472 21.405,101.076 61.808,40.365 61.808,18.965"/></svg>'
    logical = ((3, 1), (1, 10), (3, 7))
    mapper, _ = svg_coordinate_mapper(svg, logical)
    assert mapper((3, 1)) == pytest.approx((61.808, -80.472))
    with pytest.raises(StrategyError):
        svg_coordinate_mapper(svg.replace(b"61.808,18.965", b"60.000,18.965"), logical)
