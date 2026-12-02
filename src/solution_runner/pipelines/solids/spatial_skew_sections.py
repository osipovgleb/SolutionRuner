"""Reviewed skew-line distances reduced to an exact plane section."""

import re

import sympy as sp

from ..core.errors import ContentPlanError
from ..probability.common import line
from .measurements import positive
from .pyramid_model import root
from .spatial_metric_model import model
from .volume_section_format import value

HEX_PRISM = "hexagonal_prism_section_skew_distance"
PYRAMID = "rectangular_pyramid_right_diagonal_skew_distance"
MODES = {HEX_PRISM, PYRAMID}

HEX_QUESTION = (
    r"[ВB] правильной шестиугольной призме ABCDEFA_1B_1C_1D_1E_1F_1 все ребра равны (.+?)\. "
    r"Докажите, что точки F и C равноудалены от плоскости BED_1\. "
    r"Найдите расстояние между прямыми ED_1 и FE_1\."
)
PYRAMID_QUESTION = (
    r"Основанием пирамиды SABCD является прямоугольник ABCD со сторонами AB\s*=\s*(.+?) и BC\s*=\s*(.+?)\. "
    r"Боковые ребра пирамиды равны (.+?)\. На ребрах AD и BC отмечены соответственно точки K и N "
    r"так, что AK\s*=\s*CN\s*=\s*(.+?)\. Через точки K и N проведена плоскость α, перпендикулярная ребру SB\. "
    r"Докажите, что плоскость α проходит через точку M [—–-] середину ребра SB\. "
    r"Найдите расстояние между прямыми SD и KM\."
)


def read(raw):
    if match := re.fullmatch(HEX_QUESTION, raw):
        a = positive(match[1])
        bc1 = a * sp.sqrt(2)
        altitude = root(bc1**2 - (a / 2) ** 2)
        area_bce = a**2 * sp.sqrt(3) / 2
        area_bec1 = a * altitude
        return model(
            HEX_PRISM,
            (("a", a),),
            {
                "a": a,
                "bc1": bc1,
                "height": altitude,
                "area_bce": area_bce,
                "area_bec1": area_bec1,
            },
            (),
            a * area_bce / area_bec1,
        )
    if match := re.fullmatch(PYRAMID_QUESTION, raw):
        a, b, e, k = map(positive, match.groups())
        if k >= b or sp.simplify(a**2 - b**2 + 2 * b * k) != 0:
            raise ContentPlanError(
                "the points K and N do not determine the stated perpendicular section"
            )
        diagonal_squared = a**2 + b**2
        if sp.simplify(diagonal_squared - 2 * e**2) != 0:
            raise ContentPlanError("the diagonal section must be right at the apex")
        return model(
            PYRAMID,
            (("a", a), ("b", b), ("e", e), ("k", k)),
            {"diagonal_squared": diagonal_squared, "offset_fraction": k / b},
            (),
            e / 2,
        )
    return None


def _hex_method(m, pictures, parts):
    q = m.q
    first = "<p>В правильном шестиугольнике BE ∥ CD, значит, BE ∥ C₁D₁. Поэтому плоскость BED₁ содержит C₁. Диагонали CF и BE пересекаются в центре O основания, причём O — середина CF. Симметрия относительно O переводит C в F и сохраняет плоскость BED₁, поэтому точки C и F равноудалены от неё.</p>"
    second = (
        "<p>В основании BC и FE равны и сонаправлены, а CC₁ и EE₁ равны и параллельны. Поэтому BC₁ ∥ FE₁. Проекция FE₁ на плоскость BED₁ пересекает ED₁, поскольку направления BC₁ и ED₁ различны. Значит, искомое расстояние равно расстоянию от F до плоскости, а по пункту а) — расстоянию от C до неё.</p>"
        "<p>Пусть d — высота тетраэдра BECC₁ из C к грани BEC₁. Выразим его объём также через основание BCE и высоту CC₁.</p>"
        + line(r"d=CC_1\cdot\frac{S_{BCE}}{S_{BEC_1}}")
        + "<p>Обозначим ребро призмы через a. Высота из C к длинной диагонали BE равна a√3/2.</p>"
        + line(r"S_{BCE}=\frac12\cdot 2a\cdot\frac{a\sqrt{3}}2=" + value(q["area_bce"]))
        + "<p>Сечение BED₁C₁ — равнобедренная трапеция с основаниями 2a и a. Проекция боковой стороны BC₁ на BE равна половине разности оснований.</p>"
        + line(
            r"BC_1=a\sqrt{2},\qquad C_1H=\sqrt{BC_1^2-(a/2)^2}=" + value(q["height"])
        )
        + line(r"S_{BEC_1}=\frac12 BE\cdot C_1H=" + value(q["area_bec1"]))
        + line(r"d=CC_1\cdot\frac{S_{BCE}}{S_{BEC_1}}=" + value(m.answer))
    )
    coordinate_first = (
        "<p>Поместим начало координат в B. Ось x направим вдоль BA, ось y — перпендикулярно BA в сторону C, а ось z — вдоль BB₁.</p>"
        + line(
            r"E(a;a\sqrt{3};0),\quad D_1(0;a\sqrt{3};a),\quad F(3a/2;a\sqrt{3}/2;0),\quad C(-a/2;a\sqrt{3}/2;0)"
        )
        + "<p>Плоскость проходит через начало координат. Подстановка E и D₁ даёт уравнение:</p>"
        + line(r"\sqrt{3}x-y+\sqrt{3}z=0")
        + line(
            r"\rho(F,BED_1)=\rho(C,BED_1)=\frac{a\sqrt{3}}{\sqrt7}=" + value(m.answer)
        )
    )
    coordinate_second = (
        "<p>Координаты C₁ удовлетворяют уравнению плоскости. Векторы BC₁ и FE₁ совпадают, поэтому FE₁ параллельна плоскости. Как и в первом способе, искомое расстояние равно расстоянию от F до неё.</p>"
        + line(r"\rho(F,BED_1)=" + value(m.answer))
    )
    return (
        "<center>"
        + pictures["image_1"]
        + "</center>"
        + parts(first, second)
        + "<p><b>Координатный способ</b></p><center>"
        + pictures["image_2"]
        + "</center>"
        + parts(coordinate_first, coordinate_second)
    )


def _pyramid_method(m, pictures, parts):
    q = m.q
    first = (
        "<p>Пусть O — центр прямоугольника ABCD. Центральная симметрия относительно O переводит A в C, а сторону AD — в CB. Так как AK = CN, точка K переходит в N. Поэтому O лежит на KN и является серединой BD.</p>"
        + line(r"BD^2=AB^2+BC^2=" + value(q["diagonal_squared"]))
        + line(r"BS^2+SD^2=2SB^2=" + value(q["diagonal_squared"]))
        + "<p>По обратной теореме Пифагора SB ⟂ SD. Так как плоскость α перпендикулярна SB, её пересечение с плоскостью BSD — прямая через O, параллельная SD. Средняя линия треугольника BSD через O проходит через середину M стороны SB. Значит, M лежит в α.</p>"
    )
    second = (
        "<p>Прямая OM лежит в α и параллельна SD. Отрезок SM перпендикулярен α, поэтому OM — ортогональная проекция SD на α. Эта проекция пересекает KM в M. Следовательно, SM — общий перпендикуляр к SD и KM.</p>"
        + line(r"SM=\frac{SB}{2}=" + value(m.answer))
    )
    return "<center>" + pictures["image_1"] + "</center>" + parts(first, second)


def render(m, pictures):
    from .spatial_distance_proofs import parts

    proof = _hex_method if m.mode == HEX_PRISM else _pyramid_method
    return proof(m, pictures, parts)
