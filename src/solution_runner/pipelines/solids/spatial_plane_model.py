"""Complete projection, section and plane-angle questions in regular solids."""

import re

import sympy as sp

from ..core.errors import ContentPlanError
from .measurements import positive
from .pyramid_model import regular, root
from .spatial_metric_model import hex_points, model

MODES = {
    "square_pyramid_parallel_face_distance",
    "cube_face_centres_distance",
    "cube_parallel_plane_distance",
    "box_perpendicular_line_distance",
    "pyramid_centroid_skew_distance",
    "cube_extended_skew_distance",
    "regular_prism_midpoint_skew_distance",
    "regular_tetrahedron_midpoint_skew_distance",
    "cube_face_diagonals_distance",
    "right_prism_perpendicular_skew_distance",
    "prism_vertical_face_distance",
    "prism_dihedral_face_distance",
    "prism_projection_height",
    "pyramid_skew_height",
    "hex_prism_distance",
    "ratio_plane_distance",
    "ratio_plane_angle",
}
SQUARE_PARALLEL_FACE = (
    r"[ВB] правильной четырехугольной пирамиде SABCD сторона основания AB равна (.+?), "
    r"а боково(?:е|ве) ребро SA (?:=|равно)\s*(.+?)\. "
    r"На ребрах CD и SC отмечены точки N и K соответственно, причем "
    r"DN\s*:\s*NC\s*=\s*SK\s*:\s*KC\s*=\s*(.+?)\s*:\s*(.+?)\. "
    r"Плоскость α содержит прямую KN и параллельна прямой BC\. "
    r"Докажите, что плоскость α делит ребро (AB|SB) в отношении (.+?)\s*:\s*(.+?), "
    r"считая от вершины (A|S)\. Найдите расстояние между прямыми SA и KN\."
)
CUBE_FACE_CENTRES = (
    r"[ВB] кубе ABCDA_1B_1C_1D_1 точка O_1 [—–-] центр квадрата ABCD, "
    r"точка O_2 [—–-] центр квадрата CC_1D_1D\. "
    r"Докажите, что прямые A_1O_1 и B_1O_2 скрещиваются\. "
    r"Найдите расстояние между прямыми A_1O_1 и B_1O_2, если ребро куба равно (.+?)\."
)
CUBE_PARALLEL_PLANES = (
    r"Дан куб ABCDA_1B_1C_1D_1 с ребром (.+?)\. "
    r"Докажите, что плоскости A_1BD и B_1D_1C параллельны\. "
    r"Найдите расстояние между плоскостями A_1BD и B_1D_1C\."
)
BOX_PERPENDICULAR_LINES = (
    r"[ВB] прямоугольном параллелепипеде ABCDA_1B_1C_1D_1\s*AB\s*=\s*(.+?), "
    r"AA_1\s*=\s*(.+?), AD\s*=\s*(.+?)\. "
    r"Докажите, что прямые A_1B и B_1D перпендикулярны\. "
    r"Найдите расстояние между прямыми A_1B и B_1D\."
)
SQUARE_CENTROID_SKEW = (
    r"[ВB] правильной четырехугольной пирамиде PABCD сторона основания ABCD равна (.+?), "
    r"боковое ребро PA [―—–-] (.+?)\. Через вершину A проведена плоскость α, перпендикулярная прямой PC "
    r"и пересекающая ребро PC в точке K\. Докажите, что плоскость α делит высоту PH пирамиды PABCD "
    r"в отношении 2\s*:\s*1, считая от вершины P\. Найдите расстояние между прямыми PH и BK\."
)
TRIANGLE_CENTROID_SKEW = (
    r"Основание пирамиды PABC [―—–-] правильный треугольник ABC, сторона которого равна (.+?), "
    r"боковое ребро PA [―—–-] (.+?)\. Высота пирамиды PH делит высоту AM треугольника ABC пополам\. "
    r"Через вершину A проведена плоскость, перпендикулярная прямой PM и пересекающая прямую PM в точке K\. "
    r"Докажите, что плоскость делит высоту PH пирамиды PABC в отношении 2\s*:\s*1, считая от вершины P\. "
    r"Найдите расстояние между прямыми PH и CK\."
)
CUBE_EXTENDED_SKEW = (
    r"[ВB] кубе ABCDA_1B_1C_1D_1 ребра равны (.+?)\. "
    r"На продолжении отрезка A_1C_1 за точку C_1 отмечена точка M так, что A_1C_1\s*=\s*C_1M, "
    r"а на продолжении отрезка B_1C за точку C отмечена точка N так, что B_1C\s*=\s*CN\. "
    r"Докажите, что MN\s*=\s*MB_1\. Найдите расстояние между прямыми B_1C_1 и MN\."
)
PRISM_MIDPOINT_SKEW = (
    r"[ВB] правильной треугольной призме ABCA_1B_1C_1 все ребра равны (.+?)\. "
    r"Точка M [—–-] середина ребра AA_1\. Докажите, что прямые MB и B_1C перпендикулярны\. "
    r"Найдите расстояние между прямыми MB и B_1C\."
)
TETRAHEDRON_MIDPOINT_SKEW = (
    r"Дан правильный тетраэдр MABC с ребром (.+?)\. Докажите, что CM\\perp AB\. "
    r"Найдите расстояние между прямыми AL и MO, где L [—–-] середина ребра MC, O [—–-] центр грани ABC\."
)
RIGHT_PRISM_PERPENDICULAR = (
    r"Основанием прямой треугольной призмы ABCA_1B_1C_1 является прямоугольный треугольник ABC с прямым углом C\. "
    r"Грань ACC_1A_1 является квадратом\. Докажите, что прямые CA_1 и AB_1 перпендикулярны\. "
    r"Найдите расстояние между прямыми CA_1 и AB_1, если AC\s*=\s*(.+?), BC\s*=\s*(.+?)\."
)
PRISM_PERPENDICULAR_CONVERSE = (
    r"Основанием прямой треугольной призмы ABCA_1B_1C_1 является прямоугольный треугольник ABC с прямым углом C\. "
    r"Прямые CA_1 и AB_1 перпендикулярны\. Докажите, что AA_1\s*=\s*AC\. "
    r"Найдите расстояние между прямыми CA_1 и AB_1, если AC\s*=\s*(.+?) и BC\s*=\s*(.+?)\."
)
CUBE_FACE_DIAGONALS = (
    r"[ВB] кубе ABCDA_1B_1C_1D_1 все ребра равны (.+?)\. "
    r"Докажите, что угол между прямыми AC и BC_1 равен 60°\. "
    r"Найдите расстояние между прямыми AC и BC_1\."
)
PRISM_EDGE_DISTANCES = (
    r"Расстояние между боковыми ребрами AA_1 и BB_1 (?P<header>прямой треугольной призмы ABCA_1B_1C_1 )?"
    r"равно (?P<ab>.+?), а расстояние между боковыми ребрами AA_1 и CC_1 равно (?P<ac>.+?)\. "
)
PRISM_FACE_REQUEST = r"Найдите расстояние от прямой AA_1 до плоскости BC_1C\."
PRISM_DIHEDRAL_LENGTH = (
    PRISM_EDGE_DISTANCES
    + r"Двугранный угол призмы при ребре AA_1 равен 60°\. Докажите, что расстояние между боковыми ребрами BB_1 и CC_1 равно (?P<bc>.+?)\. "
    + PRISM_FACE_REQUEST
)
PRISM_DIHEDRAL_ANGLE = (
    r"Дана прямая треугольная призма ABCA_1B_1C_1, двугранный угол призмы при ребре AA_1 равен 60°\. "
    r"Докажите, что угол BA_1C_1 больше угла BAC\. "
    + PRISM_EDGE_DISTANCES
    + PRISM_FACE_REQUEST
)
VERTICAL_FACE = (
    r"[ВB] правильной треугольной призме ABCA_1B_1C_1(?: все ребра равны|, все ребра которой равны) (.+?)\. "
    r"Докажите, что расстояние между прямыми AA_1 и BC_1 равно расстоянию между прямой AA_1 и плоскостью BCC_1\. "
    r"Найдите это расстояние\."
)
PROJECTION = (
    r"[ВB] основании прямой призмы ABCA_1B_1C_1 лежит прямоугольный треугольник ABC, у которого угол C равен 90°, угол A равен (.+?)°, AC\s*=\s*(.+?)\. "
    r"Диагональ боковой грани B_1C составляет угол (.+?)° с плоскостью AA_1B_1\. (?:Отрезок )?CE [—–−-] высота треугольника ABC\. "
    r"Докажите, что угол B_1EC (?:[—–-] )?прямой\. Найдите высоту призмы\."
)
RENAMED = (
    r"Основанием прямой призмы MNKM_1N_1K_1 является прямоугольный треугольник MNK, у которого угол N равен 90°, угол M равен (.+?)°, NK\s*=\s*(.+?)\. "
    r"Диагональ боковой грани M_1N составля(?:ет|ют) угол (.+?)° с плоскостью MM_1K_1\. NE [—–−-] высота треугольника NKM\. "
    r"Докажите, что \\angle NM_1E\s*=\s*(.+?)°\.? Найдите высоту призмы\."
)
TANGENT = (
    r"Дана правильная четырехугольная пирамида MABCD, ребра основания которой равны (.+?)\. "
    r"Тангенс угла между прямыми DM и AL равен (.+?), L [—–-] середина ребра MB\. "
    r"Докажите, что плоскости ACL и MDB перпендикулярны\. Найдите высоту данной пирамиды\."
)
HEX_HEADER = r"[ВB] правильной шестиугольной призме ABCDEFA_1B_1C_1D_1E_1F_1"
HEX_GIVEN = (
    (r" стороны основания равны (.+?), а боковые ребра равны (.+?)\.", False),
    (r", все ребра которой равны (.+?)\.", True),
)
HEX_REQUEST = (
    r" Докажите, что плоскости ([A-F][A-F]_1[A-F]_1) и ([A-F][A-F][A-F]_1) перпендикулярны\. "
    r"Найдите расстояние от точки ([A-F]) до прямой ([A-F])_1([A-F])_1\."
)
RATIO_HEADER = (
    r"[ВB] правильной треугольной пирамиде SABC сторона основания AB\s*(?:равна|=)\s*(.+?), а боковое ребро SA\s*(?:равно|=)\s*(.+?)\. "
    r"На ребрах AB и SC отмечены точки K и M соответственно, причем AK\s*:\s*KB\s*=\s*SM\s*:\s*MC\s*=\s*(.+?)\s*:\s*(.+?)\. "
)
RATIO_DISTANCE = (
    r"Плоскость α содержит прямую KM и параллельна (?:прямой )?SA\. "
    r"Докажите, что плоскость α делит ребро (SB|AC) в отношении (.+?)\s*:\s*(.+?), считая от вершины (S|A)\. "
    r"Найдите расстояние между прямыми SA и KM\."
)
RATIO_ANGLE = (
    r"Плоскость α содержит прямую KM и параллельна прямой BC\. Докажите, что плоскость α параллельна прямой SA\. "
    r"Найдите угол между плоскостями α и SBC\."
)


def _square_parallel_face(groups):
    side, edge, left, right, cut_edge, observed_left, observed_right, origin = groups
    a, e, numerator, denominator = map(positive, (side, edge, left, right))
    ratio = numerator / denominator
    if (cut_edge, origin) not in {("AB", "A"), ("SB", "S")} or ratio != positive(
        observed_left
    ) / positive(observed_right):
        raise ContentPlanError("the claimed division ratio disagrees with the section")
    q = regular("square", {"a": a, "e": e})
    q["fraction"] = numerator / (numerator + denominator)
    q["PT"] = a**2 / (2 * q["l"])
    q["HT"] = a * q["H"] / q["l"]
    return model(
        "square_pyramid_parallel_face_distance",
        (("a", a), ("e", e), ("ratio", ratio)),
        q,
        (cut_edge,),
        q["fraction"] * q["HT"],
    )


def _cube_face_centres(groups):
    a = positive(groups[0])
    return model(
        "cube_face_centres_distance", (("a", a),), {"a": a}, (), a / sp.sqrt(3)
    )


def _cube_parallel_planes(groups):
    a = positive(groups[0])
    return model(
        "cube_parallel_plane_distance", (("a", a),), {"a": a}, (), a / sp.sqrt(3)
    )


def _box_perpendicular_lines(groups):
    a, height, b = map(positive, groups)
    if a != height:
        raise ContentPlanError("the claimed perpendicularity requires a square face")
    diagonal = root(2 * a**2 + b**2)
    return model(
        "box_perpendicular_line_distance",
        (("a", a), ("b", b)),
        {"a": a, "b": b, "diagonal": diagonal},
        (),
        a * b / (sp.sqrt(2) * diagonal),
    )


def _pyramid_centroid_skew(groups, body):
    a, edge = map(positive, groups)
    if body == "square":
        base_line = a * sp.sqrt(2)
        leg = base_line / 2
        offset = base_line / 4
    else:
        base_line = a * sp.sqrt(3) / 2
        leg = a / 2
        offset = base_line / 4
    if edge != base_line:
        raise ContentPlanError(
            "the claimed division ratio requires an equilateral section"
        )
    projection = root(leg**2 + offset**2)
    return model(
        "pyramid_centroid_skew_distance",
        (("a", a), ("edge", edge)),
        {
            "a": a,
            "base_line": base_line,
            "leg": leg,
            "offset": offset,
            "projection": projection,
        },
        (body,),
        leg * offset / projection,
    )


def _cube_extended_skew(groups):
    a = positive(groups[0])
    return model(
        "cube_extended_skew_distance",
        (("a", a),),
        {"a": a, "length": a * sp.sqrt(5)},
        (),
        2 * a / sp.sqrt(5),
    )


def _prism_midpoint_skew(groups):
    a = positive(groups[0])
    face_diagonal = a * sp.sqrt(2)
    height = a * sp.sqrt(3) / 2
    hb = a / 2
    hk = hb / sp.sqrt(5)
    b1h = a * sp.sqrt(5) / 2
    return model(
        "regular_prism_midpoint_skew_distance",
        (("a", a),),
        {
            "a": a,
            "CH": height,
            "B1H": b1h,
            "HK": hk,
            "B1K": b1h - hk,
            "B1C": face_diagonal,
        },
        (),
        (b1h - hk) * height / face_diagonal,
    )


def _tetrahedron_midpoint_skew(groups):
    a = positive(groups[0])
    op = a / (2 * sp.sqrt(3))
    an = a / 2
    pn = 2 * op
    ap = root(an**2 + pn**2)
    return model(
        "regular_tetrahedron_midpoint_skew_distance",
        (("a", a),),
        {"a": a, "OP": op, "AN": an, "PN": pn, "AP": ap},
        (),
        op * an / ap,
    )


def _perpendicular_prism(groups, names=()):
    a, b = map(positive, groups)
    diagonal = root(2 * a**2 + b**2)
    return model(
        "right_prism_perpendicular_skew_distance",
        (("a", a), ("b", b)),
        {"a": a, "b": b, "AB1": diagonal},
        names,
        a * b / (sp.sqrt(2) * diagonal),
    )


def _cube_face_diagonals(groups):
    a = positive(groups[0])
    return model(
        "cube_face_diagonals_distance", (("a", a),), {"a": a}, (), a / sp.sqrt(3)
    )


def _dihedral_face(match, variant):
    ab, ac = (positive(match[key]) for key in ("ab", "ac"))
    bc = root(ab**2 + ac**2 - ab * ac)
    if variant == "length" and (not match["header"] or positive(match["bc"]) != bc):
        raise ContentPlanError(
            "the claimed third edge distance differs from the cosine law"
        )
    foot = sp.simplify((bc**2 + ab**2 - ac**2) / (2 * bc**2))
    if not 0 < foot < 1:
        raise ContentPlanError(
            "the perpendicular foot must lie on the pictured base edge"
        )
    double_area = ab * ac * sp.sqrt(3) / 2
    return model(
        "prism_dihedral_face_distance",
        (("AB", ab), ("AC", ac)),
        {"AB": ab, "AC": ac, "BC": bc, "double_area": double_area},
        (variant,),
        double_area / bc,
    )


def _vertical_face(groups):
    a = positive(groups[0])
    return model(
        "prism_vertical_face_distance", (("a", a),), {"a": a}, (), a * sp.sqrt(3) / 2
    )


def _projection(groups, renamed):
    angle, c, beta = (positive(v) for v in groups[:3])
    alpha = 90 - angle if renamed else angle
    if not (0 < alpha < 90 and 0 < beta < 90 - alpha):
        raise ContentPlanError("the prism angles must determine a positive height")
    if renamed and positive(groups[3]) != beta:
        raise ContentPlanError(
            "the claimed projection angle differs from the given line-plane angle"
        )
    sine = sp.sin(sp.pi * alpha / 180)
    cosine = sp.cos(sp.pi * alpha / 180)
    sb = sp.sin(sp.pi * beta / 180)
    cb = sp.cos(sp.pi * beta / 180)
    b = sp.simplify(c * sine / cosine)
    ce = sp.simplify(c * sine)
    be = sp.simplify(b * sine)
    height = root(ce * ce / (sb * sb) - b * b)
    q = {
        "c": c,
        "a_angle": alpha,
        "given_angle": angle,
        "beta": beta,
        "BC": b,
        "CE": ce,
        "BE": be,
        "H": height,
        "sin": sine,
        "cos": cosine,
        "sin_beta": sb,
        "cos_beta": cb,
        "diagonal": sp.simplify(ce / sb),
    }
    names = ("K", "M", "N", "angle") if renamed else ("A", "B", "C", "right")
    return model(
        "prism_projection_height",
        (("c", c), ("angle", angle), ("beta", beta)),
        q,
        names,
        height,
    )


def _tangent(groups):
    a, t = map(positive, groups)
    if not t < 2:
        raise ContentPlanError(
            "the tangent must determine a nondegenerate square pyramid"
        )
    q = regular("square", {"a": a, "e": sp.sqrt(2) * a / t})
    q.update(tangent=t, OL=q["R"] / t)
    return model("pyramid_skew_height", (("a", a), ("tangent", t)), q, (), q["H"])


def _vertices(name):
    parts = re.findall(r"[A-F](?:_1)?", name)
    if "".join(parts) != name or len(set(parts)) != len(parts):
        raise ContentPlanError("distinct canonical plane vertices are required")
    return parts


def _hex(groups, all_edges):
    a = positive(groups[0])
    h = a if all_edges else positive(groups[1])
    p1, p2, y, z, w = groups[1 if all_edges else 2 :]
    cycle = "ABCDEF"
    expected = (cycle[(cycle.index(y) + 1) % 6], cycle[(cycle.index(y) + 2) % 6])
    if {z, w} != set(expected) or set(_vertices(p1)) != {y, z + "_1", w + "_1"}:
        raise ContentPlanError(
            "the requested hexagonal prism section has another trapezoid"
        )
    if _vertices(p2)[2] != _vertices(p2)[1] + "_1":
        raise ContentPlanError(
            "the comparison plane must contain its stated vertical edge"
        )
    points = hex_points(a, sp.Integer(0))
    points.pop("S")
    points.update({n + "_1": v + sp.Matrix([0, 0, h]) for n, v in list(points.items())})

    def normal(name):
        p, q, r = (points[n] for n in _vertices(name))
        return (q - p).cross(r - p)

    if sp.simplify(normal(p1).dot(normal(p2))) != 0:
        raise ContentPlanError("the named prism planes are not perpendicular")
    q = {"a": a, "H": h, "leg": root(a * a + h * h), "offset": a / 2}
    return model(
        "hex_prism_distance",
        (("a", a), ("H", h)),
        q,
        (y, *expected, p2),
        root(h * h + 3 * a * a / 4),
    )


def parallel_cut_geometry(a, e, fraction):
    dims = regular("triangle", {"a": a, "e": e})
    dims.update(fraction=fraction, AH=sp.sqrt(3) * a / 2)
    dims["AR"] = sp.simplify(fraction * dims["AH"])
    dims["distance"] = sp.simplify(dims["AR"] * dims["H"] / e)
    dims["foot"] = sp.simplify(a * a / (2 * e * e))
    dims["small_foot"] = sp.simplify(fraction * dims["foot"])
    return dims


def _ratio(groups, angle):
    a, e, p, q = (positive(v) for v in groups[:4])
    fraction = sp.simplify(p / (p + q))
    dims = parallel_cut_geometry(a, e, fraction)
    dims.update(p=p, q=q)
    if angle:
        cosine = sp.simplify(abs((e * e - a * a / 2) / (e * dims["l"])))
        dims["cosine"] = cosine
        return model(
            "ratio_plane_angle",
            (("a", a), ("e", e), ("p", p), ("q", q)),
            dims,
            (),
            sp.acos(cosine),
        )
    edge, r, s, vertex = groups[4:]
    if (edge, vertex) not in {("SB", "S"), ("AC", "A")} or sp.simplify(
        positive(r) / positive(s) - p / q
    ) != 0:
        raise ContentPlanError("the stated section ratio or reference vertex is false")
    return model(
        "ratio_plane_distance",
        (("a", a), ("e", e), ("p", p), ("q", q)),
        dims,
        (edge, vertex),
        dims["distance"],
    )


def read(raw):
    if match := re.fullmatch(SQUARE_PARALLEL_FACE, raw.replace(r"\colon", ":")):
        return _square_parallel_face(match.groups())
    for pattern, variant in (
        (PRISM_DIHEDRAL_LENGTH, "length"),
        (PRISM_DIHEDRAL_ANGLE, "angle"),
    ):
        if match := re.fullmatch(pattern, raw):
            return _dihedral_face(match, variant)
    for pattern, solve in (
        (CUBE_FACE_CENTRES, _cube_face_centres),
        (CUBE_PARALLEL_PLANES, _cube_parallel_planes),
        (BOX_PERPENDICULAR_LINES, _box_perpendicular_lines),
        (SQUARE_CENTROID_SKEW, lambda g: _pyramid_centroid_skew(g, "square")),
        (TRIANGLE_CENTROID_SKEW, lambda g: _pyramid_centroid_skew(g, "triangle")),
        (CUBE_EXTENDED_SKEW, _cube_extended_skew),
        (PRISM_MIDPOINT_SKEW, _prism_midpoint_skew),
        (TETRAHEDRON_MIDPOINT_SKEW, _tetrahedron_midpoint_skew),
        (
            PRISM_PERPENDICULAR_CONVERSE,
            lambda g: _perpendicular_prism(g, ("converse",)),
        ),
        (RIGHT_PRISM_PERPENDICULAR, _perpendicular_prism),
        (CUBE_FACE_DIAGONALS, _cube_face_diagonals),
        (VERTICAL_FACE, _vertical_face),
        (PROJECTION, lambda g: _projection(g, False)),
        (RENAMED, lambda g: _projection(g, True)),
        (TANGENT, _tangent),
    ):
        match = re.fullmatch(pattern, raw)
        if match:
            return solve(match.groups())
    for given, all_edges in HEX_GIVEN:
        match = re.fullmatch(HEX_HEADER + given + HEX_REQUEST, raw)
        if match:
            return _hex(match.groups(), all_edges)
    canonical = raw.replace(r"\colon", ":").replace(r"\alpha", "α")
    renamed = "На ребрах AB и SC отмечены точки L и N " in canonical
    if renamed:
        canonical = canonical.translate(str.maketrans({"L": "K", "N": "M"})).replace(
            "соответственно так, что", "соответственно, причем"
        )
    for suffix, angle in ((RATIO_DISTANCE, False), (RATIO_ANGLE, True)):
        match = re.fullmatch(RATIO_HEADER + suffix, canonical)
        if match:
            result = _ratio(match.groups(), angle)
            if renamed:
                from dataclasses import replace

                if not angle:
                    raise ContentPlanError(
                        "the renamed distance construction needs review"
                    )
                return replace(result, names=("L", "N"))
            return result
    return None
