"""Reviewed spatial distances via an extended prism, a tetrahedron, or a rhombus."""

import re

import sympy as sp

from ..core.errors import ContentPlanError
from ..probability.common import line
from .measurements import positive
from .pyramid_model import regular, root
from .spatial_metric_model import model
from .volume_section_format import value

PRISM = "extended_triangular_prism_skew_distance"
TETRA = "vertical_tetrahedron_midpoint_skew_distance"
PYRAMID = "reflected_square_pyramid_plane_distance"
BOX_PLANE = "box_midpoint_parallel_line_plane_distance"
TRIANGLE_ALTITUDE = "regular_triangle_pyramid_altitude_midpoint_distance"
MODES = {PRISM, TETRA, PYRAMID, BOX_PLANE, TRIANGLE_ALTITUDE}

PRISM_QUESTION = (
    r"[ВB] основании правильной треугольной призмы ABCA_1B_1C_1 лежит треугольник ABC\. "
    r"На прямой AA_1 отмечена точка D так, что A_1 [—–-] середина AD\. "
    r"На прямой B_1C_1 отмечена точка E так, что C_1 [—–-] середина B_1E\. "
    r"Докажите, что прямые A_1B_1 и DE перпендикулярны\. "
    r"Найдите расстояние между прямыми AB и DE, если AB\s*=\s*(.+?), а AA_1\s*=\s*(.+?)\."
)
TETRA_QUESTION = (
    r"Основанием пирамиды ABCD является равносторонний треугольник ABC, длина стороны которого равна (.+?)\. "
    r"Боковое ребро CD перпендикулярно плоскости основания и имеет длину (.+?)\. "
    r"Пусть M [—–-] середина ребра BC, а N [—–-] середина ребра AB\. "
    r"Докажите, что угол между прямыми DM и CN равен (.+?)°\. "
    r"Найдите расстояние между прямыми DM и CN\."
)
TETRA_APEX_S_QUESTION = (
    r"Основанием пирамиды SABC является равносторонний треугольник ABC, длина стороны которого равна (.+?)\. "
    r"Боковое ребро SC перпендикулярно плоскости основания и имеет длину (.+?)\. "
    r"Точки M и N [—–-] середины ребер BC и AB соответственно\. "
    r"Докажите, что угол между прямыми SM и CN равен (.+?)°\. "
    r"Найдите расстояние между SM и CN\."
)
TETRA_PROJECTED_QUESTION = (
    r"Основанием треугольной пирамиды SABC является равносторонний треугольник ABC со стороной (.+?)\. "
    r"Боковое ребро SC перпендикулярно плоскости основания и равно (.+?)\. "
    r"Точки E и D [—–-] середины ребер BC и AB соответственно\. "
    r"Докажите, что угол между SE и CD равен (.+?)°\. "
    r"Найдите расстояние между прямыми SE и CD\."
)
BOX_PLANE_QUESTION = (
    r"Точка M [—–-] середина ребра BC параллелепипеда ABCDA_1B_1C_1D_1\. "
    r"Докажите, что плоскость AMB_1 параллельна прямой A_1C\. "
    r"Найдите расстояние между прямой A_1C и плоскостью AMB_1, если параллелепипед прямоугольный, "
    r"AB\s*=\s*(.+?), AD\s*=\s*(.+?) и AA_1\s*=\s*(.+?)\."
)
TRIANGLE_ALTITUDE_QUESTION = (
    r"[ВB] правильной треугольной пирамиде SABC боковое ребро равно (.+?), "
    r"а высота пирамиды SO равна (.+?), точки M и T [—–-] середины отрезков BC и SM соответственно\. "
    r"Докажите, что AT [—–-] высота пирамиды, проведенная к грани SBC\. "
    r"Найдите расстояние между прямыми AT и SB\."
)
PYRAMID_QUESTION = (
    r"Точка Q симметрична вершине S правильной четырехугольной пирамиды SABCD относительно плоскости основания ABC\. "
    r"Докажите, что плоскости SBC [иИ] QDA параллельны\. "
    r"Найдите расстояние между плоскостями SBC и QDA, если сторона основания пирамиды SABCD равна (.+?), "
    r"а ее боковое ребро равно (.+?)\."
)


def read(raw):
    if match := re.fullmatch(PRISM_QUESTION, raw):
        a, h = map(positive, match.groups())
        ae = a * sp.sqrt(3)
        diagonal = 2 * root(h**2 + ae**2)
        return model(
            PRISM,
            (("a", a), ("h", h)),
            {"a": a, "h": h, "ae": ae, "al": 2 * ae, "ad": 2 * h, "dl": diagonal},
            (),
            4 * h * ae / diagonal,
        )
    for pattern, apex in (
        (TETRA_QUESTION, ()),
        (TETRA_APEX_S_QUESTION, ("S",)),
        (TETRA_PROJECTED_QUESTION, ("SE",)),
    ):
        match = re.fullmatch(pattern, raw)
        if match is None:
            continue
        a, h, angle = map(positive, match.groups())
        cn, mk = a * sp.sqrt(3) / 2, a * sp.sqrt(3) / 4
        dn = root(h**2 + cn**2)
        dk = root(dn**2 + (a / 4) ** 2)
        dm = root(h**2 + (a / 2) ** 2)
        cosine = sp.simplify((dm**2 + mk**2 - dk**2) / (2 * dm * mk))
        if angle >= 90 or sp.simplify(-cosine - sp.cos(sp.pi * angle / 180)) != 0:
            raise ContentPlanError("the claimed angle disagrees with the given edges")
        area = a**2 * sp.sqrt(3) / 32
        volume = h * area / 3
        area_dmk = dm * mk * root(1 - cosine**2) / 2
        altitude_distance = 3 * volume / area_dmk
        projection = {}
        if apex == ("SE",):
            projection = {"CH": a / 4, "SH": root(h**2 + (a / 4) ** 2)}
            altitude_distance = h * projection["CH"] / projection["SH"]
        return model(
            TETRA,
            (("a", a), ("h", h)),
            {
                "angle": angle,
                "cn": cn,
                "mk": mk,
                "dn": dn,
                "dk": dk,
                "dm": dm,
                "cosine": cosine,
                "area": area,
                "volume": volume,
                "area_dmk": area_dmk,
                **projection,
            },
            apex,
            altitude_distance,
        )
    if match := re.fullmatch(PYRAMID_QUESTION, raw):
        a, e = map(positive, match.groups())
        q = regular("square", {"a": a, "e": e})
        q["rhombus"] = a * q["H"]
        return model(PYRAMID, (("a", a), ("e", e)), q, (), q["rhombus"] / q["l"])
    if match := re.fullmatch(BOX_PLANE_QUESTION, raw):
        a, b, h = map(positive, match.groups())
        bm = b / 2
        am = root(a**2 + bm**2)
        bk = a * bm / am
        b1k = root(h**2 + bk**2)
        return model(
            BOX_PLANE,
            (("a", a), ("b", b), ("h", h)),
            {"h": h, "bm": bm, "am": am, "bk": bk, "b1k": b1k},
            (),
            h * bk / b1k,
        )
    if match := re.fullmatch(TRIANGLE_ALTITUDE_QUESTION, raw):
        e, h = map(positive, match.groups())
        q = regular("triangle", {"e": e, "H": h})
        q["OM"] = q["R"] / 2
        q["ST"] = q["l"] / 2
        q["TK"] = h / 2
        q["AK"] = q["R"] + q["OM"] / 2
        q["AT"] = root(q["AK"] ** 2 + q["TK"] ** 2)
        q["BM"] = root(e**2 - q["l"] ** 2)
        if sp.simplify(q["AT"] ** 2 + q["ST"] ** 2 - e**2) != 0:
            raise ContentPlanError("the given midpoint is not the altitude foot")
        return model(
            TRIANGLE_ALTITUDE, (("e", e), ("h", h)), q, (), q["ST"] * q["BM"] / e
        )
    return None


def _prism(m):
    q = m.q
    first = (
        "<p>Ребро AA₁ перпендикулярно верхнему основанию, поэтому проекция DE на это основание — прямая A₁E. В треугольнике A₁B₁E медиана A₁C₁ равна половине B₁E. Значит, треугольник прямоугольный с прямым углом при A₁. По теореме о трёх перпендикулярах A₁B₁ ⟂ DE.</p>"
        + line(r"A_1E=\sqrt{B_1E^2-A_1B_1^2}=\sqrt{(2AB)^2-AB^2}=" + value(q["ae"]))
    )
    second = (
        "<p>Пусть L — точка пересечения DE с плоскостью ABC. Отрезок A₁E параллелен AL, а A₁ — середина DA. Значит, A₁E — средняя линия треугольника DAL. Прямая AB перпендикулярна AD и AL, поэтому перпендикулярна плоскости DAL. Высота AF из A к DL является общим перпендикуляром к AB и DE.</p>"
        + line(r"AD=2AA_1=" + value(q["ad"]) + r",\qquad AL=2A_1E=" + value(q["al"]))
        + line(r"DL=\sqrt{AD^2+AL^2}=" + value(q["dl"]))
        + "<p>Выразим высоту через площадь прямоугольного треугольника DAL.</p>"
        + line(r"AF=\frac{AD\cdot AL}{DL}=" + value(m.answer))
    )
    return first, second


def _tetra(m):
    q = m.q
    first = (
        "<p>Через M проведём MK ∥ CN до пересечения с BN в K. Отрезок MK — средняя линия треугольника BCN.</p>"
        + line(
            r"CN=\frac{AB\sqrt{3}}{2}="
            + value(q["cn"])
            + r",\qquad MK=\frac{CN}{2}="
            + value(q["mk"])
        )
        + "<p>Прямая CN перпендикулярна AB, а CD перпендикулярна основанию ABC. Поэтому NK перпендикулярна плоскости CDN, в частности DN. Применим теорему Пифагора.</p>"
        + line(
            r"DN=\sqrt{CD^2+CN^2}="
            + value(q["dn"])
            + r",\qquad DK=\sqrt{DN^2+NK^2}="
            + value(q["dk"])
        )
        + line(r"DM=\sqrt{CD^2+CM^2}=" + value(q["dm"]))
        + line(
            r"\cos\angle DMK=\frac{DM^2+MK^2-DK^2}{2DM\cdot MK}=" + value(q["cosine"])
        )
        + line(
            r"\angle DMK="
            + value(180 - q["angle"])
            + r"^\circ,\qquad 180^\circ-\angle DMK="
            + value(q["angle"])
            + r"^\circ"
        )
        + "<p>Острый угол между DM и MK равен углу между DM и CN.</p>"
    )
    second = (
        "<p>Плоскость DMK проходит через DM и параллельна CN. Проекция CN на неё пересекает DM, так как направления прямых различны. Поэтому искомое расстояние равно высоте тетраэдра DCMK из C.</p>"
        "<p>Треугольники CMK и MBK имеют равные основания CM и MB и общую высоту из K. Поэтому площадь CMK составляет половину площади CBK. Далее BK = BN/2 и BN = AB/2, так что площадь CBK составляет четверть площади ABC.</p>"
        + line(r"S_{CMK}=\frac18 S_{ABC}=" + value(q["area"]))
        + line(r"V_{DCMK}=\frac13 CD\cdot S_{CMK}=" + value(q["volume"]))
        + line(r"S_{DMK}=\frac12 DM\cdot MK\sin\angle DMK=" + value(q["area_dmk"]))
        + line(r"d=\frac{3V_{DCMK}}{S_{DMK}}=" + value(m.answer))
    )
    if m.names == ("SE",):
        first = first.translate(str.maketrans("DMNK", "SEDM"))
        second = (
            "<p>Через C проведём прямую, параллельную AB. Пусть H — её пересечение с EM. Тогда CD перпендикулярна CH и SC, а значит, плоскости SCH. Так как EH ∥ CD, точка H — ортогональная проекция E на эту плоскость. Прямая SE проецируется в SH, а CD — в точку C.</p>"
            "<p>Опустим из C перпендикуляр CT на SH. Отрезок CT лежит в плоскости SCH и перпендикулярен CD. Поскольку SE проецируется на SH, CT перпендикулярен направлению SE. Его длина равна искомому расстоянию между проекциями.</p>"
            + line(r"CH=DM=\frac{AB}{4}=" + value(q["CH"]))
            + line(r"SH=\sqrt{SC^2+CH^2}=" + value(q["SH"]))
            + line(r"CT=\frac{SC\cdot CH}{SH}=" + value(m.answer))
        )
        return first, second
    if m.names == ("S",):
        return first.replace("D", "S"), second.replace("D", "S")
    return first, second


def _pyramid(m):
    q = m.q
    first = "<p>Пусть O — центр квадрата ABCD. Отражение относительно основания переводит S в Q, поэтому SO = OQ. Диагонали SQ и BD четырёхугольника SBQD пересекаются под прямым углом и делятся в O пополам. Следовательно, SBQD — ромб и SB ∥ QD. Также BC ∥ DA. Плоскости SBC и QDA содержат соответственно параллельные пары пересекающихся прямых и имеют разные следы на основании, поэтому параллельны.</p>"
    second = (
        "<p>Пусть M и N — середины AD и BC. Диагонали MN и SQ перпендикулярны и делятся пополам, поэтому SMQN — ромб. Проведём высоту NH этого ромба к прямой QM. Так как AD перпендикулярна MN и SQ, она перпендикулярна плоскости ромба и прямой NH. Следовательно, NH перпендикулярна плоскости QDA. Точка N лежит в плоскости SBC.</p>"
        + line(r"QM=SM=\sqrt{SD^2-DM^2}=" + value(q["l"]))
        + line(r"SO=\sqrt{SM^2-OM^2}=" + value(q["H"]))
        + line(r"SQ=2SO,\qquad MN=AB=" + value(q["a"]))
        + line(r"S_{SMQN}=\frac12 SQ\cdot MN=" + value(q["rhombus"]))
        + line(r"NH=\frac{S_{SMQN}}{QM}=" + value(m.answer))
    )
    return first, second


def _box_plane(m):
    q = m.q
    first = "<p>Диагонали AB₁ и A₁B грани ABB₁A₁ пересекаются в общей середине Q. Так как M — середина BC, отрезок MQ — средняя линия треугольника A₁BC. Значит, MQ ∥ A₁C. Плоскость AMB₁ пересекает грань ABB₁A₁ по AB₁, поэтому A₁ лежит вне неё и прямая A₁C параллельна плоскости.</p>"
    second = (
        "<p>Искомое расстояние равно расстоянию от C до плоскости AMB₁. Поскольку M — середина BC и лежит в плоскости, точки B и C равноудалены от неё.</p>"
        "<p>Опустим из B перпендикуляр BK на AM. Прямая AM перпендикулярна BK и вертикальному направлению, поэтому перпендикулярна плоскости BB₁K. В треугольнике BB₁K опустим из B высоту BH на B₁K. Она перпендикулярна AM и B₁K, следовательно, и плоскости AMB₁.</p>"
        + line(
            r"BM=\frac{AD}{2}="
            + value(q["bm"])
            + r",\qquad AM=\sqrt{AB^2+BM^2}="
            + value(q["am"])
        )
        + "<p>Выразим высоту BK через площадь прямоугольного треугольника ABM.</p>"
        + line(r"BK=\frac{AB\cdot BM}{AM}=" + value(q["bk"]))
        + line(r"B_1K=\sqrt{BB_1^2+BK^2}=" + value(q["b1k"]))
        + "<p>Теперь выразим BH через площадь прямоугольного треугольника BB₁K.</p>"
        + line(r"BH=\frac{BB_1\cdot BK}{B_1K}=" + value(m.answer))
    )
    return first, second


def _triangle_altitude(m):
    q = m.q
    first = (
        "<p>Точка O лежит на медиане AM. Плоскость SAM содержит AM и высоту SO, направления которых перпендикулярны BC. Поэтому AT, лежащая в этой плоскости, перпендикулярна BC.</p>"
        "<p>Пусть K — проекция T на AM. Сначала найдём отрезки в диагональном сечении SAM.</p>"
        + line(
            r"AO=\sqrt{SA^2-SO^2}="
            + value(q["R"])
            + r",\qquad OM=\frac12 AO="
            + value(q["OM"])
        )
        + line(
            r"SM=\sqrt{SO^2+OM^2}="
            + value(q["l"])
            + r",\qquad ST=\frac12 SM="
            + value(q["ST"])
        )
        + "<p>Треугольники TKM и SOM подобны, поскольку TK ∥ SO и T — середина SM.</p>"
        + line(
            r"TK=\frac12 SO="
            + value(q["TK"])
            + r",\qquad AK=AO+\frac12 OM="
            + value(q["AK"])
        )
        + line(r"AT=\sqrt{AK^2+TK^2}=" + value(q["AT"]))
        + line(
            r"AT^2+ST^2="
            + value(q["AT"] ** 2)
            + "+"
            + value(q["ST"] ** 2)
            + "="
            + value(q["e"] ** 2)
            + "=SA^2"
        )
        + "<p>По обратной теореме Пифагора AT ⟂ SM. Прямые SM и BC пересекаются и лежат в грани SBC, поэтому AT — высота к этой грани.</p>"
    )
    second = (
        "<p>Опустим из T перпендикуляр TH на SB. Так как TH лежит в грани SBC, он перпендикулярен и AT. Значит, TH — общий перпендикуляр к данным прямым.</p>"
        "<p>Прямоугольные треугольники STH и SBM подобны по общему углу при S.</p>"
        + line(r"BM=\sqrt{SB^2-SM^2}=" + value(q["BM"]))
        + line(r"\frac{TH}{BM}=\frac{ST}{SB}")
        + line(r"TH=\frac{ST\cdot BM}{SB}=" + value(m.answer))
    )
    return first, second


def render(m, pictures):
    from .spatial_distance_proofs import parts

    proof = {
        PRISM: _prism,
        TETRA: _tetra,
        PYRAMID: _pyramid,
        BOX_PLANE: _box_plane,
        TRIANGLE_ALTITUDE: _triangle_altitude,
    }[m.mode]
    return "<center>" + pictures["image_1"] + "</center>" + parts(*proof(m))
