"""Original cone source contexts and preparation bindings."""

import json
from pathlib import Path

from bs4 import BeautifulSoup
from midpoint_source_cases import section

from solution_runner.pipelines.core.content_runtime import _solution_assets
from solution_runner.pipelines.core.handler_registry import get_handler
from solution_runner.pipelines.core.handlers import PlanInput
from solution_runner.pipelines.solids.cone_figures import selection
from solution_runner.pipelines.solids.cone_sources import DATA as SOURCE_DATA

DATA = json.loads(
    (Path(__file__).parent / "fixtures/category_3_cone_text_sources.json").read_text()
)
CASES = DATA["cases"]
GROUPS = {g["key"]: g for g in DATA["groups"]}


def arguments(group):
    parent = next(c["context"] for c in CASES if c["task"] == group)
    return {
        "parent_asset_id": parent["normalized_content"]["assets"][0]["asset_id"]
        if parent["normalized_content"]["assets"]
        else None,
        "parent_solution_html": section(parent, "solution")["html"],
        "parent_solution_assets": _solution_assets(parent),
    }


def generated(case, context):
    return tuple(
        {
            "asset_key": s["asset_key"],
            "sha256": s["sha256"],
            "source_asset_id": "preview-" + s["sha256"][:16],
            "url": "/assets/preview-" + s["sha256"][:16],
        }
        for s in get_handler(GROUPS[case["group"]]["rule"]).diagram_specs(context)
    )


def plan(case, context=None, **overrides):
    ctx = case["context"] if context is None else context
    args = {**arguments(case["group"]), **overrides}
    args.setdefault("generated_solution_assets", generated(case, ctx))
    return get_handler(GROUPS[case["group"]]["rule"]).plan(PlanInput(ctx, **args))


def read(case):
    return selection(case["context"], rule=GROUPS[case["group"]]["rule"])[0]


def saved_answer(case):
    soup = BeautifulSoup(section(case["context"], "answer")["html"], "html.parser")
    tag = soup.select_one("[data-inline-latex]")
    return case.get(
        "expected_answer",
        tag["data-inline-latex"] if tag else soup.get_text(strip=True),
    )


def assert_condition_preserved(before, after):
    original = section(before, "condition")
    assets = before["normalized_content"]["assets"]
    current_assets = after["normalized_content"]["assets"]
    replacement = None
    if original["asset_keys"]:
        source = next(a["asset_id"] for a in assets if a["asset_key"] == "image_1")
        replacement = SOURCE_DATA["condition_raster_replacements"].get(source)
        current = section(after, "condition")
        if replacement:
            markup = BeautifulSoup(original["html"], "html.parser")
            markup.img["data-asset-id"] = replacement
            markup.img["src"] = "/assets/" + replacement
            markup.img["alt"] = ""
            assert current == {**original, "html": str(markup)}
        else:
            assert current == original
    for asset in assets:
        if replacement and asset["asset_key"] == "image_1":
            expected = {
                **asset,
                "asset_id": replacement,
                "url": "/assets/" + replacement,
                "alt": "",
            }
            actual = next(a for a in current_assets if a["asset_key"] == "image_1")
            assert {key: actual[key] for key in expected} == expected
        else:
            assert asset in current_assets
