"""Distance to a parallel face section at a prescribed height of a square pyramid."""

import re
import xml.etree.ElementTree as ET
from itertools import pairwise

import sympy as sp

from ..core.errors import ContentPlanError
from ..probability.common import line
from ..triangles.general.angle_label_positions import _position
from ..triangles.isosceles.basic_figures import canvas_svg
from ..triangles.right.construction_svg import _line, _tag
from .measurements import positive
from .pyramid_model import regular
from .spatial_metric_model import model
from .spatial_plane_svg import marker
from .volume_section_format import value

MODE = "square_pyramid_height_parallel_section_distance"
MODES = {MODE}
QUESTION = (
    r"На высоте SO правильной четырехугольной пирамиды SABCD взяли точку M так, что SM\s*:\s*MO\s*=\s*(.+?)\s*:\s*(.+?)\. "
    r"Через точку M параллельно грани ADS провели плоскость α\. Докажите, что расстояние от прямой BC "
    r"до плоскости α относится к расстоянию между прямыми BC и AS как (.+?)\s*:\s*(.+?)\. "
    r"Найдите расстояние от прямой BC до плоскости α, если все ребра пирамиды равны (.+?)\."
)

LABEL_POSITIONS = {
    "A": (-12, 4),
    "B": (4, 4),
    "C": (5, -4),
    "D": (-2, -15),
    "S": (-4, -15),
    "P": (-13, -5),
    "K": (4, 5),
    "O": (0, 6),
    "M": (-18, -12),
    "N": (0, 6),
    "H": (-14, -12),
    "L": (-17, 3),
}


def read(raw):
    match = re.fullmatch(QUESTION, raw.replace(r"\colon", ":"))
    if not match:
        return None
    left, right, observed_left, observed_right, a = map(positive, match.groups())
    f = left / (left + right)
    ratio = 1 - f / 2
    if ratio != observed_left / observed_right:
        raise ContentPlanError("the claimed ratio does not match the section position")
    q = regular("square", {"a": a, "e": a})
    q.update(fraction=f, ratio=ratio, KH=a * q["H"] / q["l"])
    return model(MODE, (("a", a), ("f", f)), q, (), ratio * q["KH"])


def geometry(m):
    a, height, f, ratio = (m.q[key] for key in ("a", "H", "fraction", "ratio"))
    A, B, C, D = (sp.Matrix(p) for p in ((0, 0, 0), (0, a, 0), (a, a, 0), (a, 0, 0)))
    P, K = (A + D) / 2, (B + C) / 2
    O = (P + K) / 2
    S = O + sp.Matrix([0, 0, height])
    M, N = S + f * (O - S), P + f * (O - P)
    axis = S - P
    H = P + (K - P).dot(axis) / axis.dot(axis) * axis
    L = K + ratio * (H - K)
    return {
        "A": A,
        "B": B,
        "C": C,
        "D": D,
        "S": S,
        "P": P,
        "K": K,
        "O": O,
        "M": M,
        "N": N,
        "H": H,
        "L": L,
    }


def render(m, pictures):
    from .spatial_distance_proofs import parts

    q = m.q
    first = (
        "<p>Пусть K и P — середины BC и AD. Сечение SPK пересекает параллельные плоскости ADS и α по параллельным прямым SP и MN, где N лежит на OP. Из подобия треугольников ONM и OPS получаем:</p>"
        + line(r"\frac{PN}{OP}=\frac{SM}{SO}=" + value(q["fraction"]))
        + line(
            r"\frac{KN}{KP}=1-\frac{PN}{KP}=1-\frac12\cdot\frac{SM}{SO}="
            + value(q["ratio"])
        )
        + "<p>Плоскость ADS содержит AS и параллельна BC. Проекция BC на ADS пересекает AS, поскольку направления прямых различны. Поэтому расстояние между прямыми равно расстоянию от K до плоскости ADS.</p>"
        "<p>Опустим высоту KH треугольника PKS на SP. Прямая KH перпендикулярна SP и AD, поскольку AD перпендикулярна всему сечению SPK. Значит, KH перпендикулярна плоскостям ADS и α. Пусть L — точка пересечения KH с MN, тогда искомое расстояние до α равно KL.</p>"
        + line(r"\frac{KL}{KH}=\frac{KN}{KP}=" + value(q["ratio"]))
        + "<p>Равенство следует из подобия прямоугольных треугольников KNL и KPH по общему углу при K.</p>"
    )
    second = (
        "<p>Обозначим ребро пирамиды через a. Высота равносторонней грани ADS равна SP. Найдём высоту пирамиды из треугольника SOP.</p>"
        + line(r"SP=\frac{a\sqrt{3}}{2}=" + value(q["l"]))
        + line(r"SO=\sqrt{SP^2-OP^2}=" + value(q["H"]))
        + "<p>Выразим высоту KH через площадь треугольника SPK.</p>"
        + line(r"KH=\frac{SO\cdot PK}{SP}=" + value(q["KH"]))
        + line(
            r"KL=KH\cdot\frac{KN}{KP}="
            + value(q["KH"])
            + r"\cdot"
            + value(q["ratio"])
            + "="
            + value(m.answer)
        )
    )
    return (
        "<center>"
        + pictures["box_distance_solution"]
        + "</center>"
        + parts(first, second)
    )


def figure_svg(m):
    points = geometry(m)
    a, height = (m.q[k] for k in ("a", "H"))

    def project(p):
        x, y, z = (float(p[0] / a), float(p[1] / a), float(p[2] / height))
        return 15.125 + 129.451 * x + 198.146 * y, 317.6218 - 70.7665 * x - 259.4198 * z

    screen = {name: project(point) for name, point in points.items()}
    root = ET.Element(_tag("svg"), {"viewBox": "0 0 360 334"})
    black = {"stroke": "#0D0F0F", "stroke-width": "1", "stroke-linecap": "round"}
    dashed = black | {"stroke-dasharray": "7.5,3"}
    blue = dashed | {"stroke": "#143B8F"}
    for names, style in (
        (("SA", "SB", "SC", "AB", "BC", "SK"), black),
        (("SD", "AD", "CD", "SO", "PK", "SP", "MN"), dashed),
        (("KH",), blue),
    ):
        for start, end in names:
            _line(root, screen[start], screen[end], style, f"edge-{start}{end}")
    marker_style = black | {"stroke": "#143B8F"}
    for foot, side in (("H", "P"), ("L", "N")):
        corners = marker(points, project, foot, side, "K", a / 55)
        for i, (start, end) in enumerate(pairwise(corners)):
            _line(root, start, end, marker_style, f"right-{foot}-{i}")
    boxes = []
    for name, (dx, dy) in LABEL_POSITIONS.items():
        x, y = screen[name]
        w, h = 11, 12
        tx, ty = _position(root, (x, y), w, h, boxes, (x + dx, y + dy))
        ET.SubElement(
            root,
            _tag("text"),
            {
                "id": f"vertex-{name}",
                "x": f"{tx:.6f}",
                "y": f"{ty + h:.6f}",
                "font-family": "Times New Roman, serif",
                "font-style": "italic",
                "font-size": "16",
                "fill": "#0D0F0F",
            },
        ).text = name
        boxes.append((tx, ty, w, h))
    return canvas_svg(root, boxes + [(x, y, 0, 0) for x, y in screen.values()])
