"""Read both complete exam subparts without changing their mathematical markup."""

import re

from bs4 import BeautifulSoup, NavigableString

from ..word_problems.common import UnsupportedCondition, section
from .exam_input_layout import subparts
from .power_arithmetic import ScalarParser

FIRST = r"(?:Реш(?:ите|ить) уравнение:? ФОРМУЛА[.;]?|Дано уравнение ФОРМУЛА[.;]? Решите (?:данное )?уравнение[.;]?)"
SECOND = r"(?:Укажите корни этого уравнения на интервале|Укажите корни данного уравнения, принадлежащие промежутку|Найдите все его корни этого уравнения, принадлежащие отрезку|Найдите все его корни, принадлежащие отрезку|Найдите его корни на промежутке|Укажите корни, принадлежащие отрезку|Укажите корни уравнения, принадлежащие (?:отрезку|промежутку)|Укажите корни этого уравнения, принадлежащее отрезку|Найдите(?: все)? корни уравнения, принадлежащие (?:отрезку|интервалу|промежутку)|Укажите все корни этого уравнения, принадлежащие (?:промежутку|отрезку)|Найдите решения уравнения(?:, принадлежащие отрезку| из отрезка)|Найдите его корни, принадлежащие отрезку|Найдите(?: все)? корни (?:этого|данного) уравнения, принадлежащие (?:промежутку|отрезку|интервалу)|Найдите корни этого уравнения, принадлежащие промежутку|Укажите корни этого уравнения, принадлежащие (?:отрезку|промежутку|интервалу)|Укажите корни этого уравнения, принадлежащего отрезку|Определите, какие из его корней принадлежат отрезку) ИНТЕРВАЛ\.?"


def read_parts(context):
    content = context.get("normalized_content") or {}
    parts = tuple(section(content, key) for key in ("condition", "answer", "solution"))
    if (
        parts[0] is None
        or content.get("assets")
        or any(s.get("asset_keys") for s in parts if s)
    ):
        raise UnsupportedCondition("canonical exam text without assets is required")
    soup = BeautifulSoup(parts[0]["html"], "html.parser")
    ordered, rows = subparts(soup)
    for sub in rows[1].find_all("sub"):
        before, after = sub.previous_sibling, sub.next_sibling
        if (
            sub.attrs
            or sub.find(True)
            or not re.fullmatch(r"[2-9]\d{0,2}", sub.get_text())
            or not isinstance(before, NavigableString)
            or not str(before).endswith("log")
            or not isinstance(after, NavigableString)
            or not re.match(r"\d", str(after))
        ):
            raise UnsupportedCondition(
                "only explicit numeric logarithm subscripts are supported"
            )
        before.replace_with(str(before)[:-3] + r"\log_")
        sub.replace_with("{" + sub.get_text() + "}")
    for node in soup.find_all(True):
        if node not in [ordered, *rows] and (
            node.name not in {"span", "nobr"}
            or (node.name == "nobr" and node.attrs)
            or (
                node.name == "span"
                and (
                    set(node.attrs) != {"data-inline-latex"}
                    or node.get_text(strip=True)
                )
            )
        ):
            raise UnsupportedCondition("unknown exam condition markup")
    if any(str(x).strip() and x is not ordered for x in soup.contents):
        raise UnsupportedCondition(
            "instructions outside the exam list are not discarded"
        )
    formulas = rows[0].select("span[data-inline-latex]")
    if len(formulas) != 1:
        raise UnsupportedCondition("the first part must contain one equation")
    equation = formulas[0]["data-inline-latex"]
    formulas[0].replace_with("ФОРМУЛА")
    interval_spans = rows[1].select("span[data-inline-latex]")
    for s in interval_spans:
        s.replace_with(s["data-inline-latex"])
    first = " ".join(
        rows[0].get_text(" ", strip=True).replace("\xad", "").replace("ё", "е").split()
    )
    first = re.sub(r"\s+([.,:;])", r"\1", first)
    second = " ".join(
        rows[1]
        .get_text(" ", strip=True)
        .replace("\xad", "")
        .replace("ё", "е")
        .replace("−", "-")
        .split()
    )
    second = re.sub(r"\s+([.,:;])", r"\1", second)
    if second.startswith("найдите "):
        second = "Н" + second[1:]
    if not re.fullmatch(FIRST, first):
        raise UnsupportedCondition("the entire equation instruction must match")
    return parts, equation, second


def read(context):
    parts, equation, second = read_parts(context)
    interval, bounds = read_interval(second)
    return parts, equation, interval, bounds


def read_interval(second):
    import sympy as sp

    for old, new in (
        (r"\left[", "["),
        (r"\right]", "]"),
        (r"\left(", "("),
        (r"\right)", ")"),
        (r"\,", ""),
    ):
        second = second.replace(old, new)
    match = re.fullmatch(r"(.+?)\s+([\[(].+[\])])\s*\.?", second)
    if not match or not re.fullmatch(SECOND, match[1] + " ИНТЕРВАЛ"):
        raise UnsupportedCondition(
            "the entire interval-selection instruction must match"
        )
    interval = match[2]
    lower, upper = (endpoint(v) for v in endpoint_texts(interval))
    from .exam_scalar import compare

    if lower.has(sp.atan) or upper.has(sp.atan):
        from .exam_trigonometric_inverse import compare_q

        ordering = compare_q(lower / sp.pi, upper / sp.pi)
    else:
        ordering = compare(lower, upper)
    if ordering > 0 or (ordering == 0 and (interval[0] != "[" or interval[-1] != "]")):
        raise UnsupportedCondition("a nonempty ordered interval is required")
    return interval, (lower, upper, interval[0] == "[", interval[-1] == "]")


def endpoint_texts(interval):
    inner = interval[1:-1]
    # Semicolons leave unbraced decimal commas inside their scalar endpoints.
    depth = 0
    separators = []
    for i, ch in enumerate(inner):
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
        elif ch in ";," and depth == 0:
            separators.append(i)
    semicolons = [i for i in separators if inner[i] == ";"]
    separators = semicolons or separators
    if len(separators) != 1:
        raise UnsupportedCondition("the interval must have two unambiguous endpoints")
    i = separators[0]
    return inner[:i], inner[i + 1 :]


def endpoint(text):
    import sympy as sp

    from .exam_inverse_bounds import endpoint as inverse_endpoint
    from .power_arithmetic import balanced, clean

    text = text.replace("π", r"\pi")
    if text.strip() in ("e", "+e", "-e"):
        return -sp.E if text.strip() == "-e" else sp.E
    inverse = inverse_endpoint(text)
    if inverse is not None:
        return inverse
    if text.strip().startswith(r"\sqrt{") and r"\log_" in text:
        normalized = clean(re.sub(r"\\log_([2-9])(?=\s)", r"\\log_{\1}", text))
        inner, end = balanced(normalized, 5)
        if end != len(normalized):
            raise UnsupportedCondition(
                "a nested logarithm endpoint must be one complete square root"
            )
        value = endpoint(inner)
        from .exam_scalar import compare

        if compare(value, sp.Integer(0)) < 0:
            raise UnsupportedCondition(
                "a square root endpoint needs a nonnegative argument"
            )
        return sp.Pow(value, sp.Rational(1, 2), evaluate=False)
    if r"\pi" not in text:
        from .logarithm_arithmetic import actual
        from .logarithm_parser import LogarithmParser

        return actual(LogarithmParser(text).parse().value)
    if "p" in text.replace(r"\pi", ""):
        raise UnsupportedCondition(
            "an interval endpoint cannot contain an undeclared variable"
        )
    return (
        ScalarParser(text.replace(r"\pi", "p"), {"p"})
        .parse()
        .subs(sp.Symbol("p", real=True), sp.pi)
    )


def repair(parts, answer, answer_html, html):
    from ..core.content_readback import _presentation_html
    from ..word_problems.common import RepairPlan, rewrite

    condition, ans, solution = parts
    transformations = []
    for item, key, title, expected in (
        (ans, "answer", "Ответ", answer_html),
        (solution, "solution", "Решение", html),
    ):
        if item is None or _presentation_html(item.get("html", "")) != (
            _presentation_html(expected)
        ):
            transformations.append(rewrite(item, key, title, expected))
    return RepairPlan(answer, condition["html"], html, tuple(transformations))
