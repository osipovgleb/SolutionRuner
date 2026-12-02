"""Pins and exact numeric compatibility for the proof-and-distance methods."""

import json
from dataclasses import replace
from importlib.resources import files

from . import (
    line_projection_sources,
    midpoint_projection_sources,
    prism_cut_sources,
    projection_plane_sources,
    round_solid_sources,
    skew_line_sources,
    volume_section_sources,
)
from .spatial_scene_compatibility import scene_matches

DATA = json.loads(
    files(__package__).joinpath("assets/spatial-distance-sources.json").read_text()
)
RULES = {
    **round_solid_sources.RULES,
    **volume_section_sources.RULES,
    **skew_line_sources.RULES,
    **midpoint_projection_sources.RULES,
    **line_projection_sources.RULES,
    **prism_cut_sources.RULES,
    **projection_plane_sources.RULES,
    "solid-pyramid-midline-ratio": "pyramid_midline_ratio",
    "solid-square-pyramid-perpendicular-section-ratio": "square_perpendicular_section_ratio",
    "solid-triangle-prism-midpoint-section": (
        "triangle_prism_cut_perimeter",
        "triangle_prism_cut_area",
    ),
    "solid-triangle-prism-isosceles-section": (
        "triangle_prism_cut_perimeter",
        "triangle_prism_cut_area",
    ),
    "solid-regular-triangle-edge-point-section": (
        "regular_triangle_center_cut_area",
        "regular_triangle_general_cut_area",
    ),
    "solid-right-pyramid-edge-point-section": "right_triangle_pyramid_cut_area",
    "solid-square-pyramid-vertical-vertex-section": "square_vertical_vertex_area",
    "solid-square-pyramid-adjacent-midpoint-section": "square_adjacent_midpoint_area",
    "solid-triangle-pyramid-vertical-midsection": (
        "triangle_vertical_section_area",
        "triangle_vertical_section_perimeter",
    ),
    "solid-pyramid-reflected-apex-section": (
        "reflected_triangle_section_midline",
        "reflected_square_section_midline",
    ),
    "solid-square-pyramid-centroid-section": "square_median_section_area",
    "solid-triangle-pyramid-perpendicular-section": "triangle_perpendicular_section_area",
    "solid-cube-midplane-volume-distance": (
        "cube_base_plane_distance",
        "cube_vertical_plane_distance",
    ),
    "solid-rectangular-pyramid-parallel-section": "pyramid_parallel_section_height",
    "solid-triangle-pyramid-bisector-section": (
        "triangle_bisector_section_edge",
        "triangle_bisector_section_area",
    ),
    "solid-square-pyramid-parallel-section": (
        "pyramid_parallel_section_area",
        "pyramid_parallel_section_angle",
    ),
    "solid-rectangular-pyramid-altitude": (
        "rectangular_pyramid_distance",
        "rectangular_pyramid_angle",
    ),
    "solid-square-pyramid-midplane": "square_midplane_distance",
    "solid-triangle-pyramid-face-distance": "triangle_face_distance",
    "solid-prism-section-normal": (
        "square_prism_section_distance",
        "triangle_prism_section_distance",
    ),
    "solid-prism-projection-height": "prism_projection_height",
    "solid-pyramid-skew-line-height": "pyramid_skew_height",
    "solid-hexagonal-prism-plane-distance": "hex_prism_distance",
    "solid-tetrahedron-ratio-section": ("ratio_plane_distance", "ratio_plane_angle"),
    "solid-tetrahedron-midpoint-distance": "tetra_midpoint_distance",
    "solid-hexagonal-pyramid-point-line-distance": "hex_vertex_line_distance",
    "solid-prism-plane-symmetry-altitude": "prism_plane_altitude",
    "solid-prism-square-skew-distance": "prism_square_skew",
    "solid-triangle-prism-vertical-face-distance": "prism_vertical_face_distance",
    "solid-triangle-prism-dihedral-length": "prism_dihedral_face_distance",
    "solid-triangle-prism-dihedral-angle": "prism_dihedral_face_distance",
    "solid-cube-face-diagonals-distance": "cube_face_diagonals_distance",
    "solid-cube-extended-skew-distance": "cube_extended_skew_distance",
    "solid-prism-height-feet-dihedral-tangent": "prism_height_feet_dihedral_tangent",
    "solid-isosceles-prism-dihedral-skew-distance": "isosceles_prism_dihedral_skew_distance",
    "solid-equilateral-base-equal-cosine-skew-distance": "equilateral_base_equal_cosine_skew_distance",
    "solid-right-prism-perpendicular-section-distance": "right_prism_perpendicular_section_distance",
    "solid-square-prism-parallel-midpoint-sections-distance": "square_prism_parallel_midpoint_sections_distance",
    "solid-hexagonal-prism-section-skew-distance": "hexagonal_prism_section_skew_distance",
    "solid-rectangular-pyramid-right-diagonal-skew-distance": "rectangular_pyramid_right_diagonal_skew_distance",
    "solid-isosceles-prism-dihedral-skew-distance-vertical-reference": "isosceles_prism_dihedral_skew_distance",
    "solid-vertical-tetrahedron-midpoint-skew-distance-apex-s": "vertical_tetrahedron_midpoint_skew_distance",
    "solid-box-midpoint-parallel-line-plane-distance": "box_midpoint_parallel_line_plane_distance",
    "solid-right-prism-perpendicular-skew-distance-converse": "right_prism_perpendicular_skew_distance",
    "solid-regular-triangle-pyramid-altitude-midpoint-distance": "regular_triangle_pyramid_altitude_midpoint_distance",
    "solid-square-pyramid-height-parallel-section-distance": "square_pyramid_height_parallel_section_distance",
    "solid-rhombus-pyramid-altitude-skew-distance": "rhombus_pyramid_altitude_skew_distance",
    "solid-square-pyramid-midpoint-parallel-section-distance": "square_pyramid_midpoint_parallel_section_distance",
    "solid-hexagonal-prism-axial-section-line-plane-distance": "hexagonal_prism_axial_section_line_plane_distance",
    "solid-oblique-triangular-prism-vertical-diagonal-distance": "oblique_triangular_prism_vertical_diagonal_distance",
    "solid-cylinder-midheight-skew-line-distance": "cylinder_midheight_skew_line_distance",
    "solid-vertical-tetrahedron-midpoint-skew-distance-projected": "vertical_tetrahedron_midpoint_skew_distance",
    "solid-rectangular-pyramid-vertical-edge-length": "rectangular_pyramid_vertical_edge_length",
    "solid-tetrahedron-equal-inclination-skew-distance": "tetrahedron_equal_inclination_skew_distance",
    "solid-cube-two-edge-midpoints-skew-distance": "cube_two_edge_midpoints_skew_distance",
    "solid-stacked-triangular-prism-midpoint-section-distance": "stacked_triangular_prism_midpoint_section_distance",
    "solid-right-isosceles-prism-perpendicular-midpoint-skew-distance": "right_isosceles_prism_perpendicular_midpoint_skew_distance",
    "solid-hexagonal-prism-sphere-point-line-distance": "hexagonal_prism_sphere_point_line_distance",
    "solid-regular-tetrahedron-median-plane-point-line-distance": "regular_tetrahedron_median_plane_point_line_distance",
    "solid-square-pyramid-opposite-vertex-point-line-distance": "square_pyramid_opposite_vertex_point_line_distance",
    "solid-box-alternating-tetrahedron-point-line-distance": "box_alternating_tetrahedron_point_line_distance",
    "solid-cube-midpoint-triangle-point-line-distance": "cube_midpoint_triangle_point_line_distance",
    "solid-cube-midpoint-point-plane-and-line-distance": "cube_midpoint_point_plane_and_line_distance",
    "solid-extended-triangular-prism-skew-distance": "extended_triangular_prism_skew_distance",
    "solid-vertical-tetrahedron-midpoint-skew-distance": "vertical_tetrahedron_midpoint_skew_distance",
    "solid-reflected-square-pyramid-plane-distance": "reflected_square_pyramid_plane_distance",
    "solid-tetrahedron-edge-angle-distance": "tetra_edge_angle_distance",
    "solid-tetrahedron-bisector-section-distance": "tetra_bisector_section_distance",
    "solid-square-pyramid-parallel-face-distance": "square_pyramid_parallel_face_distance",
    "solid-cube-face-centres-distance": "cube_face_centres_distance",
    "solid-cube-parallel-plane-distance": "cube_parallel_plane_distance",
    "solid-box-perpendicular-line-distance": "box_perpendicular_line_distance",
    "solid-pyramid-centroid-skew-distance": "pyramid_centroid_skew_distance",
    "solid-regular-prism-midpoint-skew-distance": "regular_prism_midpoint_skew_distance",
    "solid-regular-tetrahedron-midpoint-skew-distance": "regular_tetrahedron_midpoint_skew_distance",
    "solid-right-prism-perpendicular-skew-distance": "right_prism_perpendicular_skew_distance",
    "solid-symmetric-tetrahedron-opposite-edge-distance": "symmetric_tetrahedron_opposite_edge_distance",
    "solid-pyramid-skew-midpoint-distance": "pyramid_skew_midpoint",
    "solid-box-altitude-distance-comparison": "box_altitude_comparison",
}
PARENTS = {
    rule: (primary, tuple(tuple(f) for f in figures), digest)
    for rule, (primary, figures, digest) in DATA["parents"].items()
}
PUBLISHED_PARENTS = {
    rule: (primary, tuple(tuple(f) for f in figures), digest)
    for rule, (primary, figures, digest) in DATA["published_parents"].items()
}
SOURCES = {
    source: (entry["canonical"], entry["sha256"])
    for source, entry in DATA["figures"].items()
}


def modes(entry):
    return entry.get("modes") or (entry["mode"],)


def slots(entry):
    return tuple(entry.get("slots") or (entry["slot"],))


MODE_SOURCES = {
    mode: tuple(
        source for source, entry in DATA["figures"].items() if mode in modes(entry)
    )
    for allowed in RULES.values()
    for mode in ((allowed,) if isinstance(allowed, str) else allowed)
}
GENERATED_MODES = {
    "square_pyramid_height_parallel_section_distance",
    "tetrahedron_equal_inclination_skew_distance",
    "square_pyramid_parallel_face_distance",
    "right_prism_perpendicular_section_distance",
    "hexagonal_prism_axial_section_line_plane_distance",
    "stacked_triangular_prism_midpoint_section_distance",
    "triangle_prism_split_edge_projection_angle",
    "triangle_pyramid_midpoint_skew_cosine",
    "symmetric_tetrahedron_line_plane_angle",
    "box_tetrahedron_line_projection_angle",
    "rectangular_pyramid_angle",
    "box_parallel_plane_angle",
    "trapezoid_prism_pentagon_area",
    "regular_triangle_general_cut_area",
    "box_altitude_comparison",
    "hex_vertex_line_distance",
    "ratio_plane_distance",
}

ROLES = {
    **round_solid_sources.ROLES,
    **volume_section_sources.ROLES,
    **skew_line_sources.ROLES,
    **midpoint_projection_sources.ROLES,
    **line_projection_sources.ROLES,
    **prism_cut_sources.ROLES,
    **projection_plane_sources.ROLES,
    "prism_vertical_face_distance": (
        ("solution", "image_1", "c36d338d-c679-4111-8e7a-3ea3dcd8dfa2"),
    ),
    "prism_dihedral_face_distance": (
        ("solution", "image_1", "686ccaa0-af41-4b19-9066-2cde70168bb8"),
    ),
    "cube_face_diagonals_distance": (
        ("solution", "image_1", "387c1df2-0ba7-4919-967b-182b412dcf64"),
        ("solution", "image_2", "71d6e275-4b91-4c19-934b-0d636b05cf84"),
    ),
    "cube_extended_skew_distance": (
        ("solution", "image_1", "5b450dd5-4d8a-4ab1-9803-2e0f7f044c24"),
        ("solution", "image_2", "8baf94ef-666d-4254-b6f4-10f996733b57"),
        ("solution", "image_3", "4c5ac41b-1225-4374-9e28-d39a16ace970"),
        ("solution", "image_4", "8654b3b7-1683-4976-af26-fcb1c594d93c"),
    ),
    "prism_height_feet_dihedral_tangent": (
        ("solution", "image_1", "35e32b88-b164-4298-b9f7-07acea66a1ef"),
    ),
    "isosceles_prism_dihedral_skew_distance": (
        ("solution", "image_1", "060e579d-9854-4bf2-973c-6b0ef0c4d0f3"),
    ),
    "equilateral_base_equal_cosine_skew_distance": (
        ("solution", "image_1", "92ac48f2-d215-4065-95af-de14f5543ff0"),
    ),
    "right_prism_perpendicular_section_distance": (
        ("solution", "image_1", "6f3a3455-8a06-4270-9a54-6c9b703d3628"),
        ("solution", "image_2", "f2a7eda6-c573-42c5-9403-c7a4e042fdb5"),
    ),
    "square_prism_parallel_midpoint_sections_distance": (
        ("solution", "image_1", "bf9fa64f-b053-4c19-ab2e-0b5f6899e6fe"),
        ("solution", "image_2", "bcf67dfb-3009-4468-85c8-8c82163bb3fd"),
    ),
    "hexagonal_prism_section_skew_distance": (
        ("solution", "image_1", "2106007b-0c9b-42b6-bb9d-408d3eebe787"),
        ("solution", "image_2", "52944d57-fd04-45ed-b482-2fccb064c093"),
    ),
    "rectangular_pyramid_right_diagonal_skew_distance": (
        ("solution", "image_1", "89461430-cbd0-40b6-9a47-4ab7c97663a1"),
    ),
    "box_midpoint_parallel_line_plane_distance": (
        ("solution", "image_1", "a784e920-bdfa-4b01-b183-13769be36e6f"),
    ),
    "regular_triangle_pyramid_altitude_midpoint_distance": (
        ("solution", "image_1", "5931eb30-b485-4073-8ae6-461e80abec10"),
    ),
    "square_pyramid_height_parallel_section_distance": (
        ("solution", "image_1", "a3df7697-a633-423f-808f-c3b69543f665"),
    ),
    "rhombus_pyramid_altitude_skew_distance": (
        ("solution", "image_1", "748cc748-6129-408b-8f11-6acb37f1042a"),
        ("solution", "image_2", "fadc7f96-e318-4843-9e1c-1e6b44e71ab6"),
    ),
    "square_pyramid_midpoint_parallel_section_distance": (
        ("solution", "image_1", "bc04a4b7-df9c-4023-9c8f-59bf8368151f"),
    ),
    "hexagonal_prism_axial_section_line_plane_distance": (
        ("solution", "image_1", "c1e2a6ee-c44e-4c08-99c3-91b1d3051616"),
        ("solution", "image_2", "3302b9dc-3ceb-41a1-9ebd-844eb1073969"),
    ),
    "oblique_triangular_prism_vertical_diagonal_distance": (
        ("solution", "image_1", "d8869429-d8cc-4cc5-9b48-b0ad23fa61d4"),
    ),
    "cylinder_midheight_skew_line_distance": (
        ("solution", "image_1", "be288776-d0ff-4816-80b7-a897c6d237ed"),
    ),
    "rectangular_pyramid_vertical_edge_length": (
        ("solution", "image_1", "9eca906a-45c7-44bd-a16e-e38f02c22f1c"),
    ),
    "tetrahedron_equal_inclination_skew_distance": (
        ("solution", "image_1", "11bb7df3-7479-4c26-9c9b-65d50162ccc5"),
    ),
    "cube_two_edge_midpoints_skew_distance": (
        ("solution", "image_1", "f80c1c08-052c-47b1-97f6-f4d3109059ed"),
        ("solution", "image_2", "2e00c079-fa20-4aa5-bbdd-878c4894c7d7"),
    ),
    "stacked_triangular_prism_midpoint_section_distance": (
        ("solution", "image_1", "14029817-8750-420d-9ac4-baec3d772c80"),
        ("solution", "image_2", "2705e023-4824-41a5-a768-c10816e5767d"),
    ),
    "right_isosceles_prism_perpendicular_midpoint_skew_distance": (
        ("solution", "image_1", "6f530aef-bb75-4d60-815a-613e9a17ad04"),
    ),
    "hexagonal_prism_sphere_point_line_distance": (
        ("solution", "image_1", "1602ef03-d2e9-4c7b-b2a4-9d1f3a20e743"),
    ),
    "regular_tetrahedron_median_plane_point_line_distance": (
        ("solution", "image_1", "4ace090d-a87c-427e-b8c5-26f8697b48a9"),
    ),
    "square_pyramid_opposite_vertex_point_line_distance": (
        ("solution", "image_1", "b871cbce-6c8c-462c-975a-21cc4a44fa4c"),
    ),
    "box_alternating_tetrahedron_point_line_distance": (
        ("solution", "image_1", "0771e48a-f32b-4b83-a6d9-4bd525f4b352"),
    ),
    "cube_midpoint_triangle_point_line_distance": (
        ("solution", "image_1", "8567f20b-066d-4a33-9812-c4b378d15fa3"),
        ("solution", "image_2", "52326801-42db-4580-8155-a99731d6f873"),
    ),
    "cube_midpoint_point_plane_and_line_distance": (
        ("solution", "image_1", "228841e7-e436-47f9-80d1-becc6b9b98a2"),
        ("solution", "image_2", "01b1f7f2-3d29-4b8b-b6ae-795d7a332923"),
    ),
    "extended_triangular_prism_skew_distance": (
        ("solution", "image_1", "e2db4760-5ed0-469e-98e9-9b4fff756630"),
    ),
    "vertical_tetrahedron_midpoint_skew_distance": (
        ("solution", "image_1", "c7445951-3653-4196-ae62-0e9c8cd892a7"),
    ),
    "reflected_square_pyramid_plane_distance": (
        ("solution", "image_1", "ba998251-3559-4cc5-a40e-e9d9905b2f84"),
    ),
    "tetra_edge_angle_distance": (
        ("solution", "image_1", "746479e3-e903-4f17-8d29-c9f93363b9f4"),
    ),
    "tetra_bisector_section_distance": (
        ("solution", "image_2", "22c23fa5-74ef-466b-bd62-ca942a065a39"),
    ),
    "square_pyramid_parallel_face_distance": (
        ("solution", "image_1", "4455aa3d-6618-42e7-a8ec-9cc33dab3357"),
    ),
    "cube_face_centres_distance": (
        ("solution", "image_1", "2664debc-cf4c-44e0-b412-bc3e6190df5c"),
        ("solution", "image_2", "3b6ba36f-820f-45cf-b450-025d5ae9454d"),
    ),
    "cube_parallel_plane_distance": (
        ("solution", "image_1", "193d2805-761d-4e75-af9d-9f32d782735d"),
    ),
    "box_perpendicular_line_distance": (
        ("solution", "image_1", "463f7b12-9a68-4aa2-b212-0260738b77af"),
        ("solution", "image_2", "95e04ea5-063d-485b-b841-a9c6e5770cbf"),
    ),
    "pyramid_centroid_skew_distance": (
        ("solution", "image_1", "2073a8f2-414a-4c74-a0ca-f06c4a3a6705"),
        ("solution", "image_2", "fa20d145-54fe-4523-bf9d-c8929bc307ef"),
    ),
    "regular_prism_midpoint_skew_distance": (
        ("solution", "image_1", "36904066-490b-49a4-a4bf-0f0616d719b1"),
        ("solution", "image_2", "d0ad08b7-f073-4ee8-8238-a474db5f0433"),
        ("solution", "image_3", "9e9f5e16-66a1-4484-8d93-519062c4188c"),
        ("solution", "image_4", "ef5ddc01-50bf-44f6-98e0-83ae281b18e7"),
    ),
    "regular_tetrahedron_midpoint_skew_distance": (
        ("solution", "image_1", "80de804f-8df5-4ada-adde-a10e51896c95"),
        ("solution", "image_2", "1eec8224-da49-4ab2-b264-fe38db893a13"),
    ),
    "right_prism_perpendicular_skew_distance": (
        ("solution", "image_1", "0297dce0-a6b8-4b1c-b9b0-538d2463a748"),
        ("solution", "image_2", "34a85d75-7ef8-40fe-a38d-b9fcae332b4b"),
    ),
    "symmetric_tetrahedron_opposite_edge_distance": (
        ("solution", "image_1", "1ddb0c5c-c605-4a21-9e49-ade374a1672a"),
    ),
    "pyramid_midline_ratio": (
        ("solution", "image_1", "cb43c350-1e5c-4ce3-b113-8cfb8cdcc85c"),
    ),
    "square_perpendicular_section_ratio": (
        ("solution", "image_1", "99e7eb5f-b4ab-4624-97a3-84c0934a9ae8"),
    ),
    "triangle_prism_cut_area": (
        ("solution", "image_1", "95226592-07f1-44c7-acc0-8c9992142ee5"),
    ),
    "triangle_prism_cut_perimeter": (
        ("solution", "image_1", "95226592-07f1-44c7-acc0-8c9992142ee5"),
    ),
    "regular_triangle_center_cut_area": (
        ("solution", "image_1", "337c2a16-2990-4871-a0ce-7265f8ca9a9d"),
    ),
    "regular_triangle_general_cut_area": (
        ("solution", "image_1", "337c2a16-2990-4871-a0ce-7265f8ca9a9d"),
    ),
    "right_triangle_pyramid_cut_area": (
        ("solution", "image_1", "a94b39f0-a763-427c-b5f5-48bfafb3d3d6"),
    ),
    "square_vertical_vertex_area": (
        ("solution", "image_1", "29df316f-7cb6-4aa0-b1f8-f0e5cc489697"),
    ),
    "square_adjacent_midpoint_area": (
        ("solution", "image_1", "737cbb00-8786-4ec3-a18c-8b050c7ab81e"),
    ),
    "triangle_vertical_section_area": (
        ("solution", "image_1", "6ceb8276-18bf-4e14-bf44-a2386fc9d27d"),
    ),
    "triangle_vertical_section_perimeter": (
        ("solution", "image_1", "61bfd4b0-ffdc-44b6-9a80-94e242b9ae24"),
        ("solution", "image_2", "c6a69951-f685-445a-a71d-35391b649d8d"),
    ),
    "reflected_triangle_section_midline": (
        ("solution", "image_1", "2e526a67-1049-4f21-b7a6-8f593ed97c6d"),
    ),
    "reflected_square_section_midline": (
        ("solution", "image_1", "0bcf83c6-133d-4245-8170-c9b5d153fb68"),
    ),
    "square_median_section_area": (
        ("solution", "image_1", "5e419167-6d4e-4098-bddd-9fd5345e49b8"),
    ),
    "triangle_perpendicular_section_area": (
        ("solution", "image_1", "27f83f0e-09f6-4361-9f69-3c3e0233f1ce"),
    ),
    "cube_base_plane_distance": (
        ("solution", "image_1", "554860bc-05fd-4543-a1a5-033b62595aaf"),
        ("solution", "image_2", "a0825224-ae99-467c-8821-f211cdd4f66d"),
    ),
    "cube_vertical_plane_distance": (
        ("solution", "image_1", "b71f92af-059b-431f-86e5-210da544f331"),
        ("solution", "image_2", "d1ee9696-4e38-4ef0-9634-f685fa36446b"),
    ),
    "pyramid_parallel_section_height": (
        ("solution", "image_1", "83267fa9-e42c-43a6-8954-fcbd9451ab25"),
    ),
    "triangle_bisector_section_edge": (
        ("solution", "image_1", "fa6eb3eb-f0aa-4db0-ad43-b80685420ef9"),
    ),
    "triangle_bisector_section_area": (
        ("solution", "image_1", "fa6eb3eb-f0aa-4db0-ad43-b80685420ef9"),
    ),
    "pyramid_parallel_section_area": (
        ("solution", "image_1", "b0161b2a-665d-4e9d-8da8-49431e26eeac"),
        ("solution", "image_2", "b062f3b9-4d51-4cd9-9b17-05ec47180101"),
    ),
    "pyramid_parallel_section_angle": (
        ("solution", "image_1", "ff8131d0-eddf-40d3-ab66-d2c57ea797f1"),
    ),
    "rectangular_pyramid_distance": (
        ("solution", "image_1", "38d4bcc9-4139-426b-aadd-a55612638acd"),
    ),
    "rectangular_pyramid_angle": (
        ("solution", "image_1", "66526bdf-211e-4a30-8e65-3f13ce943532"),
    ),
    "square_midplane_distance": (
        ("solution", "image_1", "7e5eabca-f3fc-4bfb-b6a3-a48775d6b33d"),
    ),
    "triangle_face_distance": (
        ("solution", "image_1", "f8485d85-4f02-4a3b-b3b8-750be3b499ed"),
    ),
    "square_prism_section_distance": (
        ("solution", "image_1", "ce166516-5e3d-42c1-be4e-0fc07104c4fd"),
        ("solution", "image_2", "5fbbe405-465a-40ed-9a14-c4f65f363e67"),
    ),
    "triangle_prism_section_distance": (
        ("solution", "image_1", "50282a94-50ed-43ef-978b-cf588e729eb8"),
        ("solution", "image_2", "42646b8c-2500-46f0-ab75-7b21e691d63d"),
    ),
    "prism_projection_height": (
        ("solution", "image_1", "998c63f7-b9eb-4cf0-9724-d5963101e87d"),
    ),
    "pyramid_skew_height": (
        ("solution", "image_1", "7961e813-abe2-4665-bfb3-458586d658af"),
    ),
    "hex_prism_distance": (
        ("solution", "image_1", "47fb6f56-165b-40e5-9374-398da1181862"),
        ("solution", "image_2", "91162f76-b15f-48c4-99c6-d90ac473c71e"),
    ),
    "ratio_plane_distance": (
        ("solution", "image_1", "347eebde-bcea-4a26-82e2-c4d2706cb665"),
    ),
    "ratio_plane_angle": (
        ("solution", "image_1", "3bb014eb-a647-4acc-8ada-d83a1afc2a2d"),
    ),
    "tetra_midpoint_distance": (
        ("solution", "image_1", "0a3e798d-87fb-4252-ad25-90fd23341788"),
    ),
    "hex_vertex_line_distance": (
        ("solution", "image_1", "53d5a0fe-92ff-4f89-824b-742396ce61dc"),
    ),
    "prism_plane_altitude": (
        ("solution", "image_1", "899d2fbf-54d9-4d31-847d-7e9e6242ee0b"),
    ),
    "prism_square_skew": (
        ("solution", "image_1", "8a9c6676-fa04-4271-a557-ccf630c55a82"),
        ("solution", "image_2", "49c3c8ca-95e7-4db4-80e3-981300897954"),
    ),
    "pyramid_skew_midpoint": (
        ("solution", "image_1", "16d52d78-d4d3-43e0-9ab5-ea217c799774"),
        ("solution", "image_2", "8a358169-39ce-4e35-bdba-78122985875f"),
    ),
    "box_altitude_comparison": (
        ("solution", "image_1", "dfdd3600-d13b-435b-a4fc-3623ec28af6c"),
    ),
}


def compatible(model, source, role, slot):
    entry = DATA["figures"].get(source)
    if (
        not entry
        or role != "solution"
        or model.mode not in modes(entry)
        or slot not in slots(entry)
    ):
        return False
    return scene_matches(model, entry, slot)


def reviewed_model(model, assets, *, preferred_sources=(), parent_method_sources=()):
    reviewed = round_solid_sources.reviewed_model(
        model, assets, parent_method_sources, DATA["figures"]
    )
    if reviewed is not None:
        return reviewed
    reviewed = line_projection_sources.reviewed_model(model, assets, preferred_sources)
    if reviewed is not None:
        return reviewed
    for family in (projection_plane_sources, prism_cut_sources):
        reviewed = family.reviewed_model(model, assets)
        if reviewed is not None:
            return reviewed
    if model.mode == "square_perpendicular_section_ratio":
        purposes = {
            key: DATA["figures"][asset["asset_id"]]["purpose"]
            for key, asset in assets.items()
        }
        coordinate = next(
            (key for key, purpose in purposes.items() if purpose == "coordinate"), ""
        )
        main = next(
            (key for key, purpose in purposes.items() if purpose == "geometric"),
            "image_2" if coordinate else "image_1",
        )
        if main == "image_2":
            coordinate = "image_1"
        return replace(
            model, symbols={"main_slot": main, "coordinate_slot": coordinate}
        )
    if model.mode == "regular_triangle_center_cut_area":
        return replace(
            model,
            symbols=model.symbols
            | {"second_figure": "yes" if "image_2" in assets else "no"},
        )
    if model.mode == "square_vertical_vertex_area":
        source = assets["image_1"]["asset_id"] if "image_1" in assets else None
        entry = DATA["figures"].get(source, {})
        method = entry.get("method", "base_intersection")
        if {"image_2", "image_3"} & set(assets):
            method = "coincident_feet"
        return replace(model, symbols={"method": method})
    if model.mode in {
        "square_prism_section_distance",
        "triangle_prism_section_distance",
    }:
        source = assets["image_1"]["asset_id"] if "image_1" in assets else None
        entry = DATA["figures"].get(source)
        return replace(model, symbols=entry["symbols"] if entry else {})
    if model.mode != "ratio_plane_distance":
        return model
    source = assets["image_1"]["asset_id"] if "image_1" in assets else None
    entry = DATA["figures"].get(source)
    method = entry["method"] if entry and "method" in entry else "perpendicular"
    if "image_2" in assets:
        method = "cross_section"
    return replace(model, symbols={"method": method})


def roles(model):
    selected = round_solid_sources.roles(model)
    if selected is not None:
        return selected
    selected = volume_section_sources.roles(model)
    if selected is not None:
        return selected
    selected = skew_line_sources.roles(model)
    if selected is not None:
        return selected
    selected = midpoint_projection_sources.roles(model)
    if selected is not None:
        return selected
    selected = line_projection_sources.roles(model)
    if selected is not None:
        return selected
    for family in (projection_plane_sources, prism_cut_sources):
        selected = family.roles(model)
        if selected is not None:
            return selected
    if (
        model.mode in {"triangle_prism_cut_area", "triangle_prism_cut_perimeter"}
        and model.names[0] == "prove"
    ):
        source = (
            "01277d90-1f23-4c8e-9feb-a6d547735324"
            if model.names[2] == "prime"
            else "de08da4f-ac3b-4c9b-9164-3ae9dd185f30"
            if model.names[1] == "AC"
            else "5c9be4e5-85bb-45ca-a67a-d1ace6aff3b7"
        )
        return (("solution", "image_1", source),)
    if model.mode == "square_perpendicular_section_ratio":
        main = model.symbols.get("main_slot", "image_1")
        coordinate = model.symbols.get("coordinate_slot", "")
        return (("solution", main, "99e7eb5f-b4ab-4624-97a3-84c0934a9ae8"),) + (
            (("solution", coordinate, "4c869b58-431f-4ac6-a112-5bb6d4c0535d"),)
            if coordinate
            else ()
        )
    if (
        model.mode == "regular_triangle_center_cut_area"
        and model.symbols.get("second_figure") == "yes"
    ):
        return ROLES[model.mode] + (
            ("solution", "image_2", "63b47e31-9870-4d83-9399-a8494aea696e"),
        )
    if model.mode == "right_triangle_pyramid_cut_area":
        if model.names[0] == "A":
            return (("solution", "image_1", "464b6896-fc0d-48f4-9559-37592ae5c2f1"),)
        if model.names[1] == "F":
            return (
                ("solution", "image_1", "5a48ce74-492a-4a7e-b6cc-27f9cde8f02f"),
                ("solution", "image_2", "fb9cfe5f-aff1-440f-90c3-fa43f0ff034a"),
            )
    if (
        model.mode == "square_vertical_vertex_area"
        and model.symbols.get("method") == "coincident_feet"
    ):
        return (
            ("solution", "image_1", "1c6739bb-63b8-419b-a911-d443bc53f196"),
            ("solution", "image_2", "4f04ca73-822f-4a2e-8b8e-7db35b690865"),
            ("solution", "image_3", "d314c176-dae2-444c-8e09-43d0a172f4f6"),
        )
    if model.mode == "square_adjacent_midpoint_area":
        for source in MODE_SOURCES[model.mode]:
            if "squares" in DATA["figures"][source] and compatible(
                model, source, "solution", "image_1"
            ):
                return (("solution", "image_1", source),)
    if (
        model.mode == "triangle_prism_section_distance"
        and model.symbols.get("section_layout") == "midpoints"
    ):
        return ROLES[model.mode][:1]
    if (
        model.mode == "ratio_plane_distance"
        and model.symbols.get("method") == "cross_section"
    ):
        return (
            ("solution", "image_1", "3bb014eb-a647-4acc-8ada-d83a1afc2a2d"),
            ("solution", "image_2", "5a015c60-a807-463f-a5d0-497b80f85aa9"),
        )
    if model.mode == "right_prism_perpendicular_skew_distance" and model.names == (
        "converse",
    ):
        return (("solution", "image_1", "b9f28d0f-3ed2-4969-9ced-565fb6a304d8"),)
    return ROLES[model.mode]


def allowed_keys(mode):
    return {
        slot for source in MODE_SOURCES[mode] for slot in slots(DATA["figures"][source])
    }


def with_symbols(model, source):
    entry = DATA["figures"].get(source, {})
    return replace(model, symbols=model.symbols | entry.get("symbols", {}))


def preferred_parent_sources(assets):
    preferred = []
    for asset in assets:
        source = asset["source_asset_id"]
        entry = DATA["figures"].get(source)
        if entry is not None and entry.get("prefer_parent"):
            preferred.append(source)
    return tuple(preferred)
