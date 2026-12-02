"""Declarations for the function-graph domain."""

from ..core.handlers import HandlerSpec

HANDLERS = tuple(
    HandlerSpec(
        key=f"hyperbola-shift-{mode}",
        target="solution_runner.pipelines.function_graphs.hyperbola:build_context_repair_plan",
        inputs=(
            ("condition_asset_bytes", "condition_asset_bytes"),
            ("current_asset_content_type", "current_asset_content_type"),
        ),
        options=(("mode", mode.removeprefix("horizontal-")),)
        + ((("horizontal_model", True),) if mode.startswith("horizontal-") else ()),
        requires_parent_condition_asset=False,
        inspect_current_asset_type=True,
        requires_condition_asset_download=True,
        allow_non_svg_condition_asset=True,
        asset_selector="solution_runner.pipelines.function_graphs.diagrams:required_assets",
    )
    for mode in ("value", "argument", "horizontal-value", "horizontal-argument")
)


HANDLERS += (
    HandlerSpec(
        key="hyperbola-shift-fractional-coefficient",
        target="solution_runner.pipelines.function_graphs.fractional_hyperbola:build_context_repair_plan",
        inputs=(
            ("condition_asset_bytes", "condition_asset_bytes"),
            ("current_asset_content_type", "current_asset_content_type"),
        ),
        requires_parent_condition_asset=False,
        inspect_current_asset_type=True,
        requires_condition_asset_download=True,
        asset_selector="solution_runner.pipelines.function_graphs.fractional_hyperbola:required_assets",
    ),
)

HANDLERS += (
    HandlerSpec(
        key="hyperbola-unshifted-value",
        target="solution_runner.pipelines.function_graphs.unshifted_hyperbola:build_context_repair_plan",
        inputs=(
            ("condition_asset_bytes", "condition_asset_bytes"),
            ("current_asset_content_type", "current_asset_content_type"),
        ),
        requires_parent_condition_asset=False,
        inspect_current_asset_type=True,
        requires_condition_asset_download=True,
        allow_non_svg_condition_asset=True,
        asset_selector="solution_runner.pipelines.function_graphs.unshifted_hyperbola:required_assets",
    ),
)


HANDLERS += (
    HandlerSpec(
        key="linear-function-graph",
        target="solution_runner.pipelines.function_graphs.linear_models:build_context_repair_plan",
        inputs=(
            ("condition_asset_bytes", "condition_asset_bytes"),
            ("current_asset_content_type", "current_asset_content_type"),
            ("generated_solution_assets", "generated_solution_assets"),
        ),
        requires_parent_condition_asset=False,
        inspect_current_asset_type=True,
        requires_condition_asset_download=True,
        allow_non_svg_condition_asset=True,
        diagram_builder="solution_runner.pipelines.function_graphs.linear_models:diagram_specs",
        diagram_builder_uses_condition_bytes=True,
    ),
)


HANDLERS += (
    HandlerSpec(
        key="quadratic-function-graph",
        target="solution_runner.pipelines.function_graphs.parabola_models:build_context_repair_plan",
        inputs=(
            ("condition_asset_bytes", "condition_asset_bytes"),
            ("current_asset_content_type", "current_asset_content_type"),
        ),
        requires_parent_condition_asset=False,
        inspect_current_asset_type=True,
        requires_condition_asset_download=True,
    ),
)


HANDLERS += (
    HandlerSpec(
        key="square-root-function-graph",
        target="solution_runner.pipelines.function_graphs.root_graph:build_context_repair_plan",
        inputs=(
            ("condition_asset_bytes", "condition_asset_bytes"),
            ("current_asset_content_type", "current_asset_content_type"),
        ),
        requires_parent_condition_asset=False,
        inspect_current_asset_type=True,
        requires_condition_asset_download=True,
    ),
)


HANDLERS += (
    HandlerSpec(
        key="exponential-logarithmic-function-graph",
        target="solution_runner.pipelines.function_graphs.explog_models:build_context_repair_plan",
        inputs=(
            ("condition_asset_bytes", "condition_asset_bytes"),
            ("current_asset_content_type", "current_asset_content_type"),
            ("generated_solution_assets", "generated_solution_assets"),
        ),
        requires_parent_condition_asset=False,
        inspect_current_asset_type=True,
        requires_condition_asset_download=True,
        diagram_builder="solution_runner.pipelines.function_graphs.explog_models:diagram_specs",
        diagram_builder_uses_condition_bytes=True,
    ),
)


HANDLERS += (
    HandlerSpec(
        key="trigonometric-function-graph",
        target="solution_runner.pipelines.function_graphs.trig_graph:build_context_repair_plan",
        inputs=(
            ("condition_asset_bytes", "condition_asset_bytes"),
            ("current_asset_content_type", "current_asset_content_type"),
        ),
        requires_parent_condition_asset=False,
        inspect_current_asset_type=True,
        requires_condition_asset_download=True,
    ),
)


HANDLERS += (
    HandlerSpec(
        key="mixed-function-intersection",
        target="solution_runner.pipelines.function_graphs.mixed_models:build_context_repair_plan",
        inputs=(
            ("condition_asset_bytes", "condition_asset_bytes"),
            ("current_asset_content_type", "current_asset_content_type"),
        ),
        requires_parent_condition_asset=False,
        inspect_current_asset_type=True,
        requires_condition_asset_download=True,
        allow_non_svg_condition_asset=True,
    ),
)
