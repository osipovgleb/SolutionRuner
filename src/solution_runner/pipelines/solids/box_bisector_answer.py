"""Exact spatial answers retain the ratio origin and explicit angle units."""

from dataclasses import replace
from html import escape

import sympy as sp

from ..probability.solution_diagrams import repair
from ..quadrilaterals.parallelogram.rectangle_proofs import value
from ..triangles.isosceles.planner import _section
from ..triangles.right.basic_parent import _targeted
from ..word_problems.common import rewrite


def prepare(context, model, html, keys, changes):
    numerator, denominator = model.answer.as_numer_denom()
    answer = (
        sp.latex(numerator) + ":" + sp.latex(denominator) + r"\text{, считая от }A_1"
    )
    return _prepare(context, answer, html, keys, changes)


def exact_scalar(context, model, html, keys, changes):
    from .volume_section_format import value as exact_value

    return _prepare(context, exact_value(model.answer), html, keys, changes)


def exact_pair(context, model, html, keys, changes):
    from .volume_section_format import value as exact_value

    first = exact_value(model.q["first_answer"])
    second = exact_value(model.answer)
    answer = r"\text{а) }" + first + r";\qquad\text{б) }" + second
    return _prepare(context, answer, html, keys, changes)


def volume_ratio(context, model, html, keys, changes):
    numerator, denominator = model.answer.as_numer_denom()
    return _prepare(
        context, value(numerator) + ":" + value(denominator), html, keys, changes
    )


def transverse(context, model, html, keys, changes):
    numerator, denominator = model.q["ratio"].as_numer_denom()
    answer = (
        sp.latex(numerator)
        + ":"
        + sp.latex(denominator)
        + r"\text{, считая от }B_1;\quad "
        + value(model.answer)
    )
    return _prepare(context, answer, html, keys, changes)


def plane_degrees(context, model, html, keys, changes, *, radians=True):
    degrees = sp.simplify(model.answer * 180 / sp.pi) if radians else model.answer
    answer = (
        value(degrees) + r"^{\circ}"
        if degrees.is_Rational
        else value(model.answer if radians else sp.simplify(model.answer * sp.pi / 180))
    )
    return _prepare(context, answer, html, keys, changes)


def _prepare(context, answer, html, keys, changes):
    content = context["normalized_content"]
    current = _targeted(_section(content, "answer"))
    plan = repair(
        _section(content, "condition"),
        current,
        _targeted(_section(content, "solution")),
        answer,
        html,
        keys,
        changes,
    )
    markup = (
        '<p><span data-inline-latex="' + escape(answer, quote=True) + '"></span></p>'
    )
    transformations = [
        t
        for t in plan.transformations
        if not t["transformation_target_id"].startswith("section:answer")
    ]
    if current is None or current.get("html") != markup:
        change = rewrite(current, "answer", "Ответ", markup)
        change["value"]["asset_keys"] = []
        transformations.append(change)
    return replace(plan, transformations=tuple(transformations))
