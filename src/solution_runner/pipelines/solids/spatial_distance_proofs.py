"""Preserve the parent's geometric proof before calculating the requested distance."""

import sympy as sp

from ..probability.common import line
from ..quadrilaterals.parallelogram.rectangle_proofs import bracket, value
from . import box_coordinates as c
from .box_distance_geometry import face_corner
from .distance_proofs import html_name, label


def parts(first, second):
    return (
        '<ol data-layout="source-subparts" type="a">'
        '<li data-list-marker="а)">' + first + "</li>"
        '<li data-list-marker="б)">' + second + "</li></ol>"
    )


def _pyramid_dimensions(m):
    q = m.q
    a, e = (value(q[k]) for k in ("a", "e"))
    known = {key for key, _ in m.given}
    dimensions = ""
    if "a" not in known:
        dimensions += line(
            r"AH=\sqrt{SA^2-SH^2}=\sqrt{"
            + bracket(q["e"])
            + "^2-"
            + bracket(q["H"])
            + "^2}="
            + value(q["R"])
        )
        dimensions += line(r"AB=AH\sqrt{2}=" + value(q["R"]) + r"\cdot\sqrt{2}=" + a)
    else:
        dimensions += line(
            r"AH=\frac{AB}{\sqrt{2}}=\frac{" + a + r"}{\sqrt{2}}=" + value(q["R"])
        )
    if "e" not in known:
        dimensions += line(
            r"SA=\sqrt{SH^2+AH^2}=\sqrt{"
            + bracket(q["H"])
            + "^2+"
            + bracket(q["R"])
            + "^2}="
            + e
        )
    return dimensions


def _pyramid(m, pictures):
    q = m.q
    a, apothem = (value(q[k]) for k in ("a", "l"))
    first = (
        pictures.get("image_1", "")
        + "<p>Точка H — центр квадрата ABCD, поэтому лежит на MN. Так как NC = ND, а NT перпендикулярна плоскости SCD, прямоугольные треугольники NTC и NTD имеют общую сторону NT и равные гипотенузы. Значит, TC = TD. В плоскости SCD серединным перпендикуляром к CD является SM, поэтому T лежит на SM.</p>"
        + _pyramid_dimensions(m)
        + line(r"MN=AD=AB=" + a)
        + line(r"AN=\frac{AB}{2}=" + value(q["a"] / 2))
        + line(
            r"SM=SN=\sqrt{SA^2-AN^2}=\sqrt{"
            + bracket(q["e"])
            + "^2-"
            + bracket(q["a"] / 2)
            + "^2}="
            + apothem
        )
        + "<p>Получили SM = SN = MN, то есть треугольник SNM равносторонний. Прямая NT перпендикулярна SM как прямой плоскости SCD. Поэтому NT — высота, а значит, и медиана треугольника SNM: T — середина SM.</p>"
    )
    second = (
        pictures.get("image_2", "")
        + "<p>Опустим из T перпендикуляр TE на SC. Он лежит в плоскости SCD, поэтому перпендикулярен NT. Таким образом, TE — общий перпендикуляр прямых NT и SC, а его длина равна искомому расстоянию.</p>"
        + line(r"ST=\frac{SM}{2}=" + value(q["ST"]))
        + line(r"MC=\frac{CD}{2}=" + value(q["MC"]))
        + "<p>Прямоугольные треугольники SET и SMC подобны по общему углу при S. Боковые рёбра SC и SA правильной пирамиды равны. Отсюда:</p>"
        + line(r"\frac{ET}{MC}=\frac{ST}{SC}")
        + line(r"ET=\frac{ST\cdot MC}{SC}=\frac{SM\cdot CD}{4SC}")
        + line(
            r"ET=\frac{"
            + bracket(q["l"])
            + r"\cdot "
            + bracket(q["a"])
            + r"}{4\cdot "
            + bracket(q["e"])
            + "}"
        )
        + line("ET=" + value(m.answer))
    )
    return parts(first, second)


def _leg_lines(m, p, last):
    leg = label(p + last)
    if len(c.axes(p + last)) == 1:
        return line(leg + "=" + value(m.q["leg"]))
    corner = face_corner(p, last)
    legs = (p + corner, corner + last)
    vals = [sp.sqrt(c.squared_length(s, m.squares)) for s in legs]
    return line(
        leg + r"=\sqrt{" + label(legs[0]) + "^2+" + label(legs[1]) + "^2}"
    ) + line(
        leg
        + r"=\sqrt{"
        + bracket(vals[0])
        + "^2+"
        + bracket(vals[1])
        + "^2}="
        + value(m.q["leg"])
    )


def _box(m, pictures):
    p, first, last = m.names
    cat, leg, hyp = (label(s) for s in (p + first, p + last, first + last))
    leg_value, cat_value, hyp_value = (m.q[k] for k in ("leg", "cathetus", "hyp"))
    height = p + "E"
    proof = (
        pictures.get("image_1", pictures.get("box_distance_solution", ""))
        + "<p>Опустим из точки "
        + html_name(p)
        + " перпендикуляр "
        + html_name(height)
        + " на прямую "
        + html_name(hyp)
        + ". Ребро "
        + html_name(cat)
        + " перпендикулярно грани, содержащей отрезок "
        + html_name(leg)
        + ", поэтому перпендикулярно и этому отрезку.</p>"
        + "<p>Следовательно, расстояние от "
        + html_name(first)
        + " до прямой "
        + html_name(leg)
        + " равно катету "
        + html_name(cat)
        + " прямоугольного треугольника "
        + html_name(first + p + last)
        + ". Второе расстояние равно его высоте "
        + html_name(height)
        + ". Высота к гипотенузе меньше каждого катета: из равенства площадей её отношение к катету равно отношению второго катета к гипотенузе, а оно меньше единицы. Требуемое неравенство доказано.</p>"
    )
    calculation = (
        "<p>Высота прямоугольного треугольника к гипотенузе равна произведению катетов, делённому на гипотенузу. Вычислим необходимые длины по теореме Пифагора:</p>"
        + _leg_lines(m, p, last)
        + line(hyp + r"=\sqrt{" + leg + "^2+" + cat + "^2}")
        + line(
            hyp
            + r"=\sqrt{"
            + bracket(leg_value)
            + "^2+"
            + bracket(cat_value)
            + "^2}="
            + value(hyp_value)
        )
        + "<p>Применим формулу высоты:</p>"
        + line(height + r"=\frac{" + leg + r"\cdot " + cat + "}{" + hyp + "}")
        + line(
            height
            + r"=\frac{"
            + bracket(leg_value)
            + r"\cdot "
            + bracket(cat_value)
            + "}{"
            + value(hyp_value)
            + "}"
        )
        + line(height + "=" + value(m.answer))
    )
    return parts(proof, calculation)


def _direct_proof(mode):
    from . import (
        adjacent_midpoint_proof,
        box_bisector_cut_proof,
        box_line_projection_proof,
        box_opposite_cut_proof,
        box_parallel_plane_proof,
        box_skew_plane_angle_proof,
        box_transverse_cut_proof,
        concentric_sphere_section_proof,
        cube_extended_skew_proof,
        cube_midpoint_skew_proof,
        cube_parallel_cut_proof,
        cube_projection_plane_proof,
        cylinder_axis_chord_proof,
        cylinder_rectangle_volume_proof,
        hex_pyramid_insphere_proof,
        hexagonal_pyramid_skew_proof,
        perpendicular_triangle_volume_proof,
        prism_endpoint_angle_proof,
        prism_half_volume_proof,
        prism_midpoint_volume_proof,
        prism_oblique_height_proof,
        prism_opposite_plane_angle_proof,
        prism_perpendicular_cut_proof,
        prism_split_projection_proof,
        prism_triangle_projection_proof,
        pyramid_centroid_skew_proof,
        pyramid_face_angle_proof,
        pyramid_inverse_section_proof,
        pyramid_midline_ratio_proof,
        pyramid_midpoint_angle_proof,
        pyramid_midpoint_plane_proof,
        pyramid_midpoint_projection_proof,
        pyramid_midpoint_skew_proof,
        pyramid_parallel_rectangle_proof,
        pyramid_projection_angle_proof,
        reflected_section_proofs,
        rhombus_prism_plane_proof,
        tetra_cut_angle_proof,
        tetra_midpoint_cut_volume_proof,
        tetra_parallel_diagonal_proof,
        tetra_symmetry_projection_proof,
    )

    direct = {
        "concentric_sphere_parallel_section_area": concentric_sphere_section_proof,
        "cylinder_axis_chord_geometry": cylinder_axis_chord_proof,
        "cylinder_chord_rectangle_pyramid_volume": cylinder_rectangle_volume_proof,
        "hexagonal_pyramid_insphere_area": hex_pyramid_insphere_proof,
        "hexagonal_pyramid_skew_angle": hexagonal_pyramid_skew_proof,
        "perpendicular_equilateral_triangle_volume": perpendicular_triangle_volume_proof,
        "triangle_prism_midpoint_pentahedron_volume": prism_midpoint_volume_proof,
        "tetra_midpoint_cut_volume_ratio": tetra_midpoint_cut_volume_proof,
        "triangle_prism_split_edge_projection_angle": prism_split_projection_proof,
        "cube_midpoint_skew_angle": cube_midpoint_skew_proof,
        "cube_extended_skew_distance": cube_extended_skew_proof,
        "pyramid_centroid_skew_distance": pyramid_centroid_skew_proof,
        "triangle_pyramid_midpoint_skew_cosine": pyramid_midpoint_skew_proof,
        "tetra_parallel_midpoint_diagonal_angle": tetra_parallel_diagonal_proof,
        "triangle_prism_line_projection_angle": prism_triangle_projection_proof,
        "symmetric_tetrahedron_line_plane_angle": tetra_symmetry_projection_proof,
        "symmetric_tetrahedron_opposite_edge_distance": tetra_symmetry_projection_proof,
        "triangle_pyramid_parallel_rectangle_distance": pyramid_parallel_rectangle_proof,
        "triangle_pyramid_midpoint_projection_angle": pyramid_midpoint_projection_proof,
        "box_tetrahedron_line_projection_angle": box_line_projection_proof,
        "rectangular_pyramid_proved_altitude_angle": pyramid_projection_angle_proof,
        "triangle_prism_half_volume_angle": prism_half_volume_proof,
        "triangle_pyramid_face_cosine_angle": pyramid_face_angle_proof,
        "tetra_equal_edge_cut_cosine": tetra_cut_angle_proof,
        "cube_projection_plane_angle": cube_projection_plane_proof,
        "box_parallel_plane_angle": box_parallel_plane_proof,
        "rhombus_prism_section_angle": rhombus_prism_plane_proof,
        "box_skew_distance_normal_angle": box_skew_plane_angle_proof,
        "square_prism_opposite_vertex_plane_angle": prism_opposite_plane_angle_proof,
        "triangle_pyramid_midpoint_plane_angle": pyramid_midpoint_plane_proof,
        "box_transverse_ratio_angle": box_transverse_cut_proof,
        "box_transverse_incidence_angle": box_transverse_cut_proof,
        "cube_parallel_cut_angle": cube_parallel_cut_proof,
        "cube_parallel_cut_volume": cube_parallel_cut_proof,
        "square_pyramid_midpoint_plane_angle": pyramid_midpoint_angle_proof,
        "triangle_prism_endpoint_plane_angle": prism_endpoint_angle_proof,
        "box_diagonal_bisector_ratio": box_bisector_cut_proof,
        "box_opposite_section_area": box_opposite_cut_proof,
        "triangle_prism_oblique_height": prism_oblique_height_proof,
        "triangle_prism_perpendicular_area": prism_perpendicular_cut_proof,
        "triangle_prism_perpendicular_height": prism_perpendicular_cut_proof,
        "square_perpendicular_section_ratio": pyramid_inverse_section_proof,
        "pyramid_midline_ratio": pyramid_midline_ratio_proof,
        "square_adjacent_midpoint_area": adjacent_midpoint_proof,
        "reflected_triangle_section_midline": reflected_section_proofs,
        "reflected_square_section_midline": reflected_section_proofs,
    }
    return direct.get(mode)


def render(m, pictures):
    from . import (
        additional_skew_distance,
        axial_and_oblique_prism_distances,
        box_and_prism_section_distances,
        cube_plane_section_model,
        cube_plane_section_proofs,
        cylinder_midheight_distance,
        point_line_spatial_distances,
        prism_diagonal_cut_model,
        prism_diagonal_cut_proof,
        prism_distance_sections,
        prism_midpoint_cut_model,
        prism_midpoint_cut_proof,
        prism_pentagon_cut_model,
        prism_pentagon_cut_proof,
        prism_separation_model,
        prism_separation_proofs,
        prism_similarity_cut_model,
        prism_similarity_cut_proof,
        pyramid_equal_inclination,
        pyramid_midsection_model,
        pyramid_midsection_proofs,
        pyramid_perpendicular_section_model,
        pyramid_perpendicular_section_proof,
        pyramid_section_skew_distances,
        pyramid_vertical_cut_model,
        pyramid_vertical_cut_proof,
        regular_triangle_cut_model,
        regular_triangle_cut_proof,
        right_pyramid_cut_model,
        right_pyramid_cut_proof,
        spatial_altitude_model,
        spatial_altitude_proofs,
        spatial_dihedral_and_bisector,
        spatial_metric_model,
        spatial_metric_proofs,
        spatial_plane_model,
        spatial_plane_proofs,
        spatial_section_model,
        spatial_section_proofs,
        spatial_skew_sections,
        square_pyramid_height_section,
        tetra_distance_pairs,
    )

    proof = _direct_proof(m.mode)
    if proof is not None:
        return proof.render(m, pictures)
    for family, proof in (
        (prism_diagonal_cut_model, prism_diagonal_cut_proof),
        (prism_pentagon_cut_model, prism_pentagon_cut_proof),
        (prism_similarity_cut_model, prism_similarity_cut_proof),
        (prism_midpoint_cut_model, prism_midpoint_cut_proof),
        (regular_triangle_cut_model, regular_triangle_cut_proof),
        (right_pyramid_cut_model, right_pyramid_cut_proof),
        (pyramid_vertical_cut_model, pyramid_vertical_cut_proof),
        (pyramid_perpendicular_section_model, pyramid_perpendicular_section_proof),
        (pyramid_midsection_model, pyramid_midsection_proofs),
        (spatial_section_model, spatial_section_proofs),
        (cube_plane_section_model, cube_plane_section_proofs),
        (spatial_altitude_model, spatial_altitude_proofs),
        (prism_separation_model, prism_separation_proofs),
        (spatial_dihedral_and_bisector, spatial_dihedral_and_bisector),
        (prism_distance_sections, prism_distance_sections),
        (spatial_skew_sections, spatial_skew_sections),
        (square_pyramid_height_section, square_pyramid_height_section),
        (pyramid_section_skew_distances, pyramid_section_skew_distances),
        (axial_and_oblique_prism_distances, axial_and_oblique_prism_distances),
        (cylinder_midheight_distance, cylinder_midheight_distance),
        (pyramid_equal_inclination, pyramid_equal_inclination),
        (box_and_prism_section_distances, box_and_prism_section_distances),
        (point_line_spatial_distances, point_line_spatial_distances),
        (additional_skew_distance, additional_skew_distance),
        (tetra_distance_pairs, tetra_distance_pairs),
        (spatial_plane_model, spatial_plane_proofs),
        (spatial_metric_model, spatial_metric_proofs),
    ):
        if m.mode in family.MODES:
            return proof.render(m, pictures)
    return (
        _pyramid(m, pictures)
        if m.mode == "pyramid_skew_midpoint"
        else _box(m, pictures)
    )
