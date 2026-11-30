"""Recover rectilinear maze walls and passages from source pixels."""

import cv2
import numpy as np


def ink_mask(image):
    image = np.asarray(image)
    if image.ndim != 3 or image.shape[2] not in (3, 4):
        raise ValueError("expected RGB or RGBA image")
    rgb = image[:, :, :3].astype(float)
    if image.shape[2] == 4:
        alpha = image[:, :, 3:] / 255
        rgb = rgb * alpha + 255 * (1 - alpha)
    return (rgb.max(axis=2) < 150).astype(np.uint8)


def _bands(mask, axis, length):
    kernel = np.ones((length, 1) if axis == 0 else (1, length), np.uint8)
    opened = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    indices = np.flatnonzero(opened.sum(axis=axis) > length)
    groups = np.split(indices, np.flatnonzero(np.diff(indices) > 1) + 1)
    bands = [(int(g[0]), int(g[-1])) for g in groups if len(g)]
    if len(bands) < 4:
        raise ValueError("insufficient wall bands for a rectangular grid")
    return bands, opened


def _lattice(bands, step):
    centers = np.array([(a + b) / 2 for a, b in bands])
    # Outer walls are half as thick and extend inward from the boundary.
    if step < 10:
        raise ValueError("wall grid is too small")
    origin = centers[1] - step * round((centers[1] - bands[0][0]) / step)
    count = round((bands[-1][1] - origin) / step) + 1
    lattice = origin + np.arange(count) * step
    if max(min(abs(lattice - c)) for c in centers[1:-1]) > step * 0.08:
        raise ValueError("wall bands do not form a regular grid")
    if max(abs(lattice[0] - bands[0][0]), abs(lattice[-1] - bands[-1][1])) > step * 0.12:
        raise ValueError("outer walls do not match the wall grid")
    return lattice, step


def analyze_walls(image):
    mask = ink_mask(image)
    length = max(12, round(min(mask.shape) * 0.08))
    xb, vertical = _bands(mask, 0, length)
    yb, horizontal = _bands(mask, 1, length)
    differences = np.concatenate([np.diff([(a+b)/2 for a, b in bands[1:-1]]) for bands in (xb, yb)])
    step = float(np.median(differences[differences < differences.min() * 1.2]))
    xs, _ = _lattice(xb, step)
    ys, _ = _lattice(yb, step)
    length = round(step * 0.75)
    thickness = max(3, round(step * 0.10))
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((thickness, thickness), np.uint8))
    vertical = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((length, 1), np.uint8))
    horizontal = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((1, length), np.uint8))
    cx = (xs[1:] + xs[:-1]) / 2
    cy = (ys[1:] + ys[:-1]) / 2
    nodes = [(float(x), float(y)) for y in cy for x in cx]
    edges, openings, walls = [], [], []
    nx, ny = len(cx), len(cy)

    def blocked(x, y, direction):
        # Test a patch along the wall, avoiding text/spider in an opening.
        if direction == "v" and x in (xs[0], xs[-1]):
            band = xb[0] if x == xs[0] else xb[-1]
            x = sum(band) / 2
        if direction == "h" and y in (ys[0], ys[-1]):
            band = yb[0] if y == ys[0] else yb[-1]
            y = sum(band) / 2
        radius = max(1, round(step * 0.035))
        x, y = round(x), round(y)
        plane = vertical if direction == "v" else horizontal
        crop = plane[max(0, y-radius):y+radius+1, max(0, x-radius):x+radius+1]
        coverage = float(crop.mean()) if crop.size else 0
        if 0.08 < coverage < 0.65:
            raise ValueError(f"ambiguous wall at {x}, {y}: {coverage:.3f}")
        return coverage >= 0.65

    for row, y in enumerate(cy):
        for col, x in enumerate(xs):
            if blocked(x, y, "v"):
                walls.append((float(x), float(ys[row]), float(x), float(ys[row+1]), col in (0, nx)))
            elif col in (0, nx):
                cell = row * nx + (0 if col == 0 else nx-1)
                openings.append((len(nodes), "left" if col == 0 else "right", row))
                edges.append((cell, len(nodes)))
                nodes.append((float(x), float(y)))
            else:
                edges.append((row*nx+col-1, row*nx+col))
    for row, y in enumerate(ys):
        for col, x in enumerate(cx):
            if blocked(x, y, "h"):
                walls.append((float(xs[col]), float(y), float(xs[col+1]), float(y), row in (0, ny)))
            elif row in (0, ny):
                cell = col + (0 if row == 0 else (ny-1)*nx)
                openings.append((len(nodes), "top" if row == 0 else "bottom", col))
                edges.append((cell, len(nodes)))
                nodes.append((float(x), float(y)))
            else:
                edges.append(((row-1)*nx+col, row*nx+col))
    if len(openings) != 5:
        raise ValueError(f"expected entrance and four exits, found {len(openings)} openings")
    # Connectivity and acyclicity are verified without consulting any answer.
    adjacency = [set() for _ in nodes]
    for a, b in edges:
        adjacency[a].add(b)
        adjacency[b].add(a)
    seen, pending = set(), [0]
    while pending:
        node = pending.pop()
        if node not in seen:
            seen.add(node)
            pending.extend(adjacency[node] - seen)
    if len(seen) != len(nodes) or len(edges) != len(nodes)-1:
        raise ValueError("recovered passage graph is disconnected or contains a cycle")
    return {"nodes": nodes, "edges": edges, "openings": openings, "walls": walls,
            "xs": xs.tolist(), "ys": ys.tolist(), "step": step,
            "width": mask.shape[1], "height": mask.shape[0]}
