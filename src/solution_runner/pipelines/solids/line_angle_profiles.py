"""Bind the reviewed parallel-line sine family to the common launcher."""

from ..core.profile_definitions import _profile

PROFILES = (
    _profile(
        "502016",
        "08ef2728-db28-4f45-98b0-27c7f63cc0ba",
        32,
        catalog_snapshot_id="41bc4d03-40cd-4407-8dea-df76e3f47ea8",
        category_key="3",
        theme_title="Призма",
        theme_order_index=5,
        snapshot_theme_id="98ff5171-b3e3-4cce-bd5f-fe60709e8847",
        expected_vertices=None,
        strategy_key=None,
        workflow_kind="content_rule",
        content_rule_key="solid-box-labelled-line-sine",
        rewrite_existing_solution=True,
    ),
    _profile(
        "318474",
        "5d238889-2697-4a55-8c31-700eef058a4e",
        27,
        catalog_snapshot_id="41bc4d03-40cd-4407-8dea-df76e3f47ea8",
        category_key="3",
        theme_title="Прямоугольный параллелепипед",
        theme_order_index=1,
        snapshot_theme_id="44b3d94d-87c2-4c6b-891b-43ef7c133aed",
        expected_vertices=None,
        strategy_key=None,
        workflow_kind="content_rule",
        content_rule_key="solid-box-line-sine",
        rewrite_existing_solution=True,
    ),
)
