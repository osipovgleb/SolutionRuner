"""Distance and the altitude foot for equally inclined tetrahedron edges."""

import re
import xml.etree.ElementTree as ET
from itertools import pairwise

import sympy as sp

from ..probability.common import line
from ..triangles.general.angle_label_positions import _position
from ..triangles.isosceles.basic_figures import canvas_svg
from ..triangles.right.construction_svg import _line, _tag
from .measurements import positive
from .pyramid_model import root
from .spatial_metric_model import model
from .spatial_plane_svg import marker
from .volume_section_format import value

MODE = "tetrahedron_equal_inclination_skew_distance"
MODES = {MODE}
QUESTION = (
    r"[ВB] основании пирамиды ABCD лежит правильный треугольник ABC\. "
    r"Все боковые ребра наклонены к основанию под одним и тем же углом\. "
    r"Докажите, что прямые AB и CD перпендикулярны\. "
    r"Найдите расстояние между прямыми AB и CD, если AB\s*=\s*(.+?), AD\s*=\s*(.+?)\."
)


def read(raw):
    match = re.fullmatch(QUESTION, raw)
    if not match:
        return None
    a, e = map(positive, match.groups())
    height = root(e**2 - a**2 / 3)
    cm, dm = a * sp.sqrt(3) / 2, root(e**2 - a**2 / 4)
    cn = sp.simplify((cm**2 + e**2 - dm**2) / (2 * e))
    return model(
        MODE,
        (("a", a), ("e", e)),
        {
            "a": a,
            "H": height,
            "e": e,
            "CM": cm,
            "DM": dm,
            "CN": cn,
            "foot_fraction": cn / e,
        },
        (),
        root(cm**2 - cn**2),
    )


def geometry(m):
    a, h, cm, fraction = (m.q[k] for k in ("a", "H", "CM", "foot_fraction"))
    a_point, b, c = (sp.Matrix(v) for v in ((0, -a / 2, 0), (0, a / 2, 0), (cm, 0, 0)))
    middle = (a_point + b) / 2
    centre = middle + (c - middle) / 3
    d = centre + sp.Matrix([0, 0, h])
    return {
        "A": a_point,
        "B": b,
        "C": c,
        "D": d,
        "H": centre,
        "M": middle,
        "N": c + fraction * (d - c),
    }


def render(m, pictures):
    from .spatial_distance_proofs import parts

    q = m.q
    first = (
        "<p>Пусть H — проекция D на основание. Так как боковые рёбра наклонены под одним углом, прямоугольные треугольники DAH, DBH и DCH равны по катету DH и острому углу. Значит, DA = DB = DC, а H — центр равностороннего треугольника ABC.</p>"
        "<p>Пусть M — середина AB. Центр H лежит на высоте CM. Прямые CM и DH перпендикулярны AB, поэтому плоскость CDM перпендикулярна AB. Прямая CD лежит в этой плоскости, откуда AB ⟂ CD.</p>"
    )
    second = (
        "<p>Опустим из M перпендикуляр MN на прямую CD. Он лежит в плоскости CDM и перпендикулярен AB, поэтому его длина равна искомому расстоянию.</p>"
        + line(r"CM=\frac{AB\sqrt{3}}{2}=" + value(q["CM"]))
        + "<p>Так как DA = DB, медиана DM треугольника DAB является высотой.</p>"
        + line(
            r"DM=\sqrt{DA^2-AM^2}=" + value(q["DM"]) + r",\qquad CD=DA=" + value(q["e"])
        )
        + "<p>Положим CN = x. Так как проекция CM на CD имеет положительную длину в направлении от C к D, точка N лежит на луче CD. Тогда квадрат DN равен (CD − x)² и при продолжении за D.</p>"
        + line(r"CM^2-x^2=MN^2=DM^2-(CD-x)^2")
        + line(r"x=\frac{CM^2+CD^2-DM^2}{2CD}=" + value(q["CN"]))
    )
    if q["foot_fraction"] > 1:
        second += "<p>Получили CN > CD. Точка N лежит на продолжении CD за D, как показано на чертеже.</p>"
    second += line(r"MN=\sqrt{CM^2-CN^2}=" + value(m.answer))
    return (
        "<center>"
        + pictures["box_distance_solution"]
        + "</center>"
        + parts(first, second)
    )


def figure_svg(m):
    p = geometry(m)
    a, h, cm = (m.q[k] for k in ("a", "H", "CM"))

    def project(v):
        x, y, z = (float(v[0] / cm), float(v[1] / a), float(v[2] / h))
        return 255 - 233 * x + 70 * y, 244 - 132 * y - 210 * z

    screen = {name: project(v) for name, v in p.items()}
    root = ET.Element(_tag("svg"), {"viewBox": "0 0 310 330"})
    black = {"stroke": "#0D0F0F", "stroke-width": "1", "stroke-linecap": "round"}
    dashed = black | {"stroke-dasharray": "7.5,3"}
    blue = black | {"stroke": "#143B8F"}
    for names, style in (
        (("AB", "CA", "DA", "DB", "DC", "DM"), black),
        (("BC", "DH", "CM"), dashed),
        (("MN",), blue),
    ):
        for u, v in names:
            _line(root, screen[u], screen[v], style, "edge-" + u + v)
    if m.q["foot_fraction"] > 1:
        _line(root, screen["D"], screen["N"], dashed, "edge-DN")
    corners = marker(p, project, "N", "C", "M", min(a, (p["N"] - p["M"]).norm()) / 20)
    for i, (start, end) in enumerate(pairwise(corners)):
        _line(root, start, end, blue, f"right-N-{i}")
    boxes = []
    for name, (dx, dy) in {
        "A": (-4, 5),
        "B": (6, -6),
        "C": (-15, -4),
        "D": (-16, -16),
        "H": (-5, 5),
        "M": (8, -5),
        "N": (6, -11),
    }.items():
        x, y = screen[name]
        w, h_label = 12, 12
        tx, ty = _position(root, (x, y), w, h_label, boxes, (x + dx, y + dy))
        ET.SubElement(
            root,
            _tag("text"),
            {
                "id": f"vertex-{name}",
                "x": f"{tx:.6f}",
                "y": f"{ty + h_label:.6f}",
                "font-family": "Times New Roman, serif",
                "font-style": "italic",
                "font-size": "16",
                "fill": "#0D0F0F",
            },
        ).text = name
        boxes.append((tx, ty, w, h_label))
    return canvas_svg(root, boxes + [(x, y, 0, 0) for x, y in screen.values()])
