"""Model the angle and volume questions paired with tetrahedron distances."""

import re

import sympy as sp

from ..probability.common import line
from .measurements import positive
from .pyramid_model import root
from .spatial_metric_model import model
from .volume_section_format import value

EDGE_ANGLE = "tetra_edge_angle_distance"
BISECTOR_SECTION = "tetra_bisector_section_distance"
MODES = {EDGE_ANGLE, BISECTOR_SECTION}

EDGE_QUESTION = (
    r"[ВB] правильном тетраэдре ABCD точка K [—–-] середина ребра AB, "
    r"точка E лежит на ребре CD и EC\s*:\s*ED\s*=\s*(.+?)\s*:\s*(.+?)\. "
    r"Найдите угол между прямыми BC и KE\. "
    r"Найдите расстояние между прямыми BC и KE, если ребро тетраэдра равно (.+?)\."
)
BISECTOR_QUESTION = (
    r"[ВB] правильном тетраэдре MNPQ через биссектрисы NA и QB граней MNP и QNP "
    r"проведены параллельные плоскости\. Найдите отношение суммы объемов "
    r"отсекаемых от MNPQ тетраэдров к объему MNPQ\.? "
    r"Найдите расстояние между NA и QB, если ребро тетраэдра равно (.+?)\."
)


def read(raw):
    if match := re.fullmatch(EDGE_QUESTION, raw.replace(r"\colon", ":")):
        left, right, a = map(positive, match.groups())
        f = left / (left + right)
        kc = a * sp.sqrt(3) / 2
        altitude = a * sp.sqrt(6) / 3
        projection = 2 * f * kc / 3
        ee = f * altitude
        el = a * root(sp.Rational(1, 4) + f**2 - f / 2)
        ke = root((kc - projection) ** 2 + ee**2)
        kl = a / 2
        cosine = sp.simplify((ke**2 + kl**2 - el**2) / (2 * ke * kl))
        area_kel = ke * kl * root(1 - cosine**2) / 2
        area_ckl = a**2 * sp.sqrt(3) / 16
        volume = ee * area_ckl / 3
        return model(
            EDGE_ANGLE,
            (("a", a), ("f", f)),
            {
                "a": a,
                "f": f,
                "kl": kl,
                "ce": f * a,
                "el": el,
                "altitude": altitude,
                "ee": ee,
                "ke_foot": kc - projection,
                "ke": ke,
                "cosine": cosine,
                "sine": root(1 - cosine**2),
                "area_kel": area_kel,
                "area_ckl": area_ckl,
                "volume": volume,
                "first_answer": sp.acos(cosine),
            },
            (),
            3 * volume / area_kel,
        )
    if match := re.fullmatch(BISECTOR_QUESTION, raw):
        a = positive(match[1])
        area_qnt = a**2 * sp.sqrt(3) / 12
        h_a = a * sp.sqrt(6) / 6
        volume = area_qnt * h_a / 3
        na, nt, at = a * sp.sqrt(3) / 2, a * sp.sqrt(7) / 3, a * sp.sqrt(13) / 6
        cosine = (na**2 + nt**2 - at**2) / (2 * na * nt)
        sine = root(1 - cosine**2)
        area_nat = na * nt * sine / 2
        return model(
            BISECTOR_SECTION,
            (("a", a),),
            {
                "a": a,
                "area_qnt": area_qnt,
                "h_a": h_a,
                "volume": volume,
                "na": na,
                "nt": nt,
                "at": at,
                "cosine": cosine,
                "sine": sine,
                "area_nat": area_nat,
                "first_answer": sp.Rational(1, 8) + sp.Rational(1, 3),
            },
            (),
            3 * volume / area_nat,
        )
    return None


def _edge_proof(m):
    q = m.q
    first = (
        "<p>Через K проведём прямую, параллельную BC, до пересечения с AC в точке L. Отрезок KL — средняя линия треугольника ABC. Найдём угол EKL из треугольника KEL.</p>"
        + line(
            r"KL=\frac a2="
            + value(q["kl"])
            + r",\qquad CE="
            + value(q["f"])
            + "a="
            + value(q["ce"])
        )
        + "<p>В грани ACD угол ECL равен 60°. Применим теорему косинусов.</p>"
        + line(r"EL^2=CL^2+CE^2-CL\cdot CE,\qquad EL=" + value(q["el"]))
        + "<p>Пусть O — центр основания ABC, а E′ — проекция E на эту грань. Точки C, E′ и O лежат на медиане CK. По подобию прямоугольных треугольников CEE′ и CDO имеем CE′/CO = CE/CD.</p>"
        + line(r"DO=\sqrt{a^2-\frac{a^2}{3}}=" + value(q["altitude"]))
        + line(
            r"EE'=\frac{CE}{CD}\,DO="
            + value(q["ee"])
            + r",\qquad KE'=KC-\frac{CE}{CD}\cdot\frac23 KC="
            + value(q["ke_foot"])
        )
        + line(r"KE=\sqrt{KE'^2+EE'^2}=" + value(q["ke"]))
        + line(
            r"\cos\angle EKL=\frac{KE^2+KL^2-EL^2}{2KE\cdot KL}=" + value(q["cosine"])
        )
        + "<p>Косинус положителен, поэтому угол EKL и есть угол между прямыми BC и KE.</p>"
        + line(r"\angle EKL=" + value(q["first_answer"]))
    )
    second = (
        "<p>Плоскость KEL содержит KE и параллельна BC. Проекция BC на неё пересекает KE, поскольку направления прямых различны. Поэтому искомое расстояние равно высоте тетраэдра CKEL из вершины C. Выразим её через объём.</p>"
        + line(r"S_{CKL}=\frac14 S_{ABC}=" + value(q["area_ckl"]))
        + line(r"V_{CKEL}=\frac13 EE'\cdot S_{CKL}=" + value(q["volume"]))
        + line(r"\sin\angle EKL=\sqrt{1-\cos^2\angle EKL}=" + value(q["sine"]))
        + line(r"S_{KEL}=\frac12 KE\cdot KL\sin\angle EKL=" + value(q["area_kel"]))
        + line(r"d=\frac{3V_{CKEL}}{S_{KEL}}=" + value(m.answer))
    )
    return first, second


def _bisector_proof(m):
    q = m.q
    first = (
        "<p>Точки A и B — середины MP и NP, поскольку биссектрисы равносторонних граней являются медианами. Через B проведём BL ∥ NA до пересечения с PM в L. В треугольнике PNA отрезок BL — средняя линия, поэтому PL = PA/2 = PM/4. Получаем сечение BLQ.</p>"
        "<p>Пусть S — точка пересечения медиан NA и MB. Через S проведём ST ∥ BQ до пересечения с MQ в T. По свойству медиан и подобию MT/MQ = MS/MB = 2/3. Получаем сечение NAT. Каждая плоскость содержит две пересекающиеся прямые, параллельные NA и QB соответственно. Плоскости различны, поскольку B лежит в грани MNP вне NA. Значит, плоскости параллельны.</p>"
        "<p>Отношение объёмов тетраэдров с общим трёхгранным углом равно отношению произведений трёх рёбер, выходящих из его вершины. Это следует из подобия при измерении высоты и из формулы площади треугольника через две стороны и угол между ними.</p>"
        + line(r"\frac{V_{PBQL}}{V_{PMNQ}}=\frac{PL}{PM}\cdot\frac{PB}{PN}=\frac18")
        + line(r"\frac{V_{MANT}}{V_{MNPQ}}=\frac{MA}{MP}\cdot\frac{MT}{MQ}=\frac13")
        + line(
            r"\frac{V_{PBQL}+V_{MANT}}{V_{MNPQ}}=\frac18+\frac13="
            + value(q["first_answer"])
        )
    )
    second = (
        "<p>Проекция QB на плоскость NAT пересекает NA, поскольку направления прямых различны. Поэтому искомое расстояние равно расстоянию между плоскостями. Найдём его как высоту тетраэдра QANT из Q. Обозначим ребро правильного тетраэдра через a.</p>"
        "<p>Треугольники QNT и QNM имеют общую высоту из N к MQ. Высота из A до грани QNM вдвое меньше высоты правильного тетраэдра, поскольку A — середина MP, а M лежит в этой грани.</p>"
        + line(r"S_{QNT}=\frac{QT}{QM} S_{QNM}=\frac13 S_{QNM}=" + value(q["area_qnt"]))
        + line(r"h_A=\frac12\sqrt{a^2-\frac{a^2}{3}}=" + value(q["h_a"]))
        + line(r"V_{QANT}=\frac13 S_{QNT}h_A=" + value(q["volume"]))
        + "<p>Найдём NA как высоту равносторонней грани, а NT и AT — по теореме косинусов в гранях NMQ и PMQ.</p>"
        + line(
            r"NA=\frac{a\sqrt{3}}{2}="
            + value(q["na"])
            + r",\qquad NT=\sqrt{MN^2+MT^2-MN\cdot MT}="
            + value(q["nt"])
        )
        + line(r"AT=\sqrt{MA^2+MT^2-MA\cdot MT}=" + value(q["at"]))
        + line(
            r"\cos\angle ANT=\frac{NA^2+NT^2-AT^2}{2NA\cdot NT}=" + value(q["cosine"])
        )
        + line(
            r"\sin\angle ANT="
            + value(q["sine"])
            + r",\qquad S_{NAT}=\frac12 NA\cdot NT\sin\angle ANT="
            + value(q["area_nat"])
        )
        + line(r"d=\frac{3V_{QANT}}{S_{NAT}}=" + value(m.answer))
    )
    return first, second


def render(m, pictures):
    from .spatial_distance_proofs import parts

    proof = _edge_proof if m.mode == EDGE_ANGLE else _bisector_proof
    slot = "image_1" if m.mode == EDGE_ANGLE else "image_2"
    return "<center>" + pictures[slot] + "</center>" + parts(*proof(m))
