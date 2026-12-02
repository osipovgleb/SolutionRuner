"""Keep independently generated spatial illustrations in their native proof slots."""

from bs4 import BeautifulSoup

from ..core.errors import ContentPlanError

SLOTS = {
    "hexagonal_prism_axial_section_line_plane_distance": ("image_2",),
    "stacked_triangular_prism_midpoint_section_distance": ("image_2",),
    "right_prism_perpendicular_section_distance": ("image_2",),
    "triangle_prism_split_edge_projection_angle": ("image_1", "image_2", "image_3"),
    "triangle_pyramid_midpoint_skew_cosine": ("image_2",),
}
KEYS = {
    slot: "box_distance_solution_" + slot.removeprefix("image_")
    for slots in SLOTS.values()
    for slot in slots
}
PICTURES = {key: slot for slot, key in KEYS.items()}


def allowed(mode):
    return (
        {KEYS[slot] for slot in SLOTS[mode]}
        if mode in SLOTS
        else {"box_distance_solution"}
    )


def key(mode, slot):
    if mode not in SLOTS:
        return "box_distance_solution"
    if slot not in SLOTS[mode]:
        raise ContentPlanError("this spatial illustration has no reviewed generator")
    return KEYS[slot]


def asset_keys(mode, slot):
    if mode in SLOTS and slot not in SLOTS[mode]:
        return {slot}
    return {slot, key(mode, slot)}


def picture(key):
    return PICTURES.get(key, key)


def position_illustrations(context, html, changes):
    """Keep later diagrams in their proof blocks during catalog materialization."""
    ledger = context.get("transformations")
    existing = {
        item["transformation_target_id"]: item
        for item in (ledger.get("items", ()) if isinstance(ledger, dict) else ())
        if item.get("operation") == "add"
        and isinstance(item.get("value"), dict)
        and "position" in item["value"]
    }
    changes = list(changes)
    pending = {
        item["transformation_target_id"]: item
        for item in changes
        if item.get("operation") in {"add", "rewrite"}
    }
    images = BeautifulSoup(html, "html.parser").select(
        "img[data-transformation-target-id]"
    )
    targets = dict.fromkeys(image["data-transformation-target-id"] for image in images)
    for position, target in enumerate(targets):
        if target in pending:
            pending[target]["value"]["position"] = position
        elif target in existing and existing[target]["value"]["position"] != position:
            prior = existing[target]
            changes.append(
                {
                    "transformation_target_id": target,
                    "operation": prior["operation"],
                    "value": {**prior["value"], "position": position},
                }
            )
    return tuple(changes)
