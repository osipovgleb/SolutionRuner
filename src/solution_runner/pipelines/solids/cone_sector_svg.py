"""Keep the reviewed parent cone geometry and render the variant's dimensions."""

from xml.etree import ElementTree as ET

from .cone_sources import DATA, source_bytes

SVG = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG)
ET.register_namespace("xlink", "http://www.w3.org/1999/xlink")

# Each template preserves its base sector, angle mark, vertex and centre labels.
LABEL_GROUPS = {
    "d595f098-d8ab-43f7-b1f2-ee5f373d696e": (15, 12),
    "83ea6df9-cdb9-45ed-982f-893af3e34479": (12, 13),
    "562dcd18-c126-4647-b573-480947794509": (11, 14),
    "4609805f-4e43-45d7-8c30-b5db4fb90b38": (14, 6),
}


def render(source, template):
    """Render the checked radius and height in the parent diagram's label positions."""
    variant = DATA["sectors"][source]
    parent = DATA["sectors"][template]
    radius, height, angle = variant["given"]
    if variant["kind"] != parent["kind"] or angle != parent["given"][2]:
        raise ValueError("The sector and angle must match the reviewed parent diagram")
    root = ET.fromstring(source_bytes(template))
    labels = [root[index] for index in LABEL_GROUPS[template]]
    for group, dimension in zip(labels, (radius, height), strict=True):
        bounds = group.find(f".//{{{SVG}}}rect")
        x, y, width, line_height = (
            float(bounds.get(name)) for name in ("x", "y", "width", "height")
        )
        root.remove(group)
        label = ET.SubElement(
            root,
            f"{{{SVG}}}text",
            {
                "x": f"{x + width / 2:.2f}",
                "y": f"{y + line_height * 0.76:.2f}",
                "font-family": "Times New Roman, serif",
                "font-size": "13",
                "text-anchor": "middle",
                "fill": "#0D0F0F",
            },
        )
        label.text = str(dimension)
    return ET.tostring(root, encoding="unicode")
