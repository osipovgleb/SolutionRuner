"""TeacherHelper bindings for OGE mathematics task 9."""

from solution_runner.pipelines.core.profile_definitions import (
    OGE_CATALOG_SNAPSHOT_ID,
    _profile,
)

THEMES = (
    (
        "Линейные уравнения",
        "2b9ddc0f-962e-452b-b20e-56140b767a86",
        (
            ("oge9-85", "597f9145-2bb8-4171-af45-e404955630a5"),
            ("oge9-338480", "80e323bd-aa1d-4ed7-8eb8-656c6bee1109"),
            ("oge9-338488", "7d56dd21-43e0-487a-8801-9a99cbdfd5be"),
            ("oge9-338495", "1afe2465-765c-4829-bc5b-2caf98b585a3"),
            ("oge9-338509", "6da2af83-3313-419e-8c47-16a641f0f367"),
            ("oge9-338557", "53d4224b-d92f-4268-9522-bf1efc81bc15"),
            ("oge9-472389", "8013d059-555a-491d-abc5-334d03c6040d"),
            ("oge9-472392", "a0884305-2bee-4ccf-9851-268c1817381d"),
            ("oge9-472393", "127bf119-b1d4-44fe-8850-5bc1ad8ed325"),
            ("oge9-474154", "cf54c3a2-ee4b-4b47-8b9d-1bd29d193e47"),
            ("oge9-474157", "8fac5523-cf4c-4967-b303-a526a8aba341"),
        ),
    ),
    (
        "Квадратные уравнения",
        "60ae2dc2-d4b9-4ee2-bff6-b6e1a946dbb4",
        (
            ("oge9-111", "adceaf66-8771-4418-89a4-b815f994ba11"),
            ("oge9-137382", "04ba5cd5-2b77-46e3-ab50-2dd4f28ee040"),
            ("oge9-137383", "9ad321fa-a4cb-42eb-888c-e7b2a1d00877"),
            ("oge9-311438", "6f17d05e-f2e8-4753-9c7a-c089ade9da9e"),
            ("oge9-314495", "313d2721-fa4e-4ea0-9001-e5d924472b3c"),
            ("oge9-338915", "a40280c1-b15b-4dcc-bbec-1b0f600849cb"),
            ("oge9-357133", "fb04266a-da07-4cd6-88b5-cf168671f09a"),
            ("oge9-369496", "207d0f68-d2ef-4ea6-9147-d5535b5a7d37"),
            ("oge9-392841", "d65cd161-bbc1-4a16-9978-4175a69fbd23"),
            ("oge9-137381", "ee10b64a-cb6c-4950-83fd-60e5650eb70f"),
            ("oge9-357173", "590891bc-83a7-4aa6-bbc5-bc937f4f2e9d"),
        ),
    ),
)

PROFILES = tuple(
    _profile(
        key,
        group_id,
        group_index,
        catalog_snapshot_id=OGE_CATALOG_SNAPSHOT_ID,
        category_key="9",
        theme_title=title,
        theme_order_index=theme_index,
        snapshot_theme_id=theme_id,
        expected_vertices=None,
        strategy_key=None,
        workflow_kind="content_rule",
        content_rule_key="oge-task-9-equation",
        rewrite_existing_solution=True,
    )
    for theme_index, (title, theme_id, groups) in enumerate(THEMES)
    for group_index, (key, group_id) in enumerate(groups)
)
