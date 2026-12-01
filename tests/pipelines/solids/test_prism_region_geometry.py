"""Compare all triangular-prism tetrahedra and five-vertex hulls with independent slices."""

import itertools
from types import SimpleNamespace

import pytest
import sympy as sp
from prism_region_oracle import coordinates, sliced_volume

from solution_runner.pipelines.core.errors import ContentPlanError
from solution_runner.pipelines.solids.prism_region import solve
from solution_runner.pipelines.solids.prism_region_proofs import render

NAMES = ("A", "B", "C", "A_1", "B_1", "C_1")


@pytest.mark.parametrize(
    "names",
    list(itertools.combinations(NAMES, 4)) + list(itertools.combinations(NAMES, 5)),
)
def test_every_triangular_tetrahedron_and_truncated_prism(names):
    p = coordinates(
        SimpleNamespace(body="triangle", given=(sp.Integer(7), sp.Integer(9)))
    )
    expected = sliced_volume(p, names, sp.Integer(9))
    if expected == 0:
        with pytest.raises(ContentPlanError):
            solve("triangle", names, ("7", "9"))
    else:
        assert solve("triangle", names, ("7", "9")).answer == expected


@pytest.mark.parametrize(
    "area,height", [("0", "3"), ("-2", "3"), ("3", "0"), ("3", "-2")]
)
def test_nonpositive_dimensions_are_rejected(area, height):
    with pytest.raises(ContentPlanError):
        solve("triangle", ("A", "B", "C", "A_1"), (area, height))


@pytest.mark.parametrize(
    ("vertices", "diagonal"),
    [
        ("ABCD", "AD"),
        ("BCDE", "BE"),
        ("CDEF", "CF"),
        ("EFAB", "EB"),
    ],
)
def test_opposite_vertices_cut_the_hexagonal_prism_in_half(vertices, diagonal):
    names = tuple(vertices) + tuple(n + "_1" for n in vertices)
    model = solve("hexagon", names, ("9", "10"))
    assert model.answer == 45
    proof = render(model)
    assert diagonal in proof
    assert r"B_p=\frac{B}{2}" in proof
