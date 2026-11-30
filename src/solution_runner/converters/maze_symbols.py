"""Match exit letters from a calibrated source image, without OCR or answers."""

import cv2
import numpy as np
import hashlib
import json
from pathlib import Path
from functools import lru_cache

from .maze_geometry import analyze_walls, ink_mask

ASSETS = Path(__file__).parents[1] / "pipelines/probability/assets"


def load_letter_templates():
    """Calibrate A–D from one checksum-verified, previously audited PNG."""
    from PIL import Image

    asset = "5a06b63b-b7a3-4479-a05a-84b279d30f2c"
    evidence = json.loads((ASSETS / "maze_diagrams.json").read_text())[asset]
    path = ASSETS / (asset + ".png")
    if hashlib.sha256(path.read_bytes()).hexdigest() != evidence["sha256"]:
        raise ValueError("letter calibration source checksum changed")
    image = Image.open(path).convert("RGBA")
    graph = analyze_walls(image)
    known = {}
    for node, _, _ in graph["openings"]:
        nearest = min(range(len(evidence["nodes"])), key=lambda i: np.linalg.norm(
            np.asarray(graph["nodes"][node])-evidence["nodes"][i]))
        letter = evidence["destinations"].get(str(nearest))
        if letter in set("ABCD"):
            known[node] = letter
    if set(known.values()) != set("ABCD"):
        raise ValueError("letter calibration could not locate all exits")
    return calibrate_letters(image, graph, known)


@lru_cache(maxsize=1)
def _spider_template():
    from PIL import Image

    asset = "5a06b63b-b7a3-4479-a05a-84b279d30f2c"
    entry = json.loads((ASSETS / "maze_diagrams.json").read_text())[asset]
    path = ASSETS / (asset + ".png")
    if hashlib.sha256(path.read_bytes()).hexdigest() != entry["sha256"]:
        raise ValueError("spider calibration source checksum changed")
    image = Image.open(path).convert("RGBA")
    step = analyze_walls(image)["step"]
    x, y = entry["nodes"][entry["start"]]
    radius = round(step*0.4)
    crop = ink_mask(image)[round(y)-radius:round(y)+radius, round(x)-radius:round(x)+radius]
    _, labels, stats, centers = cv2.connectedComponentsWithStats(crop)
    candidates = [i for i in range(1, len(stats)) if np.linalg.norm(centers[i]-radius) < step*0.15]
    if len(candidates) != 1:
        raise ValueError("spider calibration component is ambiguous")
    index = candidates[0]
    a, b, w, h, _ = stats[index]
    glyph = (labels[b:b+h, a:a+w] == index).astype(np.float32)
    return cv2.resize(glyph, (round(w*100/step), round(h*100/step)), interpolation=cv2.INTER_AREA)


def _spider_score(image, graph, node):
    x, y = graph["nodes"][node]
    radius = round(graph["step"]*0.43)
    crop = ink_mask(image)[max(0, round(y)-radius):round(y)+radius, max(0, round(x)-radius):round(x)+radius]
    crop = cv2.resize(crop.astype(np.float32), (86, 86), interpolation=cv2.INTER_AREA)
    template = _spider_template()
    return max(float(cv2.matchTemplate(crop, np.rot90(template, turns).copy(), cv2.TM_CCOEFF_NORMED).max()) for turns in range(4))


def label_regions(image, graph):
    ink = ink_mask(image)
    step = graph["step"]
    _, components, stats, _ = cv2.connectedComponentsWithStats(ink)
    letters = np.zeros_like(ink)
    selected = []
    for index, (x, y, w, h, area) in enumerate(stats[1:], 1):
        if 0.07*step <= w <= step and 0.15*step <= h <= 0.42*step and area > step:
            letters[components == index] = 1
            selected.append((index, int(x), int(y), int(w), int(h)))
    joined = cv2.dilate(letters, np.ones((3, max(3, round(step*0.18))), np.uint8))
    count, groups, _, _ = cv2.connectedComponentsWithStats(joined)
    regions = []
    for group in range(1, count):
        members = [v for v in selected if groups[v[2]+v[4]//2, v[1]+v[3]//2] == group]
        if not members:
            continue
        left = min(v[1] for v in members)
        top = min(v[2] for v in members)
        right = max(v[1]+v[3] for v in members)
        bottom = max(v[2]+v[4] for v in members)
        if len(members) == 1 and (right-left)/(bottom-top) < 2.2:
            continue
        last = max(members, key=lambda v: v[1]+v[3])
        _, x, y, w, h = last
        glyph = (components[y:y+h, x:x+w] == last[0]).astype(np.uint8)
        regions.append({"box": (left, top, right, bottom), "glyph": glyph})
    result = {}
    for node, side, _ in graph["openings"]:
        x, y = graph["nodes"][node]
        candidates = []
        for region in regions:
            a, b, c, d = region["box"]
            rx, ry = (a+c)/2, (b+d)/2
            outside = {"left": rx < graph["xs"][0], "right": rx > graph["xs"][-1],
                       "top": ry < graph["ys"][0], "bottom": ry > graph["ys"][-1]}[side]
            distance = abs(ry-y) if side in ("left", "right") else abs(rx-x)
            if outside and distance < step*0.42:
                candidates.append(region)
        if len(candidates) != 1:
            raise ValueError(f"opening {node} has {len(candidates)} possible labels")
        result[node] = candidates[0]
    return result


def _normalized(glyph):
    return cv2.resize(glyph.astype(np.float32), (32, 40), interpolation=cv2.INTER_AREA)


def calibrate_letters(image, graph, known_destinations):
    regions = label_regions(image, graph)
    return {letter: _normalized(regions[node]["glyph"]) for node, letter in known_destinations.items()}


def identify_symbols(image, graph, templates):
    regions = label_regions(image, graph)
    destinations, scores, entrance = {}, {}, []
    for node, region in regions.items():
        glyph = _normalized(region["glyph"])
        errors = sorted((float(np.mean(np.abs(glyph-template))), letter) for letter, template in templates.items())
        best, letter = errors[0]
        a, b, c, d = region["box"]
        # Вход has four letters; Выход plus an exit letter is substantially wider.
        if (c-a)/(d-b) < 3.5:
            entrance.append(node)
            continue
        if best > 0.22 or errors[1][0]-best < 0.035:
            raise ValueError(f"ambiguous exit letter at {node}: {errors}")
        destinations[node] = letter
        scores[node] = {"error": best, "margin": errors[1][0]-best}
    if len(entrance) != 1 or set(destinations.values()) != set("ABCD") or len(destinations) != 4:
        raise ValueError("expected one entrance and four distinct exit letters")
    start = entrance[0]
    spider_score = _spider_score(image, graph, start)
    if spider_score < 0.72:
        raise ValueError(f"the entrance spider does not match the source template: {spider_score:.3f}")
    return {**graph, "start": start, "destinations": destinations, "label_regions":
            {node: list(region["box"]) for node, region in regions.items()}, "letter_scores": scores,
            "spider_score": spider_score}
