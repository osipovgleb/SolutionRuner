"""Prepare exact solutions for equations in OGE mathematics task 9."""

import json
import re
import unicodedata
from fractions import Fraction
from functools import cache
from html import escape
from math import lcm
from pathlib import Path

import sympy as sp
from bs4 import BeautifulSoup
from sympy.parsing.sympy_parser import (
    implicit_multiplication,
    parse_expr,
    standard_transformations,
)

from solution_runner.pipelines.core.numbers import (
    format_answer,
    parse_rational,
    terminating_decimal_places,
)

from .group_26656 import RepairPlan
from .group_26667_planner import discriminant_work
from .group_509214_planner import UnsupportedCondition, _expand_side, _rewrite, _section

X = sp.Symbol("x")
INTRO = r"^(?:Решите уравнение|Найдите кор(?:ень|ни) уравнения)\s*:?\s*"
ANSWER_RULE = re.compile(r"\bЕсли\b|\bВ ответ\b", re.IGNORECASE)
LEGACY_ROOT_RULE = (
    "Если корней несколько, запишите их в порядке возрастания через точку с запятой."
)
MULTIPLE_ROOT_RULE = "Если корней несколько, запишите их в порядке возрастания без пробелов и других разделительных знаков."
FRACTION = re.compile(r"\\frac\{([^{}]+)\}\{([^{}]+)\}")


@cache
def reviewed_answers():
    # The formula and answer instruction were checked against Parsed source
    # text or original formula alt text for each listed problem.
    path = Path(__file__).parent / "assets/oge/task9-reviewed-answers.json"
    return json.loads(path.read_text(encoding="utf-8"))


def read_condition(html):
    soup = BeautifulSoup(html, "html.parser")
    for sup in soup.find_all("sup"):
        sup.replace_with("^" + sup.get_text(strip=True))
    for span in soup.select("[data-inline-latex]"):
        span.replace_with(str(span["data-inline-latex"]))
    text = soup.get_text(" ").replace("\u00ad", "").replace("\u200b", "")
    text = " ".join(text.split()).replace("\u2212", "-").strip()
    match = re.match(INTRO, text)
    if not match:
        raise ValueError("Не распознано начало условия уравнения")
    remainder = text[match.end() :].strip()
    instruction = ANSWER_RULE.split(remainder, maxsplit=1)
    formula = instruction[0].rstrip(" .,:")
    suffix = instruction[1] if len(instruction) == 2 else ""
    if formula.startswith("[Описание изображения"):
        formula_match = re.search(r":\s*([0-9x()+\-^= ]+=[0-9x()+\-^= ]+)\.", formula)
        if not formula_match:
            raise ValueError("В описании изображения нет однозначной записи уравнения")
        formula = formula_match[1]
    suffix = "".join(
        char
        for char in unicodedata.normalize("NFD", suffix.casefold())
        if not unicodedata.combining(char)
    )
    if "возрастан" in suffix:
        selection = "all-separated" if "точку с запято" in suffix else "all"
    elif "меньш" in suffix:
        selection = "min"
    elif "больш" in suffix:
        selection = "max"
    elif suffix:
        raise ValueError("Не распознано правило записи ответа")
    else:
        selection = "all-separated"
    return re.sub(r"\s+", "", formula), selection


def present_condition(html, formula, degree):
    html = html.replace(LEGACY_ROOT_RULE, MULTIPLE_ROOT_RULE)
    text = BeautifulSoup(html, "html.parser").get_text(" ").replace("\u00ad", "")
    text = " ".join(text.split())
    instruction = ANSWER_RULE.search(text)
    if "[Описание изображения" in text:
        html = f'<p>Решите уравнение <span data-inline-latex="{escape(formula, quote=True)}"></span>.</p>'
        if instruction:
            html += f"<p>{escape(text[instruction.start() :])}</p>"
    if degree > 1 and not instruction:
        html += f"<p>{MULTIPLE_ROOT_RULE}</p>"
    return html


def parse_side(latex):
    expression = re.sub(r"\^\{([23])\}", r"^\1", latex)
    expression = FRACTION.sub(r"((\1)/(\2))", expression)
    if (
        not re.fullmatch(r"[0-9x().+*/^\-]+", expression)
        or len(expression) > 200
        or re.search(r"\^(?![23](?![\d.]))|\*\*|//", expression)
    ):
        raise ValueError("Не распознана запись стороны уравнения")
    return parse_expr(
        expression.replace("^", "**"),
        local_dict={"x": X},
        transformations=standard_transformations + (implicit_multiplication,),
        evaluate=False,
    )


def line(latex):
    return (
        '<center><p><span data-inline-latex="'
        + escape(latex, quote=True)
        + '"></span></p></center>'
    )


def alternatives(values):
    rows = r"\\".join(f"x&={value}" for value in values)
    return r"\left[\begin{aligned}" + rows + r"\end{aligned}\right."


def division_steps(numerator, denominator, *, show_integer_fraction=False):
    scale = lcm(int(sp.denom(numerator)), int(sp.denom(denominator)))
    numerator, denominator = int(numerator * scale), int(denominator * scale)
    value = Fraction(numerator, denominator)
    sign = "-" if value < 0 else ""
    top, bottom = abs(numerator), abs(denominator)

    def fraction(top, bottom):
        return rf"{sign}\frac{{{top}}}{{{bottom}}}"

    if value.denominator == 1:
        if show_integer_fraction and bottom > 1:
            return f"{fraction(top, bottom)}={value.numerator}"
        return str(value.numerator)

    steps = [fraction(top, bottom)]
    if str(bottom).rstrip("0") == "1":
        return "=".join((*steps, format_answer(value).replace(",", "{,}")))
    reduced = (abs(value.numerator), value.denominator)
    if (top, bottom) != reduced:
        top, bottom = reduced
        steps.append(fraction(top, bottom))

    places = terminating_decimal_places(value)
    if places is not None:
        multiplier = 10**places // bottom
        if multiplier > 1:
            steps.append(fraction(top * multiplier, bottom * multiplier))
        steps.append(format_answer(value).replace(",", "{,}"))
    return "=".join(steps)


def opened_side(formula):
    if "(" not in formula:
        return formula
    # Write the implied coefficient on a parenthesis that starts an additive term.
    formula = re.sub(r"(^|[+-])\(", r"\g<1>1(", formula)
    try:
        _, _, expanded = _expand_side(formula)
    except UnsupportedCondition:
        return sp.latex(sp.cancel(parse_side(formula)))
    return expanded


def difference(first, second, variable=False):
    latex = sp.latex
    term = lambda n: latex(n * X if variable else n)
    values = [term(first)] if first or not second else []
    if second:
        values.append(
            ("+" if second < 0 and values else "-" if second > 0 else "")
            + term(abs(second))
        )
    return "".join(values)


def linear_solution(formula, left, right):
    latex = sp.latex
    expanded = [sp.Poly(sp.cancel(side), X) for side in (left, right)]
    a, c = (side.nth(1) for side in expanded)
    b, d = (side.nth(0) for side in expanded)
    steps = [formula]
    if "(" in formula:
        steps.append("=".join(map(opened_side, formula.split("="))))
        steps.append(f"{latex(expanded[0].as_expr())}={latex(expanded[1].as_expr())}")
    steps.extend(
        (
            f"{difference(a, c, variable=True)}={difference(d, b)}",
            f"{latex((a - c) * X)}={latex(d - b)}",
        )
    )
    result = f"x={division_steps(d - b, a - c)}"
    separate_division = result.count("=") > 1
    if not separate_division:
        steps.append(result)
    unique = []
    for step in steps:
        if not unique or step.replace(" ", "") != unique[-1].replace(" ", ""):
            unique.append(step)
    chain = r"\iff ".join(unique)
    if len(chain.replace(" ", "")) > 64 and len(unique) >= 4:
        first = r"\iff ".join(unique[:2])
        rest = r"\iff ".join(unique[2:])
        html = line(first) + line(r"\iff " + rest)
    else:
        html = line(chain)
    return html + line(r"\iff " + result) if separate_division else html


def build_solution(formula, left, right, polynomial, poles, roots, selection):
    if (
        polynomial.degree() == 1
        and not poles
        and all(sp.degree(sp.cancel(side), X) <= 1 for side in (left, right))
    ):
        return linear_solution(formula, left, right)
    latex = sp.latex
    parts = [line(formula)]
    if poles:
        parts += [
            "<p>Исключим значения, при которых знаменатель равен нулю.</p>",
            line(r"x\notin\left\{" + ",".join(map(latex, poles)) + r"\right\}"),
            "<p>Умножим обе части уравнения на общий знаменатель и приведём подобные слагаемые.</p>",
        ]
    elif polynomial.degree() == 1:
        expanded = f"{latex(sp.expand(left))}={latex(sp.expand(right))}"
        if "(" in formula:
            parts.extend(("<p>Раскроем скобки.</p>", line(expanded)))
        parts.append(
            "<p>Перенесём слагаемые с переменной в левую часть, а числа в правую.</p>"
        )

    root_divisions = {root: (root.p, root.q) for root in roots}
    root_substitutions = {}
    if polynomial.degree() == 1:
        a, b = polynomial.all_coeffs()
        root_divisions[roots[0]] = (-b, a)
        parts.append(line(f"{latex(a * X)}={latex(-b)}"))
        if a != 1:
            parts.append("<p>Разделим обе части на коэффициент при переменной.</p>")
    else:
        reduced = f"{latex(polynomial.as_expr())}=0"
        if re.sub(r"\s+|\{([23])\}", r"\1", reduced) != re.sub(
            r"\s+|\{([23])\}", r"\1", formula
        ):
            if not poles:
                parts.append("<p>Приведём уравнение к стандартному виду.</p>")
            parts.append(line(reduced))
        if polynomial.degree() == 2:
            a, b, c = polynomial.all_coeffs()
            if a < 0:
                parts.extend(
                    (
                        "<p>Умножим обе части на −1.</p>",
                        line(f"{latex(-polynomial.as_expr())}=0"),
                    )
                )
                a, b, c = -a, -b, -c

            def quadratic_number(value, *, squared=False):
                text = latex(value)
                if value < 0 or squared and value.q != 1:
                    text = f"({text})"
                return text + "^{2}" if squared else text

            discriminant, substitution, arithmetic = discriminant_work(
                a, b, c, latex_number=quadratic_number
            )
            sqrt_discriminant = sp.sqrt(discriminant)
            base, denominator = -b, 2 * a
            for direction in (-1, 1) if discriminant else (0,):
                numerator = base + direction * sqrt_discriminant
                root = numerator / denominator
                if root not in root_divisions:
                    continue
                root_divisions[root] = (numerator, denominator)
                if direction:
                    sign = "+" if direction > 0 else "-"
                    radical = rf"\sqrt{{{latex(discriminant)}}}"
                    before = f"{latex(base)}{sign}{radical}"
                    after = f"{latex(base)}{sign}{latex(sqrt_discriminant)}"
                    den = latex(denominator)
                    root_substitutions[root] = (
                        rf"\frac{{{before}}}{{{den}}}=\frac{{{after}}}{{{den}}}="
                    )
            parts += [
                "<p>Вычислим дискриминант и применим формулу корней квадратного уравнения.</p>",
                line(f"D=b^2-4ac={substitution}={arithmetic}={latex(discriminant)}"),
            ]
        else:
            factored = sp.factor(polynomial.as_expr())
            if factored != polynomial.as_expr():
                parts += [
                    "<p>Разложим левую часть на множители. Произведение равно нулю, когда один из множителей равен нулю.</p>",
                    line(f"{latex(factored)}=0"),
                ]
    if poles:
        parts.append(
            "<p>Оставим корни, которые входят в область допустимых значений.</p>"
        )
    values = [
        root_substitutions.get(root, "")
        + division_steps(
            *root_divisions[root], show_integer_fraction=polynomial.degree() == 2
        )
        for root in roots
    ]
    if len(roots) == 1:
        parts.append(line(f"x={values[0]}"))
    else:
        parts.append(line(alternatives(values)))
        if selection in ("min", "max"):
            word = "меньший" if selection == "min" else "больший"
            parts.append(f"<p>В ответ запишем {word} из корней.</p>")
    return "".join(parts)


def build_context_repair_plan(context, *, parent_solution_html=""):
    content = context.get("normalized_content")
    if not isinstance(content, dict) or content.get("schema_version") != 3:
        raise ValueError("Требуется нормализованная карточка версии 3")
    condition = _section(content, "condition")
    if not condition or condition.get("asset_keys"):
        raise ValueError("Требуется уравнение в тексте условия")
    condition_html = condition["html"]
    formula, selection = read_condition(condition_html)
    if formula.count("=") != 1:
        raise ValueError("Требуется одно уравнение")
    try:
        left, right = map(parse_side, formula.split("="))
        denominators = {
            power.base
            for side in (left, right)
            for power in side.atoms(sp.Pow)
            if power.exp == -1
        }
        poles = sorted(
            {
                root
                for denominator in denominators
                for root in sp.solve(denominator, X)
                if root.is_real
            }
        )
        numerator, _ = sp.fraction(sp.together(left - right))
        polynomial = sp.Poly(numerator, X, domain=sp.QQ)
    except (SyntaxError, TypeError, sp.PolynomialError, sp.CoercionFailed) as error:
        raise ValueError("Не удалось прочитать рациональное уравнение") from error
    if polynomial.degree() not in (1, 2, 3):
        raise ValueError("Степень приведённого уравнения вне диапазона 1–3")
    roots = [root for root in sorted(set(polynomial.real_roots())) if root not in poles]
    if not roots:
        raise ValueError("Уравнение не имеет допустимых корней")
    if not all(root.is_Rational for root in roots):
        raise ValueError("Уравнение имеет нерациональные корни")
    selected = {
        "all": roots,
        "all-separated": roots,
        "min": roots[:1],
        "max": roots[-1:],
    }[selection]
    values = [
        format_answer(Fraction(int(root.p), int(root.q)), allow_latex_fraction=True)
        for root in selected
    ]
    answer = "".join(values)
    answer_section = _section(content, "answer")
    existing = BeautifulSoup(
        (answer_section or {}).get("html") or "", "html.parser"
    ).get_text("", strip=True)
    existing = re.sub(r"\s+", "", existing.replace("−", "-"))
    normalized_answer = existing.replace(".", ",")
    matches = normalized_answer == answer
    matches_legacy = len(values) > 1 and normalized_answer == ";".join(values)
    if len(selected) == 1 and existing and not matches:
        try:
            matches = parse_rational(existing) == parse_rational(answer)
        except ValueError:
            pass
    reviewed = reviewed_answers().get(context.get("problem_id"))
    if (
        existing
        and not matches
        and not matches_legacy
        and (not reviewed or reviewed[1:] != [formula, selection, existing])
    ):
        raise ValueError(
            f"Ответ каталога {existing!r} расходится с вычисленным {answer!r}"
        )

    solution = build_solution(formula, left, right, polynomial, poles, roots, selection)
    prior_solution = _section(content, "solution")
    changes = []
    condition_html = present_condition(condition_html, formula, polynomial.degree())
    if condition_html != condition["html"]:
        changes.append(_rewrite(condition, "condition", "Условие", condition_html))
    if not prior_solution or prior_solution.get("html") != solution:
        changes.append(_rewrite(prior_solution, "solution", "Решение", solution))
    if not matches:
        answer_html = f'<p><span data-effect="spaced">{escape(answer)}</span></p>'
        if "\\" in answer:
            latex_answer = escape(answer.replace(",", "{,}"), quote=True)
            answer_html = f'<p><span data-inline-latex="{latex_answer}">{escape(answer)}</span></p>'
        changes.append(_rewrite(answer_section, "answer", "Ответ", answer_html))
    return RepairPlan(answer, condition_html, solution, tuple(changes))
