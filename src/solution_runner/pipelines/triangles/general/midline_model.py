"""Read complete direct, inverse and trapezoid questions about one midline."""

import re
from dataclasses import dataclass

import sympy as sp
from bs4 import BeautifulSoup

from ...core.errors import ContentPlanError
from ..right.altitude_input import _text
from ..right.altitude_solver import AltitudeSolveError, _parse_positive_value

RULES = {
    "general-triangle-27592-midline-area": "small",
    "general-triangle-317337-midline-small-area-to-total": "total",
    "general-triangle-319058-midline-trapezoid-area": "trapezoid",
}


@dataclass(frozen=True)
class MidlineArea:
    mode: str
    vertex: str
    given: sp.Expr
    swap_endpoints: bool = False

    @property
    def mapping(self):
        p, q = sorted(set("ABC") - {self.vertex})
        endpoints = "ED" if self.swap_endpoints else "DE"
        return dict(zip("ABCDE", p + q + self.vertex + endpoints))

    def name(self, canonical):
        return "".join(self.mapping[c] for c in canonical)

    @property
    def small(self):
        return self.given if self.mode == "total" else self.given / 4

    @property
    def total(self):
        return self.given * 4 if self.mode == "total" else self.given

    @property
    def answer(self):
        return {
            "small": self.small,
            "total": self.total,
            "trapezoid": self.total - self.small,
        }[self.mode]

    def require_rule(self, rule):
        if RULES.get(rule) != self.mode:
            raise ContentPlanError(
                "the complete midline question differs from its rule"
            )
        return self


def _area(raw):
    value = _parse_positive_value(raw)
    if value.is_Rational is not True:
        raise ContentPlanError("a positive exact rational area is required")
    return value


def _stream(html, source):
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup.find_all("var"):
        name = tag.get_text()
        if len(name) == 4:
            if (
                set(tag.attrs) != {"data-math-identifier"}
                or tag["data-math-identifier"] != name
                or not re.fullmatch(r"[ABCDE]{4}", name)
            ):
                raise ContentPlanError("the trapezoid identifier is ambiguous")
            tag.replace_with(name)
    return _text(str(soup), source, labels="ABCDE")


_TOTAL_FACT = r"Площадь треугольника ABC равна (?P<total>.+?)"
_MIDLINE_FACT = (
    r"DE [—–-] средняя линия(?: треугольника)?"
    r"(?:, параллельная стороне (?P<side>[ABC]{2}))?"
)


def _boundary_order(target, polygon):
    return len(target) == 4 and (target in polygon * 2 or target[::-1] in polygon * 2)


def _direct(given, kind, target):
    match = re.fullmatch(rf"{_TOTAL_FACT}[,.] {_MIDLINE_FACT}\s*\.\s*", given)
    if match is None:
        match = re.fullmatch(
            rf"[ВB] треугольнике ABC (?:отрезок )?{_MIDLINE_FACT}\s*\. {_TOTAL_FACT}\.\s*",
            given,
        )
    if match is None:
        raise ContentPlanError(
            "one total area and one complete midline fact are required"
        )
    side = match["side"]
    swap_endpoints = False
    if kind == "треугольника" and len(target) == 3 and set(target) & set("ABC"):
        vertex = next(v for v in target if v in "ABC")
        if set(target) != {vertex, "D", "E"}:
            raise ContentPlanError("the small triangle must use both midline endpoints")
        mode = "small"
    elif kind == "трапеции" and side:
        base = "".join(sorted(side))
        if len(set(base)) != 2:
            raise ContentPlanError("the midline must be parallel to one triangle side")
        vertex = (set("ABC") - set(base)).pop()
        if not _boundary_order(target, base + "ED"):
            if not _boundary_order(target, base + "DE"):
                raise ContentPlanError("the trapezoid vertices must follow its boundary")
            swap_endpoints = True
        mode = "trapezoid"
    else:
        raise ContentPlanError(
            "one small triangle or midline trapezoid must be requested"
        )
    if side and set(side) != set("ABC") - {vertex}:
        raise ContentPlanError(
            "the reviewed similarity requires the opposite parallel side"
        )
    return MidlineArea(mode, vertex, _area(match["total"]), swap_endpoints)


def read_question(html, source):
    try:
        text = _stream(html, source)
        if text.count("Найдите") != 1:
            raise ContentPlanError("one complete midline area question is required")
        given, request = text.split("Найдите")
        target = re.fullmatch(
            r"\s*площадь (треугольника|трапеции) ([ABCDE]{3,4})\s*\.\s*", request
        )
        if target is None:
            raise ContentPlanError("the complete area request must be reviewed")
        inverse = re.fullmatch(
            r"[ВB] треугольнике ABC (?:отрезок )?DE [—–-] средняя линия\. "
            r"Площадь треугольника ([ABC][DE]{2}) равна (.+?)\.\s*",
            given,
        )
        if inverse:
            if (target[1], target[2]) != ("треугольника", "ABC") or set(
                inverse[1][1:]
            ) != {"D", "E"}:
                raise ContentPlanError(
                    "the inverse midline question requires the whole triangle"
                )
            return MidlineArea("total", inverse[1][0], _area(inverse[2]))
        return _direct(given, target[1], target[2])
    except AltitudeSolveError as exc:
        raise ContentPlanError(str(exc)) from exc
