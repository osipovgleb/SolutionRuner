"""Retain reviewed body drawings and restore exact highlighted vertex subsets."""

from ..core.errors import ContentPlanError
from ..probability.solution_diagrams import spec
from ..quadrilaterals.parallelogram.midpoint_figures import _attach
from ..triangles.isosceles.side_altitude_figures import _identity, condition_changes
from .prism_region_svg import render
from .prism_sources import DATA, source_bytes

KEY = "prism_region_solution"


def validate(m, assets, owners):
    if set(assets) - {"image_1", "image_2", KEY} or {"image_2", KEY} <= assets.keys():
        raise ContentPlanError("the vertex-volume prism figure slot needs review")
    for key, a in assets.items():
        if key == KEY:
            if owners[key] != "solution":
                raise ContentPlanError(
                    "the generated prism figure belongs to the solution"
                )
            continue
        role = "condition" if key == "image_1" else "solution"
        f = DATA["figures"].get(a["asset_id"])
        if (
            not f
            or m.body not in f.get("region_bodies", [])
            or owners[key] != role
            or [key, role] not in f["slots"]
        ):
            raise ContentPlanError(
                "the vertex-volume prism figure has another body or role"
            )
        if role == "solution" and sorted(m.vertices) not in f.get("vertex_sets", []):
            raise ContentPlanError(
                "the highlighted prism vertices differ from the requested solid"
            )
        source_bytes(a["asset_id"])


def choice(m, assets):
    if "image_2" in assets:
        return "image_2", assets["image_2"]["asset_id"], None
    for scene in DATA["region_scenes"]:
        if scene["body"] == m.body and scene["vertices"] == sorted(m.vertices):
            return "image_2", scene["source"], None
    return KEY, None, spec(KEY, render(m.body, m.vertices))


def prepare(context, m, condition, assets, generated):
    key, source, drawing = choice(m, assets)
    identifier, url = _identity(key, source, drawing, generated)
    current = assets.get("image_1", {})
    source = current.get("asset_id", DATA["region_conditions"][m.body])
    changes = []
    if not current:
        changes.extend(
            condition_changes(
                context,
                condition,
                current,
                "image_1",
                source,
                "/assets/" + source,
                preserve_assets=("image_2", KEY),
            )
        )
    old = assets.get("image_2") or assets.get(KEY)
    picture, attached = _attach(old, key, identifier, url, "solution")
    changes.extend(attached)
    return m, tuple(changes), {key: picture}, (key,)
