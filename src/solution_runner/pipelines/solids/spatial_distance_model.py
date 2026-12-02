"""Read complete proof-and-distance questions using existing solid dimensions."""

import re
from dataclasses import dataclass, field

import sympy as sp
from bs4 import BeautifulSoup

from ..core.errors import ContentPlanError
from . import (
    additional_skew_distance,
    axial_and_oblique_prism_distances,
    box_and_prism_section_distances,
    box_diagonal_cut_model,
    box_line_projection_model,
    box_transverse_cut_model,
    concentric_sphere_section_model,
    cube_midpoint_skew_model,
    cube_parallel_cut_model,
    cube_plane_section_model,
    cylinder_axis_chord_model,
    cylinder_midheight_distance,
    cylinder_rectangle_volume_model,
    hex_pyramid_insphere_model,
    hexagonal_pyramid_skew_model,
    midsection_plane_angle_model,
    perpendicular_triangle_volume_model,
    point_line_spatial_distances,
    polyhedron_plane_angle_model,
    prism_diagonal_cut_model,
    prism_distance_sections,
    prism_half_volume_model,
    prism_midpoint_cut_model,
    prism_midpoint_volume_model,
    prism_oblique_cut_model,
    prism_pentagon_cut_model,
    prism_separation_model,
    prism_similarity_cut_model,
    prism_triangle_projection_model,
    pyramid_equal_inclination,
    pyramid_face_angle_model,
    pyramid_midpoint_angle_model,
    pyramid_midpoint_projection_model,
    pyramid_midpoint_skew_model,
    pyramid_midsection_model,
    pyramid_perpendicular_section_model,
    pyramid_ratio_cut_model,
    pyramid_section_skew_distances,
    pyramid_vertical_cut_model,
    regular_triangle_cut_model,
    rhombus_prism_plane_model,
    right_pyramid_cut_model,
    spatial_altitude_model,
    spatial_dihedral_and_bisector,
    spatial_metric_model,
    spatial_plane_model,
    spatial_section_model,
    spatial_skew_sections,
    square_pyramid_height_section,
    tetra_cut_angle_model,
    tetra_distance_pairs,
    tetra_midpoint_cut_volume_model,
    tetra_symmetry_projection_model,
)
from . import box_coordinates as c
from .box_distance_model import read_question as read_box
from .measurements import positive
from .prism_input import text
from .pyramid_model import regular

MODES = (
    {
        "box_altitude_comparison",
        "pyramid_skew_midpoint",
    }
    | spatial_metric_model.MODES
    | spatial_dihedral_and_bisector.MODES
    | prism_distance_sections.MODES
    | spatial_skew_sections.MODES
    | square_pyramid_height_section.MODES
    | pyramid_section_skew_distances.MODES
    | axial_and_oblique_prism_distances.MODES
    | cylinder_midheight_distance.MODES
    | pyramid_equal_inclination.MODES
    | box_and_prism_section_distances.MODES
    | point_line_spatial_distances.MODES
    | additional_skew_distance.MODES
    | tetra_distance_pairs.MODES
    | spatial_plane_model.MODES
    | spatial_altitude_model.MODES
    | prism_separation_model.MODES
    | spatial_section_model.MODES
    | cube_plane_section_model.MODES
    | pyramid_midsection_model.MODES
    | pyramid_midpoint_angle_model.MODES
    | pyramid_midpoint_projection_model.MODES
    | pyramid_perpendicular_section_model.MODES
    | pyramid_vertical_cut_model.MODES
    | right_pyramid_cut_model.MODES
    | regular_triangle_cut_model.MODES
    | pyramid_ratio_cut_model.MODES
    | prism_midpoint_cut_model.MODES
    | box_diagonal_cut_model.MODES
    | box_transverse_cut_model.MODES
    | cube_parallel_cut_model.MODES
    | cube_midpoint_skew_model.MODES
    | pyramid_midpoint_skew_model.MODES
    | midsection_plane_angle_model.MODES
    | polyhedron_plane_angle_model.MODES
    | rhombus_prism_plane_model.MODES
    | tetra_cut_angle_model.MODES
    | prism_oblique_cut_model.MODES
    | prism_diagonal_cut_model.MODES
    | prism_similarity_cut_model.MODES
    | prism_triangle_projection_model.MODES
    | prism_pentagon_cut_model.MODES
    | prism_half_volume_model.MODES
    | box_line_projection_model.MODES
    | pyramid_face_angle_model.MODES
    | tetra_symmetry_projection_model.MODES
    | concentric_sphere_section_model.MODES
    | cylinder_axis_chord_model.MODES
    | cylinder_rectangle_volume_model.MODES
    | hex_pyramid_insphere_model.MODES
    | hexagonal_pyramid_skew_model.MODES
    | perpendicular_triangle_volume_model.MODES
    | prism_midpoint_volume_model.MODES
    | tetra_midpoint_cut_volume_model.MODES
)
SEG = c.SEGMENT
VERTEX = c.VERTEX
BOX = (
    rf"Длины ребер ({SEG}), ({SEG}) и ({SEG}) прямоугольного параллелепипеда {c.HEADER} равны соответственно (.+?), (.+?) и (.+?)\. "
    rf"Докажите, что расстояние от вершины ({VERTEX}) до прямой ({SEG}) больше, чем расстояние от вершины ({VERTEX}) до прямой ({SEG})\. "
    rf"Найдите расстояние от вершины ({VERTEX}) до прямой ({SEG})\."
)
PYRAMID = r"[ВB] правильной четырехугольной пирамиде SABCD "
GIVENS = (
    (
        r"сторона AB основания равна (.+?), а высота SH пирамиды равна (.+?)\.",
        ("a", "H"),
    ),
    (r"боковое ребро SA равно (.+?), а высота SH пирамиды равна (.+?)\.", ("e", "H")),
    (r"сторона основания AB\s*=\s*(.+?), а боковое ребро SA\s*=\s*(.+?)\.", ("a", "e")),
)
MIDPOINTS = r" Точки M и N [—–-] середины ребер CD и AB,? соответственно"
ALTITUDE = (
    r", а NT [—–-] высота пирамиды (?:NSCD )?с вершиной N и основанием SCD\.",
    r"\. Точка N [—–-] вершина пирамиды NSCD, NT [—–-] ее высота\.",
)
REQUEST = (
    r" Докажите, что точка T (?:является серединой SM|делит SM пополам)\. "
    r"Найдите расстояние между (?:прямыми )?NT и SC\."
)


@dataclass(frozen=True)
class SpatialDistance:
    mode: str
    given: tuple[tuple[str, sp.Expr], ...]
    q: dict[str, sp.Expr]
    names: tuple[str, ...]
    answer: sp.Expr
    squares: tuple[sp.Expr, ...] = ()
    symbols: dict[str, str] = field(default_factory=dict)


def condition_text(html, source):
    soup = BeautifulSoup(html, "html.parser")
    lists = soup.find_all(["ol", "ul"])
    if len(lists) > 1:
        raise ContentPlanError("one canonical two-part spatial question is required")
    if lists:
        listing = lists[0]
        items = listing.find_all("li", recursive=False)
        if (
            listing.name != "ol"
            or listing.attrs != {"data-layout": "source-subparts", "type": "a"}
            or len(items) != 2
            or [i.attrs for i in items]
            not in (
                [{"data-list-marker": "а)"}, {"data-list-marker": "б)"}],
                [{"data-list-marker": "a)"}, {"data-list-marker": "б)"}],
            )
            or len(listing.find_all("li")) != 2
            or any(str(v).strip() for v in listing.contents if v not in items)
        ):
            raise ContentPlanError("the source proof and distance subparts changed")
        for item in items:
            item.name, item.attrs = "p", {}
        listing.unwrap()
    letters = str.maketrans(
        {"М": "M", "Т": "T", "О": "O", "Н": "H", "Р": "P", "К": "K", "С": "C"}
    )
    for tag in soup.find_all("i"):
        if not tag.attrs and not tag.find(True):
            if tag.get_text().replace("\xad", "") == "равногранным":
                tag.unwrap()
                continue
            sub = tag.next_sibling
            if (
                re.fullmatch(r"F\s*=\s*BB", tag.get_text())
                and getattr(sub, "name", None) == "sub"
                and not sub.attrs
                and not sub.find(True)
                and sub.get_text() == "1"
            ):
                first, last = (soup.new_tag("var") for _ in range(2))
                for node, name in ((first, "F"), (last, "BB")):
                    node["data-math-identifier"] = name
                    node.string = name
                tag.replace_with(first, " = ", last)
                continue
            tag.string = tag.get_text().translate(letters)
            if tag.get_text() == "MKC,":
                tag.string = "MKC"
                tag.insert_after(",")
            if re.fullmatch(
                r"[ABCDEFOSHNMTEPLQK]{2}(?:\s*=\s*[ABCDEFOSHNMTEPLQK]{2})+",
                tag.get_text().strip(),
            ) or (
                "'" in tag.get_text() and re.fullmatch(r"(?:[ABC]'?)+", tag.get_text())
            ):
                tag.name = "span"
                tag["data-inline-latex"] = tag.get_text().strip()
                tag.clear()
    for wrapper in soup.find_all("nobr"):
        if not wrapper.attrs:
            wrapper.unwrap()
    for sub in soup.find_all("sub", string="2"):
        centre = sub.previous_sibling
        label = centre.string if getattr(centre, "name", None) == "var" else None
        if (
            not sub.attrs
            and not sub.find(True)
            and label in {"O", "BO", "CO"}
            and centre.attrs == {"data-math-identifier": label}
        ):
            centre.name = "span"
            centre.attrs = {"data-inline-latex": label + "_2"}
            centre.clear()
            sub.decompose()
    return text(str(soup), source, labels="ABCDEFGOSHNMTEPLQKRWαγ")


def _box(match):
    tokens = match.groups()
    given = tuple(
        (name, positive(v)) for name, v in zip(tokens[:3], tokens[3:6], strict=True)
    )
    if any(len(c.axes(name)) != 1 for name, _ in given):
        raise ContentPlanError("three named box edges are required")
    squares = c.dimensions(given)
    first, line, p, hyp, target, requested = tokens[6:]
    ends = c.endpoints(line)
    if (
        p not in ends
        or first == p
        or target != p
        or set(c.endpoints(hyp)) != {first, *set(ends) - {p}}
        or set(c.endpoints(requested)) != set(c.endpoints(hyp))
    ):
        raise ContentPlanError(
            "the compared distances must share the stated right triangle"
        )
    last = next(v for v in ends if v != p)
    cathetus = first + p
    if len(c.axes(cathetus)) != 1 or set(c.axes(cathetus)) & set(c.axes(p + last)):
        raise ContentPlanError(
            "the comparison requires an edge perpendicular to the opposite face"
        )
    leg = sp.sqrt(c.squared_length(p + last, squares))
    cat = sp.sqrt(c.squared_length(cathetus, squares))
    diagonal = sp.sqrt(c.squared_length(first + last, squares))
    q = {"leg": leg, "cathetus": cat, "hyp": diagonal}
    return SpatialDistance(
        "box_altitude_comparison",
        given,
        q,
        (p, first, last),
        sp.simplify(cat * leg / diagonal),
        squares,
    )


def _pyramid(groups, fields):
    values = tuple(positive(v) for v in groups)
    q = regular("square", dict(zip(fields, values, strict=True)))
    if sp.simplify(q["l"] - q["a"]) != 0:
        raise ContentPlanError(
            "the given pyramid does not prove that T is the midpoint of SM"
        )
    q.update(ST=q["l"] / 2, MC=q["a"] / 2)
    return SpatialDistance(
        "pyramid_skew_midpoint",
        tuple(zip(fields, values, strict=True)),
        q,
        ("S", "M", "N", "T"),
        sp.simplify(q["l"] * q["a"] / (4 * q["e"])),
    )


def read_question(html, source=None):
    raw_text = BeautifulSoup(html, "html.parser").get_text().replace("\xad", "")
    if not any(action in raw_text for action in ("Докажите", "Постройте")):
        try:
            return read_box(html, source)
        except ContentPlanError as box_error:
            try:
                raw = condition_text(html, source)
            except ContentPlanError:
                raise box_error
            for reader in (
                tetra_distance_pairs.read,
                pyramid_perpendicular_section_model.read,
                regular_triangle_cut_model.read,
                prism_midpoint_cut_model.read,
                box_transverse_cut_model.read,
                tetra_midpoint_cut_volume_model.read,
            ):
                section = reader(raw)
                if section is not None:
                    return section
            raise
    raw = condition_text(html, source)
    match = re.fullmatch(BOX, raw)
    if match:
        return _box(match)
    for given, fields in GIVENS:
        for altitude in ALTITUDE:
            match = re.fullmatch(PYRAMID + given + MIDPOINTS + altitude + REQUEST, raw)
            if match:
                return _pyramid(match.groups(), fields)
    dihedral = spatial_dihedral_and_bisector.read(raw)
    if dihedral is not None:
        return dihedral
    prism_distance = prism_distance_sections.read(raw)
    if prism_distance is not None:
        return prism_distance
    skew = spatial_skew_sections.read(raw)
    if skew is not None:
        return skew
    height_section = square_pyramid_height_section.read(raw)
    if height_section is not None:
        return height_section
    pyramid_section = pyramid_section_skew_distances.read(raw)
    if pyramid_section is not None:
        return pyramid_section
    prism_axis = axial_and_oblique_prism_distances.read(raw)
    if prism_axis is not None:
        return prism_axis
    cylinder_midheight = cylinder_midheight_distance.read(raw)
    if cylinder_midheight is not None:
        return cylinder_midheight
    equal_inclination = pyramid_equal_inclination.read(raw)
    if equal_inclination is not None:
        return equal_inclination
    box_prism = box_and_prism_section_distances.read(raw)
    if box_prism is not None:
        return box_prism
    point_line = point_line_spatial_distances.read(raw)
    if point_line is not None:
        return point_line
    additional = additional_skew_distance.read(raw)
    if additional is not None:
        return additional
    metric = spatial_metric_model.read(raw)
    if metric is not None:
        return metric
    plane = spatial_plane_model.read(raw)
    if plane is not None:
        return plane
    for reader in (
        concentric_sphere_section_model.read,
        cylinder_axis_chord_model.read,
        cylinder_rectangle_volume_model.read,
        hex_pyramid_insphere_model.read,
        hexagonal_pyramid_skew_model.read,
        perpendicular_triangle_volume_model.read,
        prism_midpoint_volume_model.read,
        tetra_midpoint_cut_volume_model.read,
        spatial_altitude_model.read,
        prism_separation_model.read,
        spatial_section_model.read,
        cube_plane_section_model.read,
        pyramid_midsection_model.read,
        pyramid_midpoint_angle_model.read,
        pyramid_midpoint_projection_model.read,
        pyramid_perpendicular_section_model.read,
        pyramid_vertical_cut_model.read,
        right_pyramid_cut_model.read,
        regular_triangle_cut_model.read,
        pyramid_ratio_cut_model.read,
        prism_midpoint_cut_model.read,
        box_diagonal_cut_model.read,
        box_transverse_cut_model.read,
        cube_parallel_cut_model.read,
        cube_midpoint_skew_model.read,
        pyramid_midpoint_skew_model.read,
        midsection_plane_angle_model.read,
        polyhedron_plane_angle_model.read,
        rhombus_prism_plane_model.read,
        tetra_cut_angle_model.read,
        prism_oblique_cut_model.read,
        prism_diagonal_cut_model.read,
        prism_similarity_cut_model.read,
        prism_triangle_projection_model.read,
        prism_pentagon_cut_model.read,
        prism_half_volume_model.read,
        box_line_projection_model.read,
        pyramid_face_angle_model.read,
        tetra_symmetry_projection_model.read,
    ):
        found = reader(raw)
        if found is not None:
            return found
    return read_box(html, source)
