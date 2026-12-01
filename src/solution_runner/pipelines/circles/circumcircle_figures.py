"""Reuse the exact regular-triangle circumcircle constructions."""

from bs4 import BeautifulSoup

from ..core.errors import ContentPlanError
from ..quadrilaterals.quantity_content import read_content
from ..triangles.isosceles.planner import _section
from ..triangles.isosceles.side_altitude_figures import condition_changes
from . import (
    circumcircle_height_figures,
    circumcircle_isosceles_figures,
    circumcircle_polygon_figures,
    static_figures,
)
from . import circumcircle_isosceles_model as iso
from .circumcircle_height_model import CONDITION_KEY, DETAIL_KEY, INSIDE_SOURCES
from .circumcircle_height_model import DETAIL as HEIGHT_DETAIL
from .circumcircle_isosceles_content import validation_context
from .circumcircle_model import read_question
from .circumcircle_polygon_svg import SOURCE as POLYGON_SOURCE

ACUTE = (
    "f0cf673f-8658-42ed-a2e3-58b4debfd315",
    "3c0a05bf-10a8-444a-b3ac-1592e7083955",
    "76a7c802-b4a8-4880-af3c-e4e7855a95f9",
)
RIGHT = ("a124add8-430b-4761-ad72-2f022dc85c73", "58ac557a-9e72-41d1-b12d-972d51202ca1")
OBTUSE = (
    "0676249d-0639-4ff4-9c2b-bdfacc3f5390",
    "8498fd3b-9859-41b8-b9fc-df1e9c030e93",
    "5e86cc01-28b3-4fd4-989b-02865b1c8ad9",
    "e5506a55-6c96-4c42-b5bd-b826625e6e4f",
)
SOURCES = {
    "isosceles_radius": (iso.SOURCE, iso.OBTUSE),
    "trapezoid_height": INSIDE_SOURCES,
    "trapezoid_leg": (
        "e16597a7-9e5c-45b4-b551-8590fe806922",
        "a55360e6-5883-429b-bae1-9a3349b3a027",
        "23822840-fa5a-408d-9065-8d93e4f31fba",
    ),
    "trapezoid_radius": (
        "8e9bb8d3-e3b9-43e1-8cb9-7cc00c6b4d4d",
        "2a407a05-0166-4911-9765-2431b83aa87a",
    ),
    "polygon_vertices": (POLYGON_SOURCE,),
    "right_radius": RIGHT,
    "right_hypotenuse": RIGHT,
    "right_legs": RIGHT,
    "isosceles_diameter": (
        "3607b526-1d2a-4e3b-a75d-fbcf5e3daf27",
        "602c0ef4-123d-4bb0-b1ba-02c5e6dc6516",
    ),
    "hexagon_side": (
        "7fd8d21d-a828-4f8a-85d3-9a0ee75cfbc2",
        "6410c8ca-b881-4024-b497-110344310beb",
    ),
    "hexagon_diameter": (
        "fa1bc6d0-29ea-4a5f-b993-740152b343d8",
        "edf171b7-ac3f-4f28-80de-209d5b18ea7b",
    ),
    "sine_radius": ACUTE + RIGHT + OBTUSE,
    "sine_side": ACUTE + RIGHT + OBTUSE,
    "radius_side": (
        "1725d5a4-9cd0-4fc3-903b-b5406c8fa4c0",
        "d9c64784-b26a-44b0-a6b7-e340df9a672a",
    ),
    "side_radius": (
        "649e19b9-b2f8-4b20-b1dd-d55b8678de65",
        "2bb7d83a-1868-4ba6-b369-988ea8612ce3",
    ),
    "radius_height": (
        "91400a21-c013-48da-a644-d3bde6a3c153",
        "582c6c42-d713-4688-a209-fa0eb8f090cf",
    ),
    "height_radius": (
        "880b35c8-fb7d-462e-b041-a41ddce9bd5a",
        "0d97fb8f-3dfd-4362-b096-b648c29dd8df",
    ),
}


DETAILS = {
    "isosceles_radius": (("center", iso.DETAIL),),
    "trapezoid_height": (("height", HEIGHT_DETAIL),),
    "hexagon_side": (("equilateral", "da152d89-1c61-4571-a592-42f5eb10c818"),),
    "trapezoid_radius": (("projection", "fc89bc2b-18eb-447d-9299-1639f467c25e"),),
}


def context_model(context):
    content, _, _ = read_content(
        validation_context(context, read_question),
        {
            "image_1",
            "image_2",
            circumcircle_polygon_figures.KEY,
            CONDITION_KEY,
            DETAIL_KEY,
            iso.CONDITION_KEY,
            iso.DETAIL_KEY,
        },
    )
    condition = _section(content, "condition")
    if condition is None:
        raise ContentPlanError("one complete circumcircle condition is required")
    images = BeautifulSoup(condition["html"], "html.parser").find_all("img")
    source = images[0].get("data-asset-id") if len(images) == 1 else None
    return read_question(condition["html"], source)


def diagram_specs(context):
    model = context_model(context)
    if model.mode == "isosceles_radius":
        return circumcircle_isosceles_figures.diagram_specs(
            context, model, read_question
        )
    if model.mode == "trapezoid_height":
        return circumcircle_height_figures.diagram_specs(context, model)
    if model.mode == "polygon_vertices":
        return circumcircle_polygon_figures.diagram_specs(context, model)
    static_figures.selection(context, read_question, SOURCES, DETAILS, {})
    return ()


def prepare(context, generated):
    candidate = context_model(context)
    if candidate.mode == "isosceles_radius":
        return circumcircle_isosceles_figures.prepare(
            context, candidate, generated, read_question
        )
    if candidate.mode == "trapezoid_height":
        return circumcircle_height_figures.prepare(context, candidate, generated)
    if candidate.mode == "polygon_vertices":
        return circumcircle_polygon_figures.prepare(context, candidate, generated)
    model, condition, assets = static_figures.selection(
        context, read_question, SOURCES, DETAILS, {}
    )
    if model.mode in {"sine_radius", "sine_side"}:
        if generated:
            raise ContentPlanError(
                "compatible circumcircle pictures need no generated copies"
            )
        current = assets.get("image_1", {})
        angle = model.given[1]
        allowed = ACUTE if angle < 90 else RIGHT if angle == 90 else OBTUSE
        source = current.get("asset_id")
        if source not in allowed:
            source = allowed[0]
        changes = condition_changes(
            context, condition, current, "image_1", source, "/assets/" + source
        )
        return model, changes, {}, ()
    return static_figures.prepare(
        context, generated, read_question, SOURCES, DETAILS, {}
    )
