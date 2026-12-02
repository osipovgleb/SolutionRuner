"""Reviewed spatial distances for right prisms and regular pyramids."""

import re

import sympy as sp

from ..core.errors import ContentPlanError
from ..probability.common import line
from .measurements import positive
from .pyramid_model import regular
from .spatial_metric_model import model
from .volume_section_format import value

HEX_SPHERE = "hexagonal_prism_sphere_point_line_distance"
TETRA = "regular_tetrahedron_median_plane_point_line_distance"
SQUARE = "square_pyramid_opposite_vertex_point_line_distance"
PRISM = "right_isosceles_prism_perpendicular_midpoint_skew_distance"
BOX_VOLUME = "box_alternating_tetrahedron_point_line_distance"
CUBE_MIDPOINT = "cube_midpoint_triangle_point_line_distance"
CUBE_NORMAL = "cube_midpoint_point_plane_and_line_distance"
MODES = {HEX_SPHERE, TETRA, SQUARE, PRISM, BOX_VOLUME, CUBE_MIDPOINT, CUBE_NORMAL}

HEX_QUESTION = (
    r"[ВB] правильной шестиугольной призме ABCDEFA_1B_1C_1D_1E_1F_1 все ребра равны (.+?)\. "
    r"Докажите, что точки D_1, E и F_1 лежат на сфере с центром в точке B\. "
    r"Найдите расстояние от точки B до прямой F_1E_1\."
)
TETRA_QUESTION = (
    r"[ВB] тетраэдре ABCD, все ребра которого равны (.+?), отметили середину ребра CD [—–-] точку E\. "
    r"Докажите, что плоскость ABE перпендикулярна ребру CD\. Найдите расстояние от точки A до прямой BE\."
)
SQUARE_QUESTION = (
    r"[ВB] правильной четырехугольной пирамиде SABCD,? сторона основания равна (.+?), а боковое ребро равно (.+?)\. "
    r"Докажите, что прямые AS и BD перпендикулярны\. Найдите расстояние от точки C до прямой SA\."
)
PRISM_QUESTION = (
    r"Основанием прямой треугольной призмы ABCA_1B_1C_1 является равнобедренный прямоугольный треугольник ABC, "
    r"AB\s*=\s*BC\s*=\s*(.+?)\. На боковом ребре AA_1, равном (.+?), выбрана точка M такая, что угол BMC_1 [—–-] прямой\. "
    r"Докажите, что тангенс угла между прямыми MC и BC_1 равен (.+?)\. Найдите расстояние между прямыми MC и BC_1\."
)
BOX_VOLUME_QUESTION = (
    r"Длины ребер AB, AA_1 и AD прямоугольного параллелепипеда ABCDA_1B_1C_1D_1 равны соответственно (.+?), (.+?) и (.+?)\. "
    r"Докажите, что объем пирамиды A_1BDC_1 втрое меньше объема параллелепипеда\. Найдите расстояние от вершины A_1 до прямой BD_1\."
)
CUBE_MIDPOINT_QUESTION = (
    r"Дан куб ABCDA_1B_1C_1D_1 с ребром (.+?)\. Точки M и T [—–-] середины ребер AD и A_1B_1 соответственно\. "
    r"Докажите, что A_1C_1\\perp MT\. Найдите расстояние от середины ребра B_1C_1 до прямой MT\."
)
CUBE_NORMAL_QUESTION = (
    r"Дан куб ABCDA_1B_1C_1D_1\. Длина ребра куба равна (.+?)\. Докажите, что расстояние от середины отрезка BC_1 до плоскости AB_1D_1 "
    r"равно расстоянию середины отрезка BC_1 до прямой, проходящей через середину отрезка AD_1 и вершину B_1\. Найдите это расстояние\."
)


def read(raw):
    if match := re.fullmatch(BOX_VOLUME_QUESTION, raw):
        a, h, b = map(positive, match.groups())
        diagonal = sp.sqrt(a**2 + h**2)
        space_diagonal = sp.sqrt(diagonal**2 + b**2)
        return model(
            BOX_VOLUME,
            (("a", a), ("h", h), ("b", b)),
            {
                "a": a,
                "h": h,
                "b": b,
                "face_diagonal": diagonal,
                "space_diagonal": space_diagonal,
            },
            (),
            diagonal * b / space_diagonal,
        )
    if match := re.fullmatch(CUBE_MIDPOINT_QUESTION, raw):
        a = positive(match[1])
        return model(CUBE_MIDPOINT, (("a", a),), {"a": a}, (), a / sp.sqrt(2))
    if match := re.fullmatch(CUBE_NORMAL_QUESTION, raw):
        a = positive(match[1])
        return model(CUBE_NORMAL, (("a", a),), {"a": a}, (), a / sp.sqrt(3))
    if match := re.fullmatch(HEX_QUESTION, raw):
        a = positive(match[1])
        return model(
            HEX_SPHERE,
            (("a", a),),
            {"a": a, "short_diagonal": a * sp.sqrt(3)},
            (),
            2 * a,
        )
    if match := re.fullmatch(TETRA_QUESTION, raw):
        a = positive(match[1])
        return model(
            TETRA,
            (("a", a),),
            {"a": a, "BE": a * sp.sqrt(3) / 2, "EM": a * sp.sqrt(2) / 2},
            (),
            a * sp.sqrt(6) / 3,
        )
    if match := re.fullmatch(SQUARE_QUESTION, raw):
        a, e = map(positive, match.groups())
        q = regular("square", {"a": a, "e": e})
        q["foot_fraction"] = a**2 / e**2
        return model(SQUARE, (("a", a), ("e", e)), q, (), q["D"] * q["H"] / e)
    if match := re.fullmatch(PRISM_QUESTION, raw):
        a, h, requested = map(positive, match.groups())
        if h != 2 * a:
            raise ContentPlanError(
                "the condition does not give a unique right-angle midpoint"
            )
        if requested != sp.sqrt(14):
            raise ContentPlanError("the claimed tangent disagrees with the section")
        mc, bc1, mb2 = a * sp.sqrt(3), a * sp.sqrt(5), a * sp.sqrt(10)
        volume = a**2 * h / 6
        cosine = -sp.sqrt(15) / 15
        sine = sp.sqrt(1 - cosine**2)
        return model(
            PRISM,
            (("a", a), ("h", h)),
            {
                "a": a,
                "h": h,
                "bc1": bc1,
                "mb2": mb2,
                "mc": mc,
                "cosine": cosine,
                "sine": sine,
                "volume": volume,
            },
            (),
            6 * volume / (mc * bc1 * sine),
        )
    return None


def _hex(m):
    q = m.q
    first = (
        "<p>Обозначим ребро призмы через a. Большая диагональ правильного шестиугольника равна 2a, а меньшая — a√3.</p>"
        + line(
            r"BE=2a="
            + value(m.answer)
            + r",\qquad BD=BF=a\sqrt{3}="
            + value(q["short_diagonal"])
        )
        + "<p>Рёбра DD₁ и FF₁ перпендикулярны основанию. Применим теорему Пифагора.</p>"
        + line(r"BD_1^2=BD^2+DD_1^2=4a^2,\qquad BF_1^2=BF^2+FF_1^2=4a^2")
        + "<p>Таким образом, D₁, E и F₁ равноудалены от B и лежат на сфере радиуса 2a.</p>"
    )
    second = (
        "<p>В равнобедренном треугольнике ABF угол BAF равен 120°, поэтому угол ABF равен 30°. Угол ABC равен 120°, и луч BF расположен внутри него. Значит, угол FBC равен 90°.</p>"
        "<p>Рёбра BC и E₁F₁ параллельны. Проекция BF₁ на основание — BF. По теореме о трёх перпендикулярах BF₁ ⟂ E₁F₁. Точка F₁ лежит на E₁F₁, поэтому длина перпендикуляра и есть искомое расстояние.</p>"
        + line(r"BF_1=\sqrt{BF^2+FF_1^2}=2a=" + value(m.answer))
    )
    return first, second


def _tetra(m):
    q = m.q
    first = "<p>Точка E — середина CD. Медианы AE и BE равносторонних треугольников ACD и BCD являются высотами, поэтому обе перпендикулярны CD. Они пересекаются в плоскости ABE, значит, CD перпендикулярно плоскости ABE.</p>"
    second = (
        "<p>Пусть AH — перпендикуляр из A к BE, а M — середина AB. Треугольник AEB равнобедренный, поэтому EM — его высота.</p>"
        + line(r"AE=BE=\frac{AB\sqrt{3}}{2}=" + value(q["BE"]))
        + line(r"EM=\sqrt{BE^2-(AB/2)^2}=" + value(q["EM"]))
        + "<p>Выразим площадь AEB через основания AB и BE.</p>"
        + line(r"AH\cdot BE=EM\cdot AB")
        + line(r"AH=\frac{EM\cdot AB}{BE}=" + value(m.answer))
    )
    return first, second


def _square(m):
    q = m.q
    first = "<p>Пусть M — центр квадратного основания. Проекция AS на основание — AM, лежащая на AC. Диагонали квадрата AC и BD перпендикулярны, поэтому по теореме о трёх перпендикулярах AS ⟂ BD.</p>"
    second = (
        "<p>Опустим из C перпендикуляр CH на прямую SA. Вычислим CH, выразив площадь треугольника ASC через стороны AC и SA.</p>"
        + line(r"AC=AB\sqrt2=" + value(q["D"]))
        + line(r"SM=\sqrt{SA^2-(AC/2)^2}=" + value(q["H"]))
        + line(r"CH\cdot SA=SM\cdot AC")
        + line(r"CH=\frac{SM\cdot AC}{SA}=" + value(m.answer))
    )
    return first, second


def _prism(m):
    q = m.q
    a, h = value(q["a"]), value(q["h"])
    first = (
        "<p>Прямой угол основания лежит при B, поскольку AB = BC. Пусть AM = x. По условию треугольник BMC₁ прямоугольный при M.</p>"
        + line(r"BC_1^2=BC^2+CC_1^2=BM^2+MC_1^2")
        + line(r"BM^2=AB^2+x^2,\qquad MC_1^2=AC^2+(AA_1-x)^2,\qquad AC^2=2AB^2")
        + line(r"x^2-" + h + "x+" + value(q["a"] ** 2) + "=0")
        + line(r"\left(x-" + a + r"\right)^2=0\iff x=" + a)
        + "<p>Достроим равную призму снизу с общим основанием ABC. Тогда CB₂ ∥ BC₁. Найдём угол MCB₂ по теореме косинусов.</p>"
        + line(r"CB_2=BC_1=\sqrt{BC^2+CC_1^2}=" + value(q["bc1"]))
        + line(
            r"MB_2=\sqrt{AB^2+(AA_1+AM)^2}="
            + value(q["mb2"])
            + r",\qquad MC=\sqrt{AC^2+AM^2}="
            + value(q["mc"])
        )
        + line(
            r"\cos\angle MCB_2=\frac{MC^2+CB_2^2-MB_2^2}{2MC\cdot CB_2}="
            + value(q["cosine"])
        )
        + "<p>Угол между прямыми острый. Его косинус равен модулю найденного косинуса, а синус совпадает с синусом угла MCB₂.</p>"
        + line(
            r"\tg\varphi=\frac{\sqrt{1-\cos^2\angle MCB_2}}{|\cos\angle MCB_2|}=\sqrt{14}"
        )
    )
    second = (
        "<p>Вычислим объём тетраэдра MBCC₁ через грань BCC₁. Высота из M равна AB, поскольку плоскость BCC₁ вертикальна и перпендикулярна AB.</p>"
        + line(r"V_{MBCC_1}=\frac16 AB\cdot BC\cdot CC_1=" + value(q["volume"]))
        + "<p>Тот же объём равен одной шестой произведения длин противоположных рёбер MC и BC₁, синуса угла между ними и расстояния d. Это следует из формулы для смешанного произведения.</p>"
        + line(r"\sin\varphi=\sqrt{1-\cos^2\angle MCB_2}=" + value(q["sine"]))
        + line(r"d=\frac{6V_{MBCC_1}}{MC\cdot BC_1\sin\varphi}=" + value(m.answer))
    )
    return first, second


def _box_volume(m):
    q = m.q
    first = (
        "<p>Четыре грани тетраэдра A₁BDC₁ отсекают от параллелепипеда по одной угловой пирамиде "
        "с вершинами A, B₁, C и D₁. У каждой из них три попарно перпендикулярных ребра, "
        "равных AB, AA₁ и AD. Поэтому их объёмы одинаковы и равны одной шестой объёма параллелепипеда.</p>"
        + line(
            r"V_{A_1BDC_1}=\left(1-4\cdot\frac16\right)V_{\text{параллелепипеда}}"
            r"=\frac13V_{\text{параллелепипеда}}"
        )
    )
    second = (
        "<p>Ребро A₁D₁ перпендикулярно плоскости ABB₁A₁, поэтому треугольник A₁BD₁ прямоугольный при A₁. "
        "Обозначим через E основание высоты из A₁ на гипотенузу BD₁.</p>"
        + line(r"A_1B=\sqrt{AB^2+AA_1^2}=" + value(q["face_diagonal"]))
        + line(r"BD_1=\sqrt{A_1B^2+A_1D_1^2}=" + value(q["space_diagonal"]))
        + "<p>Выразим удвоенную площадь треугольника через катеты и через гипотенузу с высотой.</p>"
        + line(r"A_1E=\frac{A_1B\cdot A_1D_1}{BD_1}=" + value(m.answer))
    )
    return first, second


def _cube_midpoint(m):
    a = m.q["a"]
    first = (
        "<p>Пусть U — середина ребра A₁D₁. Это проекция M на верхнюю грань куба. "
        "Отрезок UT — средняя линия треугольника A₁B₁D₁, поэтому UT ∥ B₁D₁. "
        "Диагонали верхней грани перпендикулярны, следовательно, A₁C₁ ⟂ UT. "
        "По теореме о трёх перпендикулярах A₁C₁ ⟂ MT.</p>"
    )
    second = (
        "<p>Пусть P — середина ребра B₁C₁, как на рисунке. "
        "Отрезки UT и TP — средние линии в равных треугольниках верхней грани, а UP параллелен и равен ребру куба.</p>"
        + line(r"UT=TP=\frac{AB}{\sqrt{2}}=" + value(m.answer) + r",\qquad MU=UP=AB")
        + "<p>Применим теорему Пифагора в треугольниках MUT и MUP.</p>"
        + line(
            r"MT^2=MU^2+UT^2="
            + value(3 * a**2 / 2)
            + r",\qquad MP^2=MU^2+UP^2="
            + value(2 * a**2)
        )
        + "<p>Получили, что квадрат MP равен сумме квадратов MT и TP. Значит, треугольник MTP прямоугольный при T. "
        "Искомое расстояние равно длине TP.</p>" + line(r"d=TP=" + value(m.answer))
    )
    return first, second


def _cube_normal(m):
    a = m.q["a"]
    first = (
        "<p>Пусть M и N — середины AD₁ и BC₁ соответственно. Отрезок MN параллелен ребру AB, "
        "поэтому MN ⟂ AD₁. Кроме того, B₁N лежит на диагонали B₁C, перпендикулярной BC₁. "
        "Так как BC₁ ∥ AD₁, получаем B₁N ⟂ AD₁.</p>"
        "<p>Значит, AD₁ перпендикулярен плоскости MB₁N. Опустим из N перпендикуляр NH на MB₁. "
        "Тогда NH перпендикулярен и MB₁, и AD₁. Эти прямые пересекаются и лежат в плоскости AB₁D₁. "
        "Поэтому NH перпендикулярен этой плоскости и задаёт оба искомых расстояния.</p>"
    )
    second = (
        "<p>Треугольник MNB₁ прямоугольный при N, поскольку MN параллелен AB, "
        "перпендикулярному грани BB₁C₁C. Выразим удвоенную площадь через катеты и через гипотенузу с высотой.</p>"
        + line(
            r"MN=AB="
            + value(a)
            + r",\qquad NB_1=\frac{BC_1}{2}="
            + value(a / sp.sqrt(2))
        )
        + line(r"MB_1=\sqrt{MN^2+NB_1^2}=" + value(a * sp.sqrt(6) / 2))
        + line(r"NH=\frac{MN\cdot NB_1}{MB_1}=" + value(m.answer))
    )
    return first, second


def render(m, pictures):
    from .spatial_distance_proofs import parts

    proof = {
        HEX_SPHERE: _hex,
        TETRA: _tetra,
        SQUARE: _square,
        PRISM: _prism,
        BOX_VOLUME: _box_volume,
        CUBE_MIDPOINT: _cube_midpoint,
        CUBE_NORMAL: _cube_normal,
    }[m.mode]
    first, second = proof(m)
    if m.mode in {CUBE_MIDPOINT, CUBE_NORMAL}:
        second = "<center>" + pictures["image_2"] + "</center>" + second
    return "<center>" + pictures["image_1"] + "</center>" + parts(first, second)
