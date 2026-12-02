"""Volume bound and a skew distance to a cylinder's midheight point."""

import re

import sympy as sp

from ..core.errors import ContentPlanError
from ..probability.common import line
from .measurements import positive
from .pyramid_model import root
from .spatial_metric_model import model
from .volume_section_format import value

MODE = "cylinder_midheight_skew_line_distance"
MODES = {MODE}
QUESTION = (
    r"Дан цилиндр с центрами нижнего и верхнего оснований O_1 и O_2 соответственно\. "
    r"Объем цилиндра,? равен (.+?)\. На окружности нижнего основания выбраны точки A и B, "
    r"а на боковой поверхности выбрана,? точка C, равноудаленная от оснований\. "
    r"Докажите, что объем тетраэдра O_1ABC не превосходит (.+?)\. "
    r"Найдите расстояние между прямыми AO_1 и CO_2, если отрезки BO_2 и CO_1 пересекаются, "
    r"\\angle AO_1B\s*=\s*(.+?)° и \\angle O_2CA\s*=\s*90°\."
)


def read(raw):
    match = re.fullmatch(QUESTION, raw)
    if not match:
        return None
    volume_text = re.sub(r"(\d*)\\pi(\\sqrt\{\d+\})", r"\1\2\\pi", match[1])
    cylinder = positive(volume_text, pi=True)
    bound, theta = map(positive, match.groups()[1:])
    if bound < cylinder / (12 * sp.pi):
        raise ContentPlanError("the claimed volume bound is below the maximum")
    if theta >= 180:
        raise ContentPlanError(
            "the given angle must determine distinct radius directions"
        )
    angle = sp.pi * theta / 180
    height_factor = 2 * root(1 - sp.cos(angle))
    r = sp.simplify(sp.real_root(cylinder / (sp.pi * height_factor), 3))
    h = height_factor * r
    ab = r * root(2 - 2 * sp.cos(angle))
    ac = root(ab**2 + h**2 / 4)
    co2 = root(r**2 + h**2 / 4)
    p = (r + ac + co2) / 2
    face = root(p * (p - r) * (p - ac) * (p - co2))
    perpendicular = r * sp.sin(angle)
    base = r * h / 2
    volume = base * perpendicular / 3
    return model(
        MODE,
        (("v", cylinder), ("theta", theta), ("bound", bound)),
        {
            "coefficient": cylinder / sp.pi,
            "max_volume": cylinder / (12 * sp.pi),
            "bound": bound,
            "angle": theta,
            "factor": height_factor,
            "r": r,
            "h": h,
            "ac": ac,
            "co2": co2,
            "perpendicular": perpendicular,
            "base": base,
            "volume": volume,
            "face": face,
        },
        (),
        3 * volume / face,
    )


def render(m, pictures):
    from .spatial_distance_proofs import parts

    q = m.q
    first = (
        "<p>Обозначим радиус цилиндра через R, а высоту через H. Точка C лежит на высоте H/2 над нижним основанием. Основание тетраэдра — треугольник AO₁B.</p>"
        + line(r"R^2H=\frac{V_{\text{цил}}}{\pi}=" + value(q["coefficient"]))
        + line(r"S_{AO_1B}=\frac12 R^2\sin\angle AO_1B\le\frac12 R^2")
        + line(
            r"V_{O_1ABC}=\frac13 S_{AO_1B}\frac H2\le\frac{R^2H}{12}="
            + value(q["max_volume"])
        )
    )
    if q["bound"] != q["max_volume"]:
        first += line(value(q["max_volume"]) + r"\le " + value(q["bound"]))
    second = (
        "<p>Пусть C₀ — проекция C на нижнее основание. Отрезки BO₂ и CO₁ пересекаются выше основания и ниже O₂. Проекция точки пересечения лежит на обоих радиусах O₁B и O₁C₀ и отличается от O₁. Поэтому радиусы совпадают и C находится над B.</p>"
        "<p>Обозначим через A₂ верхний конец образующей через A. Тогда AO₁ ∥ A₂O₂, так что плоскость CA₂O₂ параллельна AO₁. Проекция AO₁ на эту плоскость пересекает CO₂, поскольку направления прямых различны. Искомое расстояние равно высоте тетраэдра O₁CA₂O₂ из O₁.</p>"
        "<p>В треугольнике ACO₂ угол при C прямой. Сравним два выражения для квадрата AO₂.</p>"
        + line(r"AO_2^2=R^2+H^2")
        + line(r"AC^2=AB^2+\frac{H^2}{4},\qquad CO_2^2=R^2+\frac{H^2}{4}")
        + line(r"R^2+H^2=AC^2+CO_2^2=AB^2+R^2+\frac{H^2}{2}")
        + line(r"\frac{H^2}{2}=AB^2=2R^2(1-\cos " + value(q["angle"]) + r"^\circ)")
        + line(
            r"H=2R\sqrt{1-\cos "
            + value(q["angle"])
            + r"^\circ}="
            + value(q["factor"])
            + "R"
        )
        + line(
            value(q["factor"])
            + r"R^3="
            + value(q["coefficient"])
            + r",\qquad R="
            + value(q["r"])
            + r",\quad H="
            + value(q["h"])
        )
        + "<p>Возьмём за основание тетраэдра треугольник O₁O₂A₂. Высота из C к этой плоскости равна расстоянию от B до O₁A, поскольку образующая через C параллельна оси.</p>"
        + line(
            r"h_C=R\sin\angle AO_1B="
            + value(q["perpendicular"])
            + r",\qquad S_{O_1O_2A_2}=\frac{HR}{2}="
            + value(q["base"])
        )
        + line(r"V_{O_1CA_2O_2}=\frac13 S_{O_1O_2A_2}h_C=" + value(q["volume"]))
        + "<p>Точки A и A₂ равноудалены от C, так как C лежит на средней высоте. Найдём площадь грани CA₂O₂ по формуле Герона.</p>"
        + line(
            r"CA_2=CA="
            + value(q["ac"])
            + r",\quad CO_2="
            + value(q["co2"])
            + r",\quad A_2O_2="
            + value(q["r"])
        )
        + line(r"S_{CA_2O_2}=" + value(q["face"]))
        + line(r"d=\frac{3V_{O_1CA_2O_2}}{S_{CA_2O_2}}=" + value(m.answer))
    )
    return "<center>" + pictures["image_1"] + "</center>" + parts(first, second)
