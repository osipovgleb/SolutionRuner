"""Render recovered walls and labels in the original SVG parent's style."""

from xml.etree import ElementTree as ET

from .maze_components import SVG, parent_components, place_component, path_contours


def append_route(root, graph, route):
    ET.SubElement(root, f"{{{SVG}}}polyline", {"id": "solution-route", "points": " ".join(
        f"{graph['nodes'][i][0]},{graph['nodes'][i][1]}" for i in route), "fill": "none", "stroke": "#008542",
        "stroke-width": str(graph["step"]*0.035), "stroke-linecap": "round", "stroke-linejoin": "round"})
    choices = ET.SubElement(root, f"{{{SVG}}}g", {"id": "solution-choices"})
    degrees = [0] * len(graph["nodes"])
    for a, b in graph["edges"]:
        degrees[a] += 1
        degrees[b] += 1
    for index, node in enumerate(route[:-1]):
        if degrees[node] - (index > 0) > 1:
            x, y = graph["nodes"][node]
            ET.SubElement(choices, f"{{{SVG}}}circle", {"cx": str(x), "cy": str(y),
                "r": str(graph["step"]*0.07), "fill": "#FF0000"})


def overlay_original_svg(source, graph, route):
    """Map audited raster coordinates into the original parent's wall bounds."""
    import re

    root = ET.fromstring(source)
    vertices = []
    for node in root:
        if node.get("fill") != "#143B8F":
            continue
        if node.tag.endswith("polygon"):
            numbers = list(map(float, re.findall(r"-?\d+(?:\.\d+)?", node.get("points", ""))))
            vertices.extend(zip(numbers[::2], numbers[1::2]))
        elif node.tag.endswith("path"):
            vertices.extend(p for contour in path_contours(node.get("d", "")) for p in contour)
    if not vertices:
        raise ValueError("original SVG has no calibrated wall components")
    low = [min(p[axis] for p in vertices) for axis in (0, 1)]
    high = [max(p[axis] for p in vertices) for axis in (0, 1)]
    boundary = [graph["nodes"][i] for i in (graph["start"], *graph["destinations"])]
    lo = [min(p[axis] for p in boundary) for axis in (0, 1)]
    hi = [max(p[axis] for p in boundary) for axis in (0, 1)]
    scales = [(high[a]-low[a])/(hi[a]-lo[a]) for a in (0, 1)]
    mapped = [[low[a]+(p[a]-lo[a])*scales[a] for a in (0, 1)] for p in graph["nodes"]]
    xs = sorted({p[0] for p in graph["nodes"][:-5]})
    step = sorted(b-a for a,b in zip(xs,xs[1:]))[len(xs)//2-1] * sum(scales)/2
    for parent in root.iter():
        for child in list(parent):
            if child.get("fill", "").upper() == "#FF0000":
                parent.remove(child)
    append_route(root, {**graph, "nodes": mapped, "step": step}, route)
    return ET.tostring(root, encoding="unicode", xml_declaration=True)


def render_maze_svg(graph, *, route=()):
    root = ET.Element(f"{{{SVG}}}svg", {"viewBox": f"0 0 {graph['width']} {graph['height']}",
        "width": str(graph["width"]), "height": str(graph["height"]), "role": "img"})
    ET.SubElement(root, f"{{{SVG}}}title").text = "Лабиринт с входом и выходами A, B, C, D"
    walls = ET.SubElement(root, f"{{{SVG}}}g", {"id": "walls", "fill": "#143B8F", "opacity": "0.5"})
    border = ET.SubElement(root, f"{{{SVG}}}g", {"id": "outer-border", "fill": "none", "stroke": "#0D0F0F",
        "stroke-width": f"{graph['step']*1.25/35.6:.4f}", "stroke-linecap": "round"})
    half = graph["step"]*0.2
    left, right = graph["xs"][0], graph["xs"][-1]
    top, bottom = graph["ys"][0], graph["ys"][-1]
    for x1, y1, x2, y2, external in graph["walls"]:
        if x1 == x2:
            a, c = max(left, x1-half), min(right, x1+half)
            b, d = max(top, y1-half), min(bottom, y2+half)
        else:
            a, c = max(left, x1-half), min(right, x2+half)
            b, d = max(top, y1-half), min(bottom, y1+half)
        ET.SubElement(walls, f"{{{SVG}}}rect", {"x": f"{a:.4f}", "y": f"{b:.4f}",
            "width": f"{c-a:.4f}", "height": f"{d-b:.4f}"})
        if external:
            ends = (x1, b, x1, d) if x1 == x2 else (a, y1, c, y1)
            ET.SubElement(border, f"{{{SVG}}}line", dict(zip(("x1", "y1", "x2", "y2"), map(str, ends))))
    # Adjacent openings still have a short wall at their shared grid junction.
    for x in graph["xs"]:
        for y in graph["ys"]:
            if x not in (left, right) and y not in (top, bottom):
                continue
            a, c = max(left, x-half), min(right, x+half)
            b, d = max(top, y-half), min(bottom, y+half)
            ET.SubElement(walls, f"{{{SVG}}}rect", {"x": str(a), "y": str(b), "width": str(c-a), "height": str(d-b)})
            if x in (left, right):
                ET.SubElement(border, f"{{{SVG}}}line", {"x1":str(x), "y1":str(b), "x2":str(x), "y2":str(d)})
            if y in (top, bottom):
                ET.SubElement(border, f"{{{SVG}}}line", {"x1":str(a), "y1":str(y), "x2":str(c), "y2":str(y)})
    if route:
        append_route(root, graph, route)
    components = parent_components()
    labels = ET.SubElement(root, f"{{{SVG}}}g", {"id": "labels"})
    for node, box in graph["label_regions"].items():
        name = "entrance" if node == graph["start"] else graph["destinations"][node]
        group = ET.SubElement(labels, f"{{{SVG}}}g", {"id": f"label-{name}"})
        place_component(group, components[name], box)
    node, side, _ = next(o for o in graph["openings"] if o[0] == graph["start"])
    x, y = graph["nodes"][node]
    radius = graph["step"]*0.28
    spider = ET.SubElement(root, f"{{{SVG}}}g", {"id": "spider"})
    place_component(spider, components["spider"], (x-radius, y-radius, x+radius, y+radius),
                    rotation={"top": 0, "right": 90, "bottom": 180, "left": -90}[side])
    return ET.tostring(root, encoding="unicode", xml_declaration=True)
