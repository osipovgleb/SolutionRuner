"""Right prism dihedrals and the bisector of an equilateral base."""

import re

import sympy as sp

from ..core.errors import ContentPlanError
from ..probability.common import line
from .measurements import positive
from .pyramid_model import root
from .spatial_metric_model import model
from .volume_section_format import value

HEIGHT_FEET = "prism_height_feet_dihedral_tangent"
ISOSCELES_PRISM = "isosceles_prism_dihedral_skew_distance"
BISECTOR = "equilateral_base_equal_cosine_skew_distance"
MODES = {HEIGHT_FEET, ISOSCELES_PRISM, BISECTOR}

HEIGHT_FEET_QUESTION = (
    r"Основание прямой треугольной призмы ABCA_1B_1C_1 [—–-] треугольник ABC, "
    r"в котором AB\s*=\s*AC\s*=\s*(.+?), а один из углов равен 60°\. "
    r"На ребре AA_1 отмечена точка P так, что AP\s*:\s*PA_1\s*=\s*(.+?)\s*:\s*(.+?)\. "
    r"Расстояние между прямыми AB и B_1C_1 равно (.+?)\. "
    r"Докажите, что основания высот треугольников ABC и PBC, проведенных к стороне BC, совпадают\. "
    r"Найдите тангенс угла между плоскостями ABC и CBP\."
)
ISOSCELES_PRISM_TAIL = (
    r"Докажите, что расстояние между прямыми AB и A_1C_1 равно боковому ребру призмы\. "
    r"Найдите расстояние между прямыми AB и A_1C_1, если {edge}\s*=\s*(.+?)\."
)
ISOSCELES_PRISM_QUESTION = (
    r"[ВB] основании прямой призмы ABCA_1B_1C_1 лежит треугольник ABC со сторонами "
    r"AB\s*=\s*BC,\s*AC\s*=\s*(.+?)\. На ребре BB_1 выбрана точка K так, что "
    r"BK\s*:\s*B_1K\s*=\s*(.+?)\s*:\s*(.+?)\. Угол между плоскостями ABC и AKC равен (.+?)°\. "
)
VERTICAL_REFERENCE_QUESTION = (
    r"[ВB] основании прямой призмы ABCA_1B_1C_1 лежит равнобедренный треугольник ABC,? в котором "
    r"AB\s*=\s*BC и AC\s*=\s*(.+?)\. На ребре BB_1 выбрана точка F так, что "
    r"BF\s*:\s*B_1F\s*=\s*(.+?)\s*:\s*(.+?)\. Угол между плоскостями AA_1C и AFC равен (.+?)°\. "
)
BISECTOR_QUESTIONS = (
    (
        (
            r"Дан правильный треугольник ABC\. Точка D лежит вне плоскости ABC, "
            r"\\cos\s*\\angle\s*(?:BAD|DAB)\s*=\s*\\cos\s*\\angle\s*DAC\s*=\s*(.+?)"
        ),
        ("M", "N"),
    ),
    (
        (
            r"Вне плоскости правильного треугольника ABC расположена точка D, причем "
            r"\\cos\s*\\angle\s*DAC\s*=\s*\\cos\s*\\angle\s*(?:BAD|DAB)\s*=\s*(.+?)"
        ),
        ("N", "M"),
    ),
)
BISECTOR_REQUEST = (
    r"\. Докажите, что прямые AD и BC перпендикулярны\. Найдите расстояние между "
    r"(?:прямыми AD и BC|этими прямыми), если (?:AB|AC|BC)\s*=\s*(.+?)\."
)


def read(raw):
    if match := re.fullmatch(HEIGHT_FEET_QUESTION, raw):
        a, b, c, height = map(positive, match.groups())
        fraction = b / (b + c)
        ap, ah = fraction * height, a * sp.sqrt(3) / 2
        return model(
            HEIGHT_FEET,
            (("a", a), ("f", fraction), ("h", height)),
            {"h": height, "f": fraction, "ap": ap, "ah": ah},
            (),
            ap / ah,
        )
    for opening, point in (
        (ISOSCELES_PRISM_QUESTION, "K"),
        (VERTICAL_REFERENCE_QUESTION, "F"),
    ):
        pattern = opening + ISOSCELES_PRISM_TAIL.replace("{edge}", point + "C")
        if match := re.fullmatch(pattern, raw.replace(r"\colon", ":")):
            base, left, right, angle, kc = map(positive, match.groups())
            if angle >= 90:
                raise ContentPlanError("the prism dihedral angle must be acute")
            fraction = left / (left + right)
            cm = base / 2
            km = root(kc**2 - cm**2)
            elevation = 90 - angle if point == "F" else angle
            kb = km * sp.sin(sp.pi * elevation / 180)
            return model(
                ISOSCELES_PRISM,
                (("base", base), ("f", fraction), ("angle", angle), ("kc", kc)),
                {"f": fraction, "cm": cm, "km": km, "kb": kb, "angle": angle},
                (point,),
                kb / fraction,
            )
    for opening, names in BISECTOR_QUESTIONS:
        if match := re.fullmatch(opening + BISECTOR_REQUEST, raw):
            cosine, side = map(positive, match.groups())
            ak = side * sp.sqrt(3) / 2
            theta_cos = 2 * cosine / sp.sqrt(3)
            theta_sin = root(1 - theta_cos**2)
            return model(
                BISECTOR,
                (("c", cosine), ("a", side)),
                {
                    "c": cosine,
                    "a": side,
                    "ak": ak,
                    "cosine": theta_cos,
                    "sine": theta_sin,
                },
                names,
                ak * theta_sin,
            )
    return None


def _feet(m):
    q = m.q
    first = "<p>В равнобедренном треугольнике ABC один угол равен 60°, поэтому все углы равны 60°. Обозначим основание высоты из P на BC через H. Проекция PH на ABC — отрезок AH. По теореме о трёх перпендикулярах AH ⟂ BC. Значит, H — основание обеих высот.</p>"
    second = (
        "<p>Проекция прямой B₁C₁ на основание — BC, она пересекает AB в B. Поэтому BB₁ является общим перпендикуляром к AB и B₁C₁ и его длина равна данному расстоянию.</p>"
        + line(r"AA_1=BB_1=" + value(q["h"]))
        + line(
            r"AP=\frac{AP}{AA_1}\cdot AA_1="
            + value(q["f"])
            + r"\cdot"
            + value(q["h"])
            + "="
            + value(q["ap"])
        )
        + line(r"AH=\frac{AB\sqrt{3}}{2}=" + value(q["ah"]))
        + "<p>Прямые PH и AH перпендикулярны BC, поэтому PHA — линейный угол двугранного угла. Треугольник PAH прямоугольный при A.</p>"
        + line(r"\tg\angle PHA=\frac{AP}{AH}=" + value(m.answer))
    )
    return first, second


def _isosceles(m):
    q = m.q
    first = "<p>Ребро AA₁ перпендикулярно обоим основаниям. Оно соединяет A на прямой AB и A₁ на прямой A₁C₁, поэтому служит их общим перпендикуляром. Искомое расстояние равно боковому ребру призмы.</p>"
    if m.names == ("F",):
        second = (
            "<p>Пусть M — середина AC, а N — середина A₁C₁. Тогда BM, MN и FM перпендикулярны AC. Для FM это следует из теоремы о трёх перпендикулярах, поскольку её проекция BM перпендикулярна AC. Значит, угол FMN — линейный угол между вертикальной гранью AA₁C и плоскостью AFC.</p>"
            + line(r"CM=\frac{AC}{2}=" + value(q["cm"]))
            + line(r"FM=\sqrt{FC^2-CM^2}=" + value(q["km"]))
            + "<p>Прямые MN и BF параллельны. В прямоугольном треугольнике BMF угол BFM равен FMN.</p>"
            + line(r"BF=FM\cos\angle BFM=" + value(q["kb"]))
            + line(
                r"BB_1=\frac{BF}{BF/BB_1}=\frac{"
                + value(q["kb"])
                + "}{"
                + value(q["f"])
                + "}="
                + value(m.answer)
            )
        )
        return first, second
    second = (
        "<p>Пусть M — основание высоты из B на AC. Это середина AC. Проекция KM на ABC — BM, поэтому по теореме о трёх перпендикулярах KM перпендикулярна AC. Значит, KMB — линейный угол между данными плоскостями.</p>"
        + line(r"CM=\frac{AC}{2}=" + value(q["cm"]))
        + line(r"KM=\sqrt{KC^2-CM^2}=" + value(q["km"]))
        + line(r"KB=KM\sin " + value(q["angle"]) + r"^\circ=" + value(q["kb"]))
        + line(
            r"BB_1=\frac{KB}{KB/BB_1}=\frac{"
            + value(q["kb"])
            + "}{"
            + value(q["f"])
            + "}="
            + value(m.answer)
        )
    )
    return first, second


def _bisector(m):
    q = m.q
    ab, ac = m.names
    first = (
        f"<p>Пусть H — проекция D на основание, а {ab} и {ac} — проекции H на прямые AB и AC соответственно. Они же являются проекциями D на эти прямые по теореме о трёх перпендикулярах.</p>"
        + line(f"A{ab}=AD\\cos\\angle BAD=AD\\cdot " + value(q["c"]) + f"=A{ac}")
        + "<p>Оба косинуса положительны, поэтому проекции лежат на лучах AB и AC. Прямоугольные треугольники с гипотенузой AH равны по гипотенузе и катету. Таким образом, AH — внутренняя биссектриса угла BAC. Она перпендикулярна BC, поэтому по теореме о трёх перпендикулярах AD ⟂ BC.</p>"
    )
    second = (
        "<p>Пусть K — середина BC. Плоскость ADK перпендикулярна BC, поскольку AK ⟂ BC и AD ⟂ BC. Поэтому высота KE треугольника AKD на прямую AD является искомым расстоянием.</p>"
        + line(
            r"\cos\angle HAD=\frac{AH}{AD}=\frac{A"
            + ab
            + r"/AD}{\cos30^\circ}="
            + value(q["cosine"])
        )
        + line(r"\sin\angle HAD=\sqrt{1-\cos^2\angle HAD}=" + value(q["sine"]))
        + line(r"AK=\frac{AB\sqrt{3}}{2}=" + value(q["ak"]))
        + line(r"KE=AK\sin\angle HAD=" + value(m.answer))
    )
    if ab == "M":
        second += (
            "<p><b>Другой способ для пункта б)</b></p>"
            "<p>Положим AD = x. По теореме косинусов DB = DC, поэтому DK — высота треугольника DBC.</p>"
            + line(r"DB^2=x^2+AB^2-2x\cdot AB\cos\angle BAD")
            + line(r"DK^2=DB^2-\frac{AB^2}{4}=x^2+AK^2-2x\cdot AB\cos\angle BAD")
            + "<p>Сравним с формулой для DK² из треугольника ADK.</p>"
            + line(r"DK^2=x^2+AK^2-2x\cdot AK\cos\angle DAK")
            + line(r"\cos\angle DAK=\frac{AB}{AK}\cos\angle BAD=" + value(q["cosine"]))
            + line(r"KE=AK\sqrt{1-\cos^2\angle DAK}=" + value(m.answer))
        )
    return first, second


def render(m, pictures):
    from .spatial_distance_proofs import parts

    proof = {HEIGHT_FEET: _feet, ISOSCELES_PRISM: _isosceles, BISECTOR: _bisector}[
        m.mode
    ]
    return "<center>" + pictures["image_1"] + "</center>" + parts(*proof(m))
