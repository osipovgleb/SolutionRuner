"""Explicit handler declarations; adding a group needs no runtime branch."""

from solution_runner.pipelines.core.handlers import HandlerSpec

HANDLERS = (
    HandlerSpec(
        "vector-27663-coordinate-length",
        "solution_runner.pipelines.vectors.vector_length_planner:build_repair_plan",
        inputs=(
            ("parent_condition_asset_id", "parent_asset_id"),
            ("parent_solution_html", "parent_solution_html"),
            ("current_asset_content_type", "current_asset_content_type"),
        ),
        requires_parent_condition_asset=False,
    ),
    HandlerSpec(
        "vector-27707-rectangle-diagonal-length",
        "solution_runner.pipelines.vectors.rectangle_diagonal_planner:build_repair_plan",
        inputs=(
            ("parent_condition_asset_id", "parent_asset_id"),
            ("parent_solution_html", "parent_solution_html"),
            ("current_asset_content_type", "current_asset_content_type"),
        ),
        inspect_current_asset_type=True,
    ),
    HandlerSpec(
        "vector-27708-rectangle-vector-sum-length",
        "solution_runner.pipelines.vectors.rectangle_vector_sum_planner:build_repair_plan",
        inputs=(
            ("parent_condition_asset_id", "parent_asset_id"),
            ("parent_solution_html", "parent_solution_html"),
            ("current_asset_content_type", "current_asset_content_type"),
        ),
        inspect_current_asset_type=True,
    ),
    HandlerSpec(
        "vector-27718-rhombus-diagonal-difference",
        "solution_runner.pipelines.vectors.planner:build_repair_plan",
        inputs=(
            ("parent_condition_asset_id", "parent_asset_id"),
            ("parent_solution_html", "parent_solution_html"),
            ("current_asset_content_type", "current_asset_content_type"),
        ),
        inspect_current_asset_type=True,
    ),
)

HANDLERS += (
    HandlerSpec(
        "vector-grid-triangle-dot-product",
        "solution_runner.pipelines.vectors.grid_triangles:build_context_repair_plan",
        inputs=(
            ("condition_asset_bytes", "condition_asset_bytes"),
            ("generated_solution_assets", "generated_solution_assets"),
        ),
        asset_selector="solution_runner.pipelines.vectors.grid_triangles:required_assets",
        diagram_builder="solution_runner.pipelines.vectors.grid_triangles:diagram_specs",
        requires_parent_condition_asset=False,
        requires_condition_asset_download=True,
    ),
    HandlerSpec(
        "vector-geometric-operations",
        "solution_runner.pipelines.vectors.geometric:build_context_repair_plan",
        asset_selector="solution_runner.pipelines.vectors.geometric:required_assets",
        requires_parent_condition_asset=False,
    ),
    HandlerSpec(
        "vector-rectangle-coordinates",
        "solution_runner.pipelines.vectors.rectangle_coordinates:build_context_repair_plan",
        requires_parent_condition_asset=False,
    ),
    HandlerSpec(
        "vector-diagram-operations",
        "solution_runner.pipelines.vectors.coordinate_diagrams:build_context_repair_plan",
        inputs=(("condition_asset_bytes", "condition_asset_bytes"),),
        requires_parent_condition_asset=False,
        requires_condition_asset_download=True,
        allow_non_svg_condition_asset=True,
    ),
    HandlerSpec(
        "vector-coordinate-operations",
        "solution_runner.pipelines.vectors.coordinates:build_context_repair_plan",
        requires_parent_condition_asset=False,
    ),
)

HANDLERS += (
    HandlerSpec(
        "vector-metric-relations",
        "solution_runner.pipelines.vectors.metric_relations:build_context_repair_plan",
        requires_parent_condition_asset=False,
    ),
)

HANDLERS += (
    HandlerSpec(
        "vector-endpoint-coordinates",
        "solution_runner.pipelines.vectors.endpoints:build_context_repair_plan",
        inputs=(("generated_solution_assets", "generated_solution_assets"),),
        diagram_builder="solution_runner.pipelines.vectors.endpoints:diagram_specs",
        requires_parent_condition_asset=False,
    ),
)
