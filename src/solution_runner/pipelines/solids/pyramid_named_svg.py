"""Relabel a reviewed midpoint or center while preserving its geometry."""

import xml.etree.ElementTree as ET
from copy import deepcopy

from ..core.errors import ContentPlanError
from ..triangles.isosceles.basic_figures import canvas_svg
from ..triangles.right.construction_svg import _tag
from .pyramid_sources import DATA, source_bytes


def _glyph(root, source, name):
    groups = [g for g in root.findall(_tag("g")) if list(g.iter(_tag("path")))]
    layout = DATA["glyphs"][source]
    if len(groups) != len(layout) or name not in layout:
        raise ContentPlanError("the reviewed pyramid glyph layout changed")
    item = layout[name]
    return groups[item["index"]], item["box"]


def render(source, old, donor, name):
    root = ET.fromstring(source_bytes(source))
    previous, box = _glyph(root, source, old)
    x, y, w, h = box
    baseline = y + h
    if old == "Q":
        baseline -= h - DATA["glyphs"][source]["S"]["box"][3]
    if donor is None:
        replacement = ET.SubElement(
            root,
            _tag("text"),
            {
                "id": "label-" + name,
                "x": f"{x + w / 2:.4f}",
                "y": f"{baseline:.4f}",
                "text-anchor": "middle",
                "font-family": "Times New Roman, serif",
                "font-size": "15",
                "font-style": "italic",
                "fill": "#000",
            },
        )
        replacement.text = name
        root.remove(previous)
        return canvas_svg(root, [(x - 3, baseline - 12, w + 6, 16)])
    borrowed, (bx, by, bw, bh) = _glyph(ET.fromstring(source_bytes(donor)), donor, name)
    left = x + (w - bw) / 2
    top = baseline - bh
    replacement = deepcopy(borrowed)
    replacement.set("id", "label-" + name)
    replacement.set("transform", f"translate({left - bx:.6f} {top - by:.6f})")
    root.remove(previous)
    root.append(replacement)
    return canvas_svg(root, [(left, top, bw, bh)])
