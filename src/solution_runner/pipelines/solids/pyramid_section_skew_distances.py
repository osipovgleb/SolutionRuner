"""Geometric distances for two reviewed quadrilateral pyramid sections."""

import re

import sympy as sp

from ..core.errors import ContentPlanError
from ..probability.common import line
from .measurements import positive
from .pyramid_model import regular, root
from .spatial_metric_model import model
from .volume_section_format import value

RHOMBUS = "rhombus_pyramid_altitude_skew_distance"
MIDPOINT = "square_pyramid_midpoint_parallel_section_distance"
VERTICAL_EDGE = "rectangular_pyramid_vertical_edge_length"
MODES = {RHOMBUS, MIDPOINT, VERTICAL_EDGE}

RHOMBUS_QUESTION = (
    r"Дана четырехугольная пирамида SABCD, в основании которой лежит ромб ABCD со стороной (.+?)\. "
    r"Известно, что SA\s*=\s*SC\s*=\s*(.+?), SB\s*=\s*(.+?) и AC\s*=\s*(.+?)\. "
    r"Докажите, что ребро SD перпендикулярно плоскости основания пирамиды SABCD\. "
    r"Найдите расстояние между прямыми AC и SB\."
)
VERTICAL_EDGE_QUESTION = (
    r"[ВB] основании четырехугольной пирамиды SABCD лежит прямоугольник ABCD со сторонами AB\s*=\s*(.+?) и BC\s*=\s*(.+?)\. "
    r"Длины боковых ребер пирамиды равны SA\s*=\s*(.+?), SB\s*=\s*(.+?), SD\s*=\s*(.+?)\. "
    r"Докажите, что SA [—–-] высота пирамиды\. Найдите длину ребра SC\."
)
MIDPOINT_QUESTION = (
    r"[ВB] правильной четырехугольной пирамиде SABCD с вершиной S точки M и N середины ребер SC и AD соответственно\. "
    r"Плоскость α проходит через прямую BM параллельно SN\. Докажите, что плоскость α делит ребро CD "
    r"в отношении (.+?)\s*:\s*(.+?)\. Найдите расстояние от прямой SN до плоскости α, "
    r"если сторона основания пирамиды равна (.+?), а боковое ребро равно (.+?)\."
)


def read(raw):
    if match := re.fullmatch(RHOMBUS_QUESTION, raw):
        a, e, sb, ac = map(positive, match.groups())
        ao = ac / 2
        bo, so = root(a**2 - ao**2), root(e**2 - ao**2)
        sd_squared = sp.simplify(2 * (so**2 + bo**2) - sb**2)
        if sd_squared != sp.simplify(e**2 - a**2) or sd_squared != sp.simplify(
            sb**2 - 4 * bo**2
        ):
            raise ContentPlanError(
                "the given lengths do not make SD perpendicular to the base"
            )
        sd = root(sd_squared)
        cos_sob = (so**2 + bo**2 - sb**2) / (2 * so * bo)
        return model(
            RHOMBUS,
            (("a", a), ("e", e), ("sb", sb), ("ac", ac)),
            {"ao": ao, "bo": bo, "so": so, "sd": sd, "cos_sob": cos_sob},
            (),
            sd * bo / sb,
        )
    if match := re.fullmatch(MIDPOINT_QUESTION, raw.replace(r"\colon", ":")):
        left, right, a, e = map(positive, match.groups())
        if left / right != sp.Rational(1, 2):
            raise ContentPlanError(
                "the claimed ratio does not match the midpoint section"
            )
        q = regular("square", {"a": a, "e": e})
        q.update(
            CL=2 * a / 3,
            CM=e / 2,
            HM=q["H"] / 2,
            SABN=a**2 / 4,
            SDNL=a**2 / 12,
            SABLD=2 * a**2 / 3,
            SNLB=a**2 / 3,
            cosine=a / (2 * e),
            MB=root(a**2 / 2 + e**2 / 4),
            ML=root(a**2 / 9 + e**2 / 4),
            BL=a * sp.sqrt(13) / 3,
        )
        mb, ml, bl = (q[k] for k in ("MB", "ML", "BL"))
        p = (mb + ml + bl) / 2
        q.update(
            VNLBM=q["SNLB"] * q["HM"] / 3, SMLB=root(p * (p - mb) * (p - ml) * (p - bl))
        )
        return model(MIDPOINT, (("a", a), ("e", e)), q, (), 3 * q["VNLBM"] / q["SMLB"])
    if match := re.fullmatch(VERTICAL_EDGE_QUESTION, raw):
        a, b, sa, sb, sd = map(positive, match.groups())
        if (
            sp.simplify(sb**2 - sa**2 - a**2) != 0
            or sp.simplify(sd**2 - sa**2 - b**2) != 0
        ):
            raise ContentPlanError("the given lengths do not make SA an altitude")
        diagonal = root(a**2 + b**2)
        return model(
            VERTICAL_EDGE,
            (("a", a), ("b", b), ("sa", sa)),
            {
                "sa": sa,
                "sb2": sb**2,
                "sd2": sd**2,
                "a2": a**2,
                "b2": b**2,
                "ac": diagonal,
            },
            (),
            root(sa**2 + diagonal**2),
        )
    return None


def _rhombus(m, pictures, parts):
    q = m.q
    first = (
        "<p>Пусть O — точка пересечения диагоналей ромба. Диагонали перпендикулярны и делятся в O пополам. Так как SA = SC, в треугольнике ASC медиана SO является высотой.</p>"
        + line(
            r"AO=\frac{AC}{2}="
            + value(q["ao"])
            + r",\qquad BO=DO=\sqrt{AB^2-AO^2}="
            + value(q["bo"])
        )
        + line(r"SO=\sqrt{SA^2-AO^2}=" + value(q["so"]))
        + "<p>По теореме косинусов в треугольнике SOB найдём косинус угла при O. Лучи OB и OD противоположны.</p>"
        + line(
            r"\cos\angle SOB=\frac{SO^2+BO^2-SB^2}{2SO\cdot BO}=" + value(q["cos_sob"])
        )
        + line(r"\cos\angle SOD=-\cos\angle SOB=" + value(-q["cos_sob"]))
        + line(r"SD=\sqrt{SO^2+OD^2-2SO\cdot OD\cos\angle SOD}=" + value(q["sd"]))
        + "<p>Получаем SD² = SB² − BD² и SD² = SA² − AD². По обратной теореме Пифагора SD перпендикулярна DB и DA. Эти прямые пересекаются в основании, поэтому SD перпендикулярна плоскости ABCD.</p>"
    )
    second = (
        "<p>Диагональ AC перпендикулярна BD и направлению SD, поэтому перпендикулярна плоскости SBD. Опустим из O перпендикуляр OH на SB. Отрезок OH лежит в плоскости SBD, поэтому перпендикулярен и AC.</p>"
        "<center>"
        + pictures["image_2"]
        + "</center>"
        + "<p>Треугольники BOH и BSD подобны по общему углу при B и прямому углу.</p>"
        + line(r"\frac{OH}{SD}=\frac{BO}{BS}")
        + line(r"OH=\frac{SD\cdot BO}{BS}=" + value(m.answer))
    )
    return "<center>" + pictures["image_1"] + "</center>" + parts(first, second)


def _midpoint(m, pictures, parts):
    q = m.q
    first = (
        "<p>Пусть K — середина CN. Отрезок MK — средняя линия треугольника CSN, поэтому MK ∥ SN и лежит в α. Прямая BK лежит в основании и в α. Обозначим её пересечение с CD через L.</p>"
        "<p>Пусть P — точка пересечения CN с продолжением AB за A. Прямоугольные треугольники CDN и PAN равны, поскольку DN = AN и углы при N вертикальны. Отсюда CN = PN и CD = PA. Так как CL ∥ BP, треугольники CLK и PBK подобны.</p>"
        + line(r"\frac{CL}{BP}=\frac{CK}{KP}=\frac{CN/2}{CN/2+CN}=\frac13")
        + line(r"BP=PA+AB=2AB,\qquad CL=\frac23 CD,\qquad DL=\frac13 CD")
        + line(r"DL:LC=1:2")
    )
    second = (
        "<p>Плоскость α содержит сечение MLB. Искомое расстояние равно высоте тетраэдра MNLB, проведённой из N к этой грани. Вычислим объём через сечение основания пирамиды. Четырёхугольник ABLD — трапеция, из площади которой вычтем площади ABN и DNL.</p>"
        + line(
            r"S_{ABN}=\frac12 AN\cdot AB="
            + value(q["SABN"])
            + r",\qquad S_{DNL}=\frac12 DN\cdot DL="
            + value(q["SDNL"])
        )
        + line(r"S_{ABLD}=\frac12(AB+DL)\cdot AD=" + value(q["SABLD"]))
        + line(r"S_{NLB}=S_{ABLD}-S_{ABN}-S_{DNL}=" + value(q["SNLB"]))
        + "<p>Пусть O — центр основания. Поскольку M — середина SC, её высота над основанием вдвое меньше высоты пирамиды.</p>"
        + line(
            r"SN=\sqrt{SD^2-DN^2}="
            + value(q["l"])
            + r",\qquad SO=\sqrt{SN^2-(AB/2)^2}="
            + value(q["H"])
        )
        + line(
            r"h_M=\frac12 SO="
            + value(q["HM"])
            + r",\qquad V_{MNLB}=\frac13 S_{NLB}h_M="
            + value(q["VNLBM"])
        )
        + "<p>Найдём стороны треугольника MLB. Углы SCB и SCD равны углам при основании равнобедренных боковых граней. Обозначим этот угол через β.</p>"
        + line(
            r"\cos\beta=\frac{AB}{2SC}="
            + value(q["cosine"])
            + r",\qquad CM=\frac12 SC="
            + value(q["CM"])
            + r",\qquad CL="
            + value(q["CL"])
        )
        + line(r"MB=\sqrt{BC^2+CM^2-2BC\cdot CM\cos\beta}=" + value(q["MB"]))
        + line(r"ML=\sqrt{CL^2+CM^2-2CL\cdot CM\cos\beta}=" + value(q["ML"]))
        + line(r"BL=\sqrt{BC^2+CL^2}=" + value(q["BL"]))
        + "<p>Пусть p — полупериметр треугольника MLB. Применим формулу Герона и выразим высоту из N через объём.</p>"
        + line(r"S_{MLB}=\sqrt{p(p-MB)(p-ML)(p-BL)}=" + value(q["SMLB"]))
        + line(r"h_N=\frac{3V_{MNLB}}{S_{MLB}}=" + value(m.answer))
    )
    return "<center>" + pictures["image_1"] + "</center>" + parts(first, second)


def _vertical_edge(m, pictures, parts):
    q = m.q
    first = (
        "<p>В прямоугольнике ABCD сторона AD равна BC. Проверим равенства для треугольников SAB и SAD.</p>"
        + line(
            r"SB^2="
            + value(q["sb2"])
            + "="
            + value(q["sa"] ** 2)
            + "+"
            + value(q["a2"])
            + "=SA^2+AB^2"
        )
        + line(
            r"SD^2="
            + value(q["sd2"])
            + "="
            + value(q["sa"] ** 2)
            + "+"
            + value(q["b2"])
            + "=SA^2+AD^2"
        )
        + "<p>По обратной теореме Пифагора SA ⟂ AB и SA ⟂ AD. Так как AB и AD пересекаются и лежат в основании, SA перпендикулярна основанию и является высотой пирамиды.</p>"
    )
    second = (
        "<p>Сначала найдём диагональ основания по теореме Пифагора. Затем применим ту же теорему к треугольнику SAC, прямоугольному при A.</p>"
        + line(r"AC=\sqrt{AB^2+BC^2}=" + value(q["ac"]))
        + line(r"SC=\sqrt{SA^2+AC^2}=" + value(m.answer))
    )
    return "<center>" + pictures["image_1"] + "</center>" + parts(first, second)


def render(m, pictures):
    from .spatial_distance_proofs import parts

    proof = {RHOMBUS: _rhombus, MIDPOINT: _midpoint, VERTICAL_EDGE: _vertical_edge}[
        m.mode
    ]
    return proof(m, pictures, parts)
