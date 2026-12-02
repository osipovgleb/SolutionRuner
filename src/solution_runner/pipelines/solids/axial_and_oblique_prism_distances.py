"""Axial-section and volume methods for regular-base prisms."""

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
from .pyramid_model import root
from .spatial_metric_model import model
from .spatial_plane_svg import marker
from .volume_section_format import value

AXIAL = "hexagonal_prism_axial_section_line_plane_distance"
OBLIQUE = "oblique_triangular_prism_vertical_diagonal_distance"
MODES = {AXIAL, OBLIQUE}

HEXAGON = r"ABCDEFA_1B_1C_1D_1E_1F_1"
AXIAL_QUESTION = (
    rf"Диагонали BE и DF основания ABCDEF правильной шестиугольной призмы {HEXAGON} "
    r"пересекаются в точке P, а диагонали FE_1 и EF_1 боковой грани EFF_1E_1 пересекаются в точке Q\. "
    r"Докажите, что прямая QP параллельна плоскости CB_1E_1\. Найдите расстояние между прямой QP "
    rf"и плоскостью CB_1E_1, если сторона основания призмы {HEXAGON} равна (.+?), а ее высота равна (.+?)\."
)
OBLIQUE_QUESTION = (
    r"Основанием треугольной призмы (?:ABCA_1B_1C_1|ABC_1B_1C_1) является правильный треугольник ABC "
    r"со стороной (.+?), а боковое ребро равно (.+?)\. Диагональ боковой грани A_1B перпендикулярна плоскости основания\. "
    r"Точка M [—–-] середина стороны BC\. Докажите, что прямые AM и A_1C перпендикулярны\. "
    r"Найдите расстояние между прямыми A_1C и BC_1\."
)


def read(raw):
    if match := re.fullmatch(AXIAL_QUESTION, raw):
        a, h = map(positive, match.groups())
        om = a * sp.sqrt(3) / 2
        diagonal = root(om**2 + h**2)
        return model(
            AXIAL,
            (("a", a), ("h", h)),
            {"om": om, "h": h, "diagonal": diagonal},
            (),
            om * h / diagonal,
        )
    if match := re.fullmatch(OBLIQUE_QUESTION, raw):
        a, edge = map(positive, match.groups())
        h = root(edge**2 - a**2)
        diagonal = root(h**2 + a**2)
        base_area = a**2 * sp.sqrt(3) / 4
        bd = a * sp.sqrt(3)
        face_altitude = root(diagonal**2 - bd**2 / 4)
        section_area = bd * face_altitude / 2
        return model(
            OBLIQUE,
            (("a", a), ("edge", edge)),
            {
                "a": a,
                "h": h,
                "diag": diagonal,
                "base_area": base_area,
                "bd": bd,
                "face_altitude": face_altitude,
                "section_area": section_area,
                "volume": base_area * h / 3,
            },
            (),
            base_area * h / section_area,
        )
    return None


def _axial(m, pictures, parts):
    q = m.q
    first = (
        "<p>Диагональ BE — ось симметрии правильного шестиугольника, поэтому P — середина DF. Диагонали прямоугольника EFF₁E₁ делятся пополам, поэтому Q — середина FE₁. Значит, PQ — средняя линия треугольника FDE₁ и PQ ∥ DE₁.</p>"
        "<p>В основании CD ∥ BE, а BE ∥ B₁E₁. Поэтому плоскость CB₁E₁ содержит прямую CD, а значит, и DE₁. Прямая PQ имеет направление DE₁. Точка P находится на BE, а эта прямая лежит в основании и параллельна CD, линии пересечения основания с плоскостью CB₁E₁. Следовательно, PQ параллельна плоскости.</p>"
    )
    second = (
        "<p>Искомое расстояние равно расстоянию от P до плоскости. Прямая BE параллельна плоскости и содержит P и центр основания O, поэтому можно найти расстояние от O.</p>"
        "<p>Пусть O₁ — центр верхнего основания, M — середина CD. Плоскость OO₁M перпендикулярна CD и пересекает плоскость CB₁E₁ по O₁M. Поэтому перпендикуляр OH из O к O₁M даёт искомое расстояние.</p>"
        "<center>"
        + pictures["image_2"]
        + "</center>"
        + line(
            r"OM=\frac{a\sqrt{3}}{2}="
            + value(q["om"])
            + r",\qquad OO_1="
            + value(q["h"])
        )
        + line(r"O_1M=\sqrt{OO_1^2+OM^2}=" + value(q["diagonal"]))
        + "<p>Выразим OH через площадь прямоугольного треугольника OO₁M.</p>"
        + line(r"OH=\frac{OO_1\cdot OM}{O_1M}=" + value(m.answer))
    )
    return "<center>" + pictures["image_1"] + "</center>" + parts(first, second)


def _oblique(m, pictures, parts):
    q = m.q
    first = "<p>В равностороннем треугольнике ABC медиана AM является высотой, поэтому AM ⟂ BC. Точка B — проекция A₁ на основание, значит, BC — проекция A₁C. По теореме о трёх перпендикулярах AM ⟂ A₁C.</p>"
    second = (
        "<p>В плоскости грани AA₁C₁C проведём через C₁ прямую, параллельную A₁C, до пересечения с продолжением AC за C в D. В параллелограмме A₁C₁DC имеем CD = A₁C₁. Плоскость BC₁D содержит BC₁ и параллельна A₁C. Проекция A₁C на неё пересекает BC₁, поэтому искомое расстояние равно высоте тетраэдра BCDC₁ из C.</p>"
        "<p>Боковые рёбра призмы параллельны и равны. Поэтому C₁ находится на той же высоте, что и A₁, а проекция BC₁ на основание равна и параллельна AC.</p>"
        + line(
            r"A_1B=\sqrt{AA_1^2-AB^2}="
            + value(q["h"])
            + r",\qquad CD=A_1C_1="
            + value(q["a"])
        )
        + line(r"BC_1=C_1D=A_1C=\sqrt{A_1B^2+BC^2}=" + value(q["diag"]))
        + "<p>Угол BCD дополняет угол BCA до 180°, поэтому равен 120°. Вычислим объём через основание BCD.</p>"
        + line(r"S_{BCD}=\frac12 BC\cdot CD\sin120^\circ=" + value(q["base_area"]))
        + line(r"V_{BCDC_1}=\frac13 S_{BCD}\cdot A_1B=" + value(q["volume"]))
        + "<p>В треугольнике BC₁D боковые стороны равны. Найдём основание по теореме косинусов, затем высоту из C₁.</p>"
        + line(r"BD=\sqrt{BC^2+CD^2-2BC\cdot CD\cos120^\circ}=" + value(q["bd"]))
        + line(r"h_{C_1}=\sqrt{BC_1^2-(BD/2)^2}=" + value(q["face_altitude"]))
        + line(r"S_{BC_1D}=\frac12 BD\cdot h_{C_1}=" + value(q["section_area"]))
        + line(r"d=\frac{3V_{BCDC_1}}{S_{BC_1D}}=" + value(m.answer))
    )
    return "<center>" + pictures["image_1"] + "</center>" + parts(first, second)


def render(m, pictures):
    from .spatial_distance_proofs import parts

    proof = _axial if m.mode == AXIAL else _oblique
    return proof(m, pictures, parts)


def axial_svg(m, slot):
    if slot != "image_2":
        raise ContentPlanError("only the axial section has a reviewed generator")
    om, h = m.q["om"], m.q["h"]
    o, m_point, upper = sp.zeros(2, 1), sp.Matrix([om, 0]), sp.Matrix([0, h])
    hypotenuse = upper - m_point
    foot = m_point - m_point.dot(hypotenuse) / hypotenuse.dot(hypotenuse) * hypotenuse
    geometry = {
        "O": o,
        "M": m_point,
        "O_1": upper,
        "H": foot,
        "left": sp.Matrix([-om, 0]),
        "left_top": sp.Matrix([-om, h]),
        "right_top": sp.Matrix([om, h]),
    }
    scale = 240 / max(float(2 * om), float(h))
    width, height = float(2 * om) * scale, float(h) * scale

    def project(p):
        return 30 + float(p[0] + om) * scale, 30 + float(h - p[1]) * scale

    screen = {name: project(p) for name, p in geometry.items()}
    root = ET.Element(
        _tag("svg"), {"viewBox": f"0 0 {width + 65:.6f} {height + 65:.6f}"}
    )
    black = {"stroke": "#0D0F0F", "stroke-width": "1", "stroke-linecap": "round"}
    blue = black | {"stroke": "#143B8F"}
    for names in (
        ("left", "left_top"),
        ("left_top", "right_top"),
        ("right_top", "M"),
        ("M", "left"),
        ("O", "O_1"),
        ("O_1", "M"),
    ):
        _line(
            root, screen[names[0]], screen[names[1]], black, "edge-" + "-".join(names)
        )
    _line(root, screen["O"], screen["H"], blue, "edge-O-H")
    corners = marker(geometry, project, "H", "O", "O_1", min(om, h) / 13)
    for i, (start, end) in enumerate(pairwise(corners)):
        _line(root, start, end, black, f"right-H-{i}")
    boxes = []
    for name, (dx, dy) in {
        "O_1": (-5, -19),
        "O": (-5, 5),
        "M": (6, 5),
        "H": (9, -15),
    }.items():
        x, y = screen[name]
        dx_label, dy_label = (18 if name == "O_1" else 11), 12
        tx, ty = _position(root, (x, y), dx_label, dy_label, boxes, (x + dx, y + dy))
        ET.SubElement(
            root,
            _tag("text"),
            {
                "id": f"vertex-{name}",
                "x": f"{tx:.6f}",
                "y": f"{ty + dy_label:.6f}",
                "font-family": "Times New Roman, serif",
                "font-style": "italic",
                "font-size": "16",
                "fill": "#0D0F0F",
            },
        ).text = "O₁" if name == "O_1" else name
        boxes.append((tx, ty, dx_label, dy_label))
    return canvas_svg(root, boxes)
