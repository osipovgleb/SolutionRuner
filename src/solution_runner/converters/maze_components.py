"""Extract original vector glyphs and spider from the audited SVG parent."""

from copy import deepcopy
import hashlib
import json
import re
from xml.etree import ElementTree as ET

import numpy as np

from .maze_symbols import ASSETS

SVG = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG)


def path_contours(data):
    """Flatten the M/L/H/V/C/S/Z commands used by the fixed parent asset."""
    tokens = re.findall(r"[A-Za-z]|[-+]?(?:\d*\.\d+|\d+\.?\d*)(?:[eE][-+]?\d+)?", data)
    position = np.zeros(2)
    control = None
    contours, points = [], []
    command, previous, index = None, None, 0
    arities = {"M": 2, "L": 2, "H": 1, "V": 1, "C": 6, "S": 4}
    while index < len(tokens):
        if tokens[index].isalpha():
            command = tokens[index]
            index += 1
        kind = command.upper()
        if kind == "Z":
            if points:
                points.append(points[0])
                position = np.array(points[0])
            previous, command, control = "Z", None, None
            continue
        if kind not in arities or index + arities[kind] > len(tokens):
            raise ValueError(f"unsupported or incomplete parent SVG command {command}")
        args = np.array([float(v) for v in tokens[index:index+arities[kind]]])
        index += arities[kind]
        relative = command.islower()
        if kind in ("C", "S"):
            pairs = args.reshape(-1, 2) + (position if relative else 0)
            c1 = pairs[0] if kind == "C" else (2*position-control if previous in ("C", "S") else position)
            c2, end = pairs[-2:]
            for t in np.linspace(0, 1, 13)[1:]:
                points.append(((1-t)**3*position+3*(1-t)**2*t*c1+3*(1-t)*t*t*c2+t**3*end).tolist())
            control, position = c2, end
        else:
            target = position.copy()
            if kind in ("M", "L"):
                target = args + (position if relative else 0)
            else:
                axis = 0 if kind == "H" else 1
                target[axis] = args[0] + (position[axis] if relative else 0)
            if kind == "M":
                if points:
                    contours.append(points)
                points = []
                command = "l" if relative else "L"
            points.append(target.tolist())
            position = target
            control = None
        previous = kind
    if points:
        contours.append(points)
    return contours


def _component(paths):
    points = np.array([p for path in paths for contour in path_contours(path.get("d", "")) for p in contour])
    low, high = points.min(axis=0), points.max(axis=0)
    return {"paths": [deepcopy(p) for p in paths], "box": (*low.tolist(), *high.tolist())}


def parent_components():
    asset = "e3f8ce57-d538-4523-8a07-059b58b51138"
    data = (ASSETS / (asset + ".svg")).read_bytes()
    expected = json.loads((ASSETS / "maze_diagrams.json").read_text())[asset]["sha256"]
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError("vector parent checksum changed")
    root = ET.fromstring(data)
    if any(n.get("transform") for n in root.iter()):
        raise ValueError("unexpected transformed parent components")
    groups = [n for n in root if n.tag == f"{{{SVG}}}g"]
    # This order is part of the checksum-verified component calibration.
    names = ("entrance", "D", "A", "C", "B")
    if len(groups) != len(names):
        raise ValueError("unexpected parent label components")
    components = {name: _component(list(group.iter(f"{{{SVG}}}path"))) for name, group in zip(names, groups)}
    spider = [n for n in root if n.tag == f"{{{SVG}}}path" and n.get("fill") != "#143B8F"]
    components["spider"] = _component(spider)
    return components


def place_component(parent, component, box, *, rotation=0):
    x0, y0, x1, y1 = component["box"]
    a, b, c, d = box
    scale = min((c-a)/(x1-x0), (d-b)/(y1-y0))
    group = ET.SubElement(parent, f"{{{SVG}}}g", {"transform":
        f"translate({(a+c)/2:.4f} {(b+d)/2:.4f}) rotate({rotation}) scale({scale:.6f}) translate({-(x0+x1)/2:.4f} {-(y0+y1)/2:.4f})"})
    for path in component["paths"]:
        group.append(deepcopy(path))
