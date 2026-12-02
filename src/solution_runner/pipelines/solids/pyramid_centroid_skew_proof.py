"""Use the equilateral diagonal section, then project the skew lines."""

from ..probability.common import line
from ..quadrilaterals.parallelogram.rectangle_proofs import value
from .spatial_distance_proofs import parts


def render(m, pictures):
    q = m.q
    square = m.names == ("square",)
    base_line, side, edge, center = (
        ("AC", "BK", "PC", "M") if square else ("AM", "CK", "PM", "N")
    )
    leg, offset, projection = ("BH", "LH", "BL") if square else ("CM", "LM", "CL")
    image = {
        key: "<center>" + picture + "</center>" for key, picture in pictures.items()
    }

    first = (
        (
            "<p>Основание высоты H — центр квадрата, поэтому H — середина AC. Боковые рёбра PA и PC равны.</p>"
            if square
            else "<p>Точка H — середина AM, а PH перпендикулярна основанию. Поэтому P равноудалена от A и M, то есть PA = PM.</p>"
        )
        + line(
            base_line
            + (r"=AB\sqrt{2}" if square else r"=\frac{AB\sqrt{3}}{2}")
            + "="
            + value(q["base_line"])
            + "=PA"
        )
        + "<p>Треугольник P"
        + base_line
        + " равносторонний. Прямая AK лежит в секущей плоскости и перпендикулярна "
        + edge
        + ", поэтому AK — высота и медиана треугольника. Медианы AK и PH пересекаются в точке "
        + center
        + ". Эта точка делит PH в отношении 2 к 1 от вершины P.</p>"
    )
    second = (
        "<p>Спроецируем точку K на плоскость основания и обозначим проекцию через L. Так как K — середина "
        + edge
        + ", точка L — середина "
        + ("CH" if square else "MH")
        + ".</p>"
        + "<p>Прямая PH проецируется в H, а прямая "
        + side
        + " проецируется в "
        + projection
        + ". Расстояние между прямыми равно длине перпендикуляра из H к "
        + projection
        + ".</p>"
        + ("" if square else image["image_2"])
        + line(
            leg
            + "="
            + value(q["leg"])
            + r",\qquad "
            + offset
            + "="
            + value(q["offset"])
        )
        + line(
            projection
            + r"=\sqrt{"
            + leg
            + "^2+"
            + offset
            + "^2}="
            + value(q["projection"])
        )
        + (
            "<p>Площадь треугольника BHL выразим через катеты, а затем через BL и искомую высоту.</p>"
            if square
            else "<p>Треугольники CHL и CML имеют равные основания HL и LM и общую высоту из C. Поэтому удвоенная площадь CHL равна произведению CM и LM. Выразим ту же площадь через CL и искомую высоту.</p>"
        )
        + line(
            r"d=\frac{"
            + leg
            + r"\cdot "
            + offset
            + "}{"
            + projection
            + "}="
            + value(m.answer)
        )
    )
    result = image["image_1"] + parts(first, second)
    if square:
        result += (
            "<p><b>Координатный способ для пункта б</b></p>"
            + image["image_2"]
            + "<p>Поместим начало координат в B и направим оси вдоль BA, BC и перпендикулярно основанию. Пусть a — сторона квадрата. Проекция K на основание — середина CH.</p>"
            + line(r"H(a/2;a/2;0),\qquad L(a/4;3a/4;0)")
            + "<p>Через PH проведём плоскость, параллельную BK. Она вертикальна, а её пересечение с основанием проходит через H параллельно BL. Нормаль к плоскости имеет координаты (−3; 1; 0). Подставим координаты H.</p>"
            + line("-3x+y+a=0")
            + "<p>Искомое расстояние равно расстоянию от B до этой плоскости.</p>"
            + line(r"d=\frac{a}{\sqrt{10}}=" + value(m.answer))
        )
    return result
