"""Distance proofs using perpendicular and parallel prism sections."""

import re
import xml.etree.ElementTree as ET

import sympy as sp

from ..core.errors import ContentPlanError
from ..probability.common import line
from ..triangles.general.angle_label_positions import _position
from ..triangles.right.construction_svg import _line, _tag
from .measurements import positive
from .pyramid_model import root
from .spatial_metric_model import model
from .spatial_plane_svg import marker
from .volume_section_format import value

PERPENDICULAR = "right_prism_perpendicular_section_distance"
PARALLEL = "square_prism_parallel_midpoint_sections_distance"
MODES = {PERPENDICULAR, PARALLEL}

PERPENDICULAR_QUESTION = (
    r"[ВB] основании прямой призмы ABCA_1B_1C_1 лежит прямоугольный треугольник ABC с прямым углом C\. "
    r"Точка M [—–-] середина ребра B_1C_1, точка N лежит на ребре AC, причем AN\s*:\s*NC\s*=\s*(.+?)\s*:\s*(.+?)\. "
    r"Катет AC в четыре раза больше бокового ребра AA_1 призмы\. "
    r"Докажите, что прямая MN перпендикулярна прямой CA_1\. "
    r"Найдите расстояние между прямыми MN и CA_1, если AC\s*=\s*(.+?), BC\s*=\s*(.+?)\."
)
PARALLEL_QUESTION = (
    r"[ВB] правильной четырехугольной призме ABCDA_1B_1C_1D_1 с ребрами "
    r"AB\s*=\s*BC\s*=\s*(.+?), AA_1\s*=\s*(.+?)[\.,]? точки M и K [—–-] середины AB и BC соответственно, "
    r"точка N лежит на ребре BB_1, причем BN\s*=\s*(.+?)\. "
    r"Через точку D провели плоскость α параллельно плоскости KMN\. "
    r"Докажите, что плоскость α проходит через точки A_1 и C_1\. "
    r"Найдите расстояние между плоскостями KMN и α\."
)


def read(raw):
    if match := re.fullmatch(PERPENDICULAR_QUESTION, raw.replace(r"\colon", ":")):
        left, right, ac, bc = map(positive, match.groups())
        fraction = right / (left + right)
        if fraction != sp.Rational(1, 16):
            raise ContentPlanError(
                "the perpendicularity requires the stated edge fraction"
            )
        h, cn, cm = ac / 4, ac * fraction, bc / 2
        nc1 = root(h**2 + cn**2)
        mn = root(nc1**2 + cm**2)
        nk = nc1 * fraction / (1 + fraction)
        return model(
            PERPENDICULAR,
            (("a", ac), ("b", bc)),
            {"h": h, "cn": cn, "mc1": cm, "nc1": nc1, "mn": mn, "nk": nk},
            (),
            nk * cm / mn,
        )
    if match := re.fullmatch(PARALLEL_QUESTION, raw):
        a, h, bn = map(positive, match.groups())
        if bn != h / 2:
            raise ContentPlanError("the parallel sections require the midpoint of BB_1")
        bd = a * sp.sqrt(2)
        do1 = root(h**2 + bd**2 / 4)
        bh1 = bd * h / do1
        return model(
            PARALLEL,
            (("a", a), ("h", h)),
            {"h": h, "bd": bd, "d1o1": bd / 2, "do1": do1, "bh1": bh1, "bh": bh1 / 4},
            (),
            3 * bh1 / 4,
        )
    return None


def _perpendicular(m, pictures):
    q = m.q
    first = (
        "<p>В грани AA₁C₁C рассмотрим прямоугольные треугольники CC₁N и A₁AC. По условию CN = AC/16 и CC₁ = AA₁ = AC/4.</p>"
        + line(
            r"\tg\angle CC_1N=\frac{CN}{CC_1}=\frac14=\frac{AA_1}{AC}=\tg\angle A_1CA"
        )
        + "<p>Острые углы равны, а CC₁ ⟂ AC, поэтому C₁N ⟂ CA₁. Прямая MC₁ перпендикулярна A₁C₁ и CC₁, поэтому проекция MN на грань AA₁C₁C — прямая NC₁. По теореме о трёх перпендикулярах MN ⟂ CA₁.</p>"
    )
    second = (
        "<p>Прямая CA₁ перпендикулярна двум пересекающимся прямым NC₁ и MC₁, значит, перпендикулярна плоскости MNC₁. Пусть K — точка её пересечения с NC₁. Опустим из K перпендикуляр KH на MN. Это общий перпендикуляр к данным прямым.</p>"
        "<center>"
        + pictures["image_2"]
        + "</center>"
        + line(
            r"C_1M=\frac{BC}{2}="
            + value(q["mc1"])
            + r",\qquad C_1N=\sqrt{CC_1^2+CN^2}="
            + value(q["nc1"])
        )
        + "<p>Прямоугольные треугольники CNK и A₁C₁K подобны по вертикальным углам при K.</p>"
        + line(
            r"\frac{NK}{KC_1}=\frac{CN}{A_1C_1}=\frac1{16},\qquad NK=\frac{C_1N}{17}="
            + value(q["nk"])
        )
        + "<p>Треугольники KNH и MNC₁ подобны по прямому и общему острому углам.</p>"
        + line(r"MN=\sqrt{C_1M^2+C_1N^2}=" + value(q["mn"]))
        + line(r"KH=NK\cdot\frac{C_1M}{MN}=" + value(m.answer))
    )
    return first, second


def _parallel(m, pictures):
    q = m.q
    first = "<p>Из BN = BB₁/2 следует, что N — середина BB₁. По свойству средней линии NK ∥ CB₁ и NM ∥ AB₁. В параллелограммах C B₁ A₁ D и A B₁ C₁ D получаем CB₁ ∥ DA₁ и AB₁ ∥ DC₁. Поэтому плоскости KMN и DA₁C₁ параллельны. Вторая проходит через D, значит, совпадает с α.</p>"
    second = (
        "<p>Рассмотрим диагональное сечение BB₁D₁D. Диагональ A₁C₁ перпендикулярна B₁D₁ и вертикальным рёбрам, поэтому перпендикулярна плоскости сечения. Значит, обе данные плоскости перпендикулярны сечению.</p>"
        "<p>Пусть L — точка пересечения MK и BD, а O₁ — центр верхнего основания. Следы данных плоскостей в диагональном сечении — параллельные прямые NL и DO₁. Проведём через B общий перпендикуляр, пересекающий их в H и H₁. Искомое расстояние равно HH₁.</p>"
        "<center>"
        + pictures["image_2"]
        + "</center>"
        + line(
            r"BD=" + value(q["bd"]) + r",\qquad D_1O_1=\frac{BD}{2}=" + value(q["d1o1"])
        )
        + line(r"DO_1=\sqrt{DD_1^2+D_1O_1^2}=" + value(q["do1"]))
        + "<p>Из подобия прямоугольных треугольников BDH₁ и DD₁O₁ выражаем BH₁. Так как MK — средняя линия треугольника ABC, она делит отрезок BO пополам, где O — центр нижнего основания. Поэтому BL = BD/4.</p>"
        + line(r"BH_1=\frac{BD\cdot DD_1}{DO_1}=" + value(q["bh1"]))
        + line(r"BH=BH_1\cdot\frac{BL}{BD}=" + value(q["bh"]))
        + line(r"HH_1=BH_1-BH=" + value(m.answer))
    )
    return first, second


def render(m, pictures):
    from .spatial_distance_proofs import parts

    proof = _perpendicular if m.mode == PERPENDICULAR else _parallel
    return "<center>" + pictures["image_1"] + "</center>" + parts(*proof(m, pictures))


def section_svg(m, slot):
    if slot != "image_2":
        raise ContentPlanError(
            "only the perpendicular section has a reviewed generator"
        )
    width, height, nk = (m.q[k] for k in ("nc1", "mc1", "nk"))
    origin = sp.zeros(2, 1)
    points = {
        "C_1": origin,
        "M": sp.Matrix([0, height]),
        "N": sp.Matrix([width, 0]),
        "K": sp.Matrix([width - nk, 0]),
    }
    axis = points["M"] - points["N"]
    points["H"] = (
        points["N"] + (points["K"] - points["N"]).dot(axis) / axis.dot(axis) * axis
    )
    scale = 200 / max(float(width), float(height))

    def project(p):
        return 34 + float(p[0]) * scale, 32 + (float(height) - float(p[1])) * scale

    screen = {name: project(p) for name, p in points.items()}
    root_svg = ET.Element(
        _tag("svg"),
        {
            "viewBox": f"0 0 {float(width) * scale + 75:.6f} {float(height) * scale + 75:.6f}"
        },
    )
    black = {"stroke": "#0D0F0F", "stroke-width": "1", "stroke-linecap": "round"}
    blue = black | {"stroke": "#143B8F"}
    for a, b, style in [
        ("M", "C_1", black),
        ("C_1", "N", black),
        ("M", "N", black),
        ("K", "H", blue),
    ]:
        _line(root_svg, screen[a], screen[b], style, f"edge-{a}-{b}")
    corners = marker(points, project, "H", "K", "M", min(nk, width / 15) / 3)
    _line(root_svg, corners[0], corners[1], black, "right-H-0")
    _line(root_svg, corners[1], corners[2], black, "right-H-1")
    boxes = []
    for name, (dx, dy) in {
        "M": (-10, -19),
        "C_1": (-24, 4),
        "N": (9, 4),
        "K": (-18, 10),
        "H": (7, -14),
    }.items():
        x, y = screen[name]
        w, h = (18 if name == "C_1" else 10), 12
        tx, ty = _position(root_svg, (x, y), w, h, boxes, (x + dx, y + dy))
        label = ET.SubElement(
            root_svg,
            _tag("text"),
            {
                "id": f"vertex-{name}",
                "x": f"{tx:.6f}",
                "y": f"{ty + h:.6f}",
                "font-family": "Times New Roman, serif",
                "font-style": "italic",
                "font-size": "16",
                "fill": "#0D0F0F",
            },
        )
        label.text = "C₁" if name == "C_1" else name
        boxes.append((tx, ty, w, h))
    return ET.tostring(root_svg, encoding="unicode")
