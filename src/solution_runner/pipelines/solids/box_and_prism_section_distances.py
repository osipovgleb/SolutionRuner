"""Distance via an extended prism or the cube's perpendicular section."""

import re
import xml.etree.ElementTree as ET

import sympy as sp

from ..core.errors import ContentPlanError
from ..probability.common import line
from ..triangles.general.angle_label_positions import _position
from ..triangles.isosceles.basic_figures import canvas_svg
from ..triangles.right.construction_svg import _line, _tag
from .measurements import positive
from .pyramid_model import root
from .spatial_metric_model import model
from .volume_section_format import value

CUBE = "cube_two_edge_midpoints_skew_distance"
PRISM = "stacked_triangular_prism_midpoint_section_distance"
MODES = {CUBE, PRISM}

CUBE_QUESTION = (
    r"[ВB] кубе ABCDA_1B_1C_1D_1 отмечены точки M и N [—–-] середины сторон AB и AD соответственно\. "
    r"Докажите, что прямые B_1N и CM перпендикулярны\. "
    r"Найдите расстояние между этими прямыми, если B_1N\s*=\s*(.+?)\."
)
PRISM_QUESTION = (
    r"Через вершины {vertices} правильной треугольной призмы ABCA_1B_1C_1 проведена плоскость\s*α, "
    r"параллельная прямой {line}\. Сторона основания призмы равна (.+?), а боковое ребро равно (.+?)\. "
    r"Докажите, что плоскость\s*α делит ребро {edge} пополам\. "
    r"Найдите расстояние от прямой {line} до плоскости\s*α\."
)
PRISM_VARIANTS = (
    ("AB", PRISM_QUESTION.format(vertices="A_1 и C", line="BC_1", edge="AB")),
    ("BC", PRISM_QUESTION.format(vertices="A и B_1", line="CA_1", edge="BC")),
)
PRISM_NAMES = str.maketrans("ABC", "BCA")


def read(raw):
    if match := re.fullmatch(CUBE_QUESTION, raw):
        b1n = positive(match[1])
        x = b1n / 3
        bn = sp.sqrt(5) * x
        bp = 2 * bn / 5
        pn = bn - bp
        return model(
            CUBE,
            (("b1n", b1n),),
            {"x": x, "b1n": b1n, "bp": bp, "pn": pn},
            (),
            2 * x * pn / b1n,
        )
    for variant, pattern in PRISM_VARIANTS:
        if match := re.fullmatch(pattern, raw):
            a, h = map(positive, match.groups())
            side = root(a**2 + h**2)
            diagonal = root(a**2 + 4 * h**2)
            altitude = a * sp.sqrt(3) / 2
            volume = a**2 * h * sp.sqrt(3) / 12
            area = diagonal * altitude / 2
            return model(
                PRISM,
                (("a", a), ("h", h)),
                {
                    "side": side,
                    "diagonal": diagonal,
                    "altitude": altitude,
                    "base": a**2 * sp.sqrt(3) / 8,
                    "volume": volume,
                    "area": area,
                },
                (variant,),
                3 * volume / area,
            )
    return None


def _cube(m, pictures, parts):
    q = m.q
    first = (
        "<p>Пусть P — точка пересечения BN и CM в основании куба. Точки M и N — середины соседних рёбер.</p>"
        + line(
            r"\tg\angle MBP=\frac{AN}{AB}=\frac12,\qquad \tg\angle BMP=\frac{BC}{BM}=2"
        )
        + "<p>Острые углы с взаимно обратными тангенсами дополняют друг друга до 90°. Значит, BN ⟂ CM. Поскольку BN — ортогональная проекция B₁N на основание, по теореме о трёх перпендикулярах B₁N ⟂ CM.</p>"
    )
    second = (
        "<p>Прямая CM перпендикулярна BN и направлению BB₁. Поэтому она перпендикулярна плоскости BB₁N. Пусть Q — основание перпендикуляра из P к B₁N. Тогда PQ — общий перпендикуляр к данным прямым.</p>"
        "<center>" + pictures["image_2"] + "</center>"
        "<p>Пусть ребро куба равно 2x. Выразим BN через x, а затем найдём x из прямоугольного треугольника BB₁N.</p>"
        + line(r"BN=\sqrt{(2x)^2+x^2}=x\sqrt{5},\qquad B_1N=\sqrt{(2x)^2+BN^2}=3x")
        + line(r"x=\frac{B_1N}{3}=\frac{" + value(q["b1n"]) + "}{3}=" + value(q["x"]))
        + "<p>Треугольники ABN и MBC имеют равные пары катетов, поэтому CM = BN. Отрезок BP — высота треугольника MBC.</p>"
        + line(r"BP=\frac{BM\cdot BC}{CM}=\frac25 BN=" + value(q["bp"]))
        + line(r"PN=BN-BP=\frac35 BN=" + value(q["pn"]))
        + "<p>Прямоугольные треугольники PQN и BB₁N подобны по общему углу при N.</p>"
        + line(r"PQ=BB_1\cdot\frac{PN}{B_1N}=" + value(m.answer))
    )
    return "<center>" + pictures["image_1"] + "</center>" + parts(first, second)


def _prism(m, pictures, parts):
    q = m.q
    first = (
        "<p>Достроим снизу равную призму ABCA₂B₂C₂ с общим основанием ABC. В плоскости боковых граней отрезки B₂C и BC₁ параллельны, поскольку у них равные вертикальные и горизонтальные составляющие. Значит, B₂ принадлежит α.</p>"
        "<p>Пусть M — точка пересечения A₁B₂ с AB. Прямоугольные треугольники A₁AM и B₂BM подобны по вертикальным углам при M. Их катеты A₁A и B₂B равны, поэтому AM = MB.</p>"
    )
    second_intro = (
        "<p>Тетраэдр A₁B₂CB состоит из тетраэдров A₁MCB и B₂MCB с общим основанием MCB и равными высотами. Вычислим объём через эту общую грань.</p>"
        + line(r"S_{MCB}=\frac12 BM\cdot\frac{AB\sqrt{3}}{2}=" + value(q["base"]))
        + line(r"V_{A_1B_2CB}=2\cdot\frac13 A_1A\cdot S_{MCB}=" + value(q["volume"]))
        + "<p>Искомое расстояние равно высоте из B к грани A₁B₂C, поскольку B лежит на BC₁, а грань лежит в α. Найдём площадь этой равнобедренной грани.</p>"
        + line(r"A_1C=B_2C=\sqrt{AB^2+AA_1^2}=" + value(q["side"]))
        + line(r"A_1B_2=\sqrt{AB^2+(2AA_1)^2}=" + value(q["diagonal"]))
    )
    second_tail = (
        line(r"h_C=\sqrt{A_1C^2-\left(A_1B_2/2\right)^2}=" + value(q["altitude"]))
        + line(r"S_{A_1B_2C}=\frac12 A_1B_2\cdot h_C=" + value(q["area"]))
        + line(r"d=\frac{3V_{A_1B_2CB}}{S_{A_1B_2C}}=" + value(m.answer))
    )
    if m.names == ("BC",):
        first, second_intro, second_tail = (
            text.translate(PRISM_NAMES) for text in (first, second_intro, second_tail)
        )
    return (
        "<center>"
        + pictures["image_1"]
        + "</center>"
        + parts(
            first,
            second_intro + "<center>" + pictures["image_2"] + "</center>" + second_tail,
        )
    )


def render(m, pictures):
    from .spatial_distance_proofs import parts

    proof = _cube if m.mode == CUBE else _prism
    return proof(m, pictures, parts)


def section_svg(m, slot):
    if slot != "image_2":
        raise ContentPlanError(
            "only the equilateral-base prism section has a reviewed generator"
        )
    base, height = (float(m.q[k]) for k in ("diagonal", "altitude"))
    scale = 230 / max(base, height)
    width, height = base * scale, height * scale
    left, right, top, middle = (
        (30, height + 28),
        (30 + width, height + 28),
        (30 + width / 2, 28),
        (30 + width / 2, height + 28),
    )
    root_svg = ET.Element(
        _tag("svg"), {"viewBox": f"0 0 {width + 64:.6f} {height + 61:.6f}"}
    )
    blue = {"stroke": "#143B8F", "stroke-width": "1.1", "stroke-linecap": "round"}
    black = blue | {"stroke": "#0D0F0F"}
    _line(root_svg, left, top, blue, "side-left")
    _line(root_svg, top, right, blue, "side-right")
    _line(root_svg, left, right, blue, "side-base")
    _line(root_svg, top, middle, black, "altitude")
    x, y = middle
    marker = min(width / 12, height / 7, 14)
    _line(root_svg, (x, y - marker), (x + marker, y - marker), black, "right-0")
    _line(root_svg, (x + marker, y - marker), (x + marker, y), black, "right-1")
    for i, dx in enumerate((-width / 4, width / 4)):
        tick = min(height / 6, 6)
        _line(root_svg, (x + dx, y - tick), (x + dx, y + tick), blue, f"equal-side-{i}")
    anchors = ("A_1", "B_2", "C") if m.names == ("AB",) else ("B_1", "C_2", "A")
    boxes = []
    for name, point, offset in zip(
        anchors, (left, right, top), ((-14, 6), (4, 6), (-3, -20)), strict=True
    ):
        x, y = point
        w, h = (19 if "_" in name else 12), 12
        tx, ty = _position(root_svg, point, w, h, boxes, (x + offset[0], y + offset[1]))
        ET.SubElement(
            root_svg,
            _tag("text"),
            {
                "id": f"vertex-{name}",
                "x": f"{tx:.6f}",
                "y": f"{ty + h:.6f}",
                "font-family": "Times New Roman, serif",
                "font-style": "italic",
                "font-size": "17",
                "fill": "#0D0F0F",
            },
        ).text = name.replace("_1", "₁").replace("_2", "₂")
        boxes.append((tx, ty, w, h))
    return canvas_svg(root_svg, boxes)
