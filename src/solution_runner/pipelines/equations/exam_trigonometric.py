"""Reduce reviewed identities, keep zero factors and select exact periodic roots."""

from dataclasses import replace

import sympy as sp

from ..word_problems.common import UnsupportedCondition
from ..word_problems.math_common import primitive
from . import (
    exam_trigonometric_compile,
    exam_trigonometric_equation,
    exam_trigonometric_inverse,
    exam_trigonometric_selection,
    exam_trigonometric_style,
)
from .exam_exponential import X
from .exam_logarithmic_algebra import roots
from .exam_scalar import compare
from .exam_trigonometric_compile import C, S, T, U
from .exam_trigonometric_equation import analysis_fields
from .exam_trigonometric_inverse import (
    ordered,
    select_inverse,
)
from .exam_trigonometric_models import Analysis
from .exam_trigonometric_models import Branch as _Branch
from .exam_trigonometric_selection import (
    canonical,
    equivalent_series,
)
from .exam_trigonometric_square_difference import parameter as integer_parameter
from .exam_trigonometric_style import (
    circle_note,
    homogeneous_method,
    parent_style,
    selection_note,
)
from .exam_trigonometric_sum_identities import style as sum_identity_style

Branch = _Branch

method_equation = exam_trigonometric_equation.method_equation
compile_equation = exam_trigonometric_compile.compile_equation
table = exam_trigonometric_compile.table
angles = exam_trigonometric_inverse.angles
method_series = exam_trigonometric_selection.method_series
periodic = exam_trigonometric_selection.periodic
root_series = exam_trigonometric_selection.root_series
division = exam_trigonometric_style.division


def solve_branches(raw, preferred, allow_inverse=False, *, factored=False, poles=()):
    from .exam_trigonometric_factors import project, separated
    from .exam_trigonometric_grouping import mixed_branches
    from .exam_trigonometric_linear_phase import branch as phased_branch
    from .exam_trigonometric_ratios import linear_branch, ratio_branch

    if raw.has(T, U):
        return ratio_branch(raw, U if raw.has(U) else T)
    if preferred in (T, U):
        return mixed_branches(raw, allow_inverse=allow_inverse)
    if factored:
        from .exam_trigonometric_factors import source_factors

        reduced, expressions = raw, source_factors(raw)
    else:
        reduced, expressions = project(raw, preferred)
    branches = []
    for expression in expressions:
        variables = expression.free_symbols & {S, C}
        if len(variables) != 1:
            mixed = linear_branch(expression) or phased_branch(
                expression, allow_inverse=allow_inverse
            )
            if mixed is not None:
                branches.append(mixed)
                continue
            separate = separated(raw, preferred, allow_inverse)
            return (
                separate
                if separate is not None
                else mixed_branches(raw, allow_inverse=allow_inverse)
            )
        variable = variables.pop()
        p = primitive(expression, (variable,))
        values = roots(p.subs(variable, X))
        accepted = tuple(
            v
            for v in values
            if compare(v, -sp.Integer(1)) >= 0 and compare(v, sp.Integer(1)) <= 0
        )
        from .exam_trigonometric_domain import level_branch

        branches.append(
            level_branch(variable, p, values, accepted, allow_inverse, poles)
        )
    if any(b.original is not None for b in branches):
        reduced = raw
    if factored:
        zero = S if sp.rem(raw, S * S, S) == 0 else C
        branches.sort(key=lambda b: b.variable != zero)
    return reduced, tuple(sorted(branches, key=lambda b: b.original is not None))


def select(series, bounds):
    lo, hi, lc, uc = bounds
    if hi - lo > 20 or max(abs(lo), abs(hi)) > 1000:
        raise UnsupportedCondition(
            "the reviewed interval must have bounded rational multiples of pi"
        )
    if (isinstance(lo, sp.Basic) and lo.has(sp.E)) or (
        isinstance(hi, sp.Basic) and hi.has(sp.E)
    ):
        from .exam_trigonometric_inverse import select_euler

        return select_euler(series, bounds)
    if any(not isinstance(q, int) and q.is_Rational is not True for q, _ in series):
        return select_inverse(series, bounds)
    selected = set()
    trace = []
    for offset, period in series:
        start = int(sp.ceiling((lo - offset) / period))
        end = int(sp.floor((hi - offset) / period))
        if not lc and offset + start * period == lo:
            start += 1
        if not uc and offset + end * period == hi:
            end -= 1
        values = tuple(offset + k * period for k in range(start, end + 1))
        selected.update(values)
        trace.append((offset, period, start, end, values))
    return tuple(sorted(selected)), tuple(trace)


def analyze(formula, interval, bounds, parent_html, *, allow_inverse=False):
    from .exam_trigonometric_log_common import numeric_bases

    formula, parent_html = numeric_bases(formula), numeric_bases(parent_html)
    if bounds is None:
        result = analyze(
            formula,
            r"[0;2\pi)",
            (sp.S.Zero, 2 * sp.pi, True, False),
            parent_html,
            allow_inverse=allow_inverse,
        )
        return replace(
            result, single_part=True, interval="", selected=(), selections=()
        )
    from .exam_trigonometric_auxiliary_notes import split
    from .exam_trigonometric_four_methods import split as split_four
    from .exam_trigonometric_radical_style import split as split_radical

    parent_html = exam_trigonometric_style.parent_with_corrected_circle(parent_html)
    parent_html, radical_notes = split_radical(parent_html, formula)
    parent_html, four_methods = split_four(parent_html)
    parent_html, auxiliary_notes = split(parent_html)
    from .exam_trigonometric_global_radical import reviewed as global_radical
    from .exam_trigonometric_methods import methods, preference
    from .exam_trigonometric_radical_equation import variable_radicals
    from .exam_trigonometric_radical_style import kind as radical_kind
    from .exam_trigonometric_sine_pair import reviewed as equal_sines
    from .exam_trigonometric_translation import read_method

    if (
        global_radical(parent_html)
        or sum_identity_style(parent_html)
        or equal_sines(parent_html)
        or (radical_kind(parent_html) and variable_radicals(formula))
    ):
        translation, shifted_notation = sp.S.Zero, False
    else:
        parent_html, translation, shifted_notation = read_method(parent_html)
    primary, alternative = methods(parent_html)
    result = analyze_method(
        formula,
        interval,
        bounds,
        primary,
        translation=translation,
        shifted_notation=shifted_notation,
        allow_inverse=allow_inverse,
    )
    if alternative is not None:
        function, multiple = preference(alternative)
        style = (
            {"sin": S, "cos": C, "tg": T, "ctg": U}[function],
            False,
            False,
            "none",
            None,
            result.selection_method,
        )
        second = analyze_method(
            formula,
            interval,
            bounds,
            alternative,
            style=style,
            preferred_scale=multiple,
            allow_inverse=allow_inverse,
        )
        if (
            canonical(result.series) != canonical(second.series)
            or not equivalent_series(result.series, second.series)
            or result.selected != second.selected
        ):
            raise UnsupportedCondition(
                "the parent methods must yield identical complete root sets"
            )
        result = replace(result, alternative=second, image_position="after-intro")
    if auxiliary_notes:
        from .exam_trigonometric_auxiliary_notes import finish

        result = finish(result)
    if radical_notes:
        if (
            result.radical_equation is None
            or result.radical_equation.kind != radical_notes[1]
        ):
            raise UnsupportedCondition(
                "every radical note must share the primary equation certificate"
            )
        result = replace(result, radical_notes=radical_notes)
    if four_methods:
        from .exam_trigonometric_four_methods import certify

        result = certify(result)
    from .exam_trigonometric_triple_angle import retain_sine_note

    return retain_sine_note(result, parent_html)


def _figure_position(compiled, parent_html, position):
    if compiled.power_equality is not None or compiled.power_polynomial is not None:
        from .exam_trigonometric_power_style import figure_stage, quotient_figure

        grouping = compiled.power_equality.grouping if compiled.power_equality else None
        offset_figure = bool(
            compiled.power_equality
            and compiled.power_equality.root_offset
            and quotient_figure(parent_html, compiled.power_equality.exponent)
        )
        position = (
            "after-polynomial"
            if (grouping is not None and grouping.figure_after_grouping)
            or offset_figure
            or (
                compiled.power_polynomial is not None
                and compiled.power_polynomial.style.figure_after_polynomial
            )
            else figure_stage(parent_html)
        )
    if (
        compiled.absolute_affine is not None
        and compiled.absolute_affine.intermediate_image
    ):
        position = "absolute-case"
    return position


def analyze_method(
    formula,
    interval,
    bounds,
    parent_html,
    *,
    style=None,
    preferred_scale=None,
    translation=sp.S.Zero,
    shifted_notation=False,
    allow_inverse=False,
):
    from .exam_trigonometric_methods import (
        factorized,
        preference,
    )

    preferred, square, alternating, position, substitution, method = (
        style or parent_style(parent_html, formula=formula)
    )
    if preferred_scale is None:
        _, preferred_scale = preference(parent_html)
    if homogeneous_method(parent_html):
        preferred, preferred_scale = T, sp.S.One
    allow_inverse = (
        allow_inverse
        or method == "inequalities"
        or any(name in parent_html for name in (r"\arccos", r"\arcsin"))
    )
    compiled, domain = exam_trigonometric_equation.compile_parent(
        formula, preferred, preferred_scale, translation, parent_html
    )
    position = _figure_position(compiled, parent_html, position)
    from .exam_trigonometric_factors import method_branches

    compiled, reduced, branches, preferred = method_branches(
        compiled, preferred, allow_inverse, domain, parent_html, translation=translation
    )
    if compiled.strict_quotient is not None:
        position = {
            "none": "none",
            "outside": "outside",
            "domain": "after-intro",
            "double_identity": "after-intro",
        }[compiled.strict_quotient.stage]
    if compiled.original_quotient is not None:
        position = compiled.original_quotient.stage
    raw, identities = compiled.raw, compiled.identities
    if len(branches) == 1:
        preferred = branches[0].variable
    residues = ordered(q for b in branches for q in b.residues)
    series, merged, dividing = method_series(
        branches,
        residues,
        compiled,
        domain,
        parent_html,
        (preferred, method),
        allow_inverse=allow_inverse,
    )
    qbounds = tuple(sp.cancel(b / sp.pi) for b in bounds[:2]) + bounds[2:]
    from .exam_trigonometric_selection import finish

    result = finish(
        Analysis(
            formula,
            raw,
            identities,
            reduced,
            branches,
            residues,
            series,
            (),
            (),
            interval,
            qbounds,
            preferred,
            square,
            alternating,
            position,
            substitution,
            method,
            factorized(parent_html),
            domain,
            allow_inverse=allow_inverse,
            merged=merged,
            translation=translation,
            division=dividing,
            shifted_notation=shifted_notation,
            selection_note=selection_note(parent_html),
            sine_inverse=r"\arcsin" in parent_html,
            circle_note=circle_note(parent_html),
            parameter=integer_parameter(parent_html),
            **analysis_fields(compiled),
        )
    )

    from .exam_trigonometric_selection import finalize

    return finalize(result, parent_html)


def build_context_repair_plan(
    context, *, parent_solution_html="", generated_solution_assets=()
):
    from .exam_input import repair
    from .exam_trigonometric_circle import CIRCLES, image, read
    from .exam_trigonometric_log_selection import source as dual_selection_source
    from .exam_trigonometric_proof import render
    from .exam_trigonometric_source_selection import retain_arithmetic_selection
    from .expression_repair import with_condition_repair
    from .verified_expression_repair import repair_verified_condition

    context, condition_change = repair_verified_condition(context, validate=read)
    parts, formula, interval, bounds = read(context)
    inverse_figure = any(
        CIRCLES.get(asset.get("asset_id"), {}).get("reviewed_inverse_angles")
        for asset in context["normalized_content"].get("assets", ())
    )
    a = analyze(
        formula, interval, bounds, parent_solution_html, allow_inverse=inverse_figure
    )
    dual_selection = dual_selection_source(context)
    if dual_selection and dual_selection[1]["log_selection_line"].get("raster_id"):
        a = replace(a, selection_method="circle_and_line", image_position="selection")
    if not context["normalized_content"].get("assets"):
        a = retain_arithmetic_selection(a)
    if a.image_position == "none" and context["normalized_content"].get("assets"):
        a = replace(a, image_position="after-steps")
    markup, key, asset_changes = image(
        context, a, generated_solution_assets, parent_html=parent_solution_html
    )
    keys = list(key) if isinstance(key, tuple) else [key] if key else []
    plan = repair(parts, *render(a, markup))
    changes = list(plan.transformations)
    if (
        not any(
            t["transformation_target_id"].startswith("section:solution")
            for t in changes
        )
        and (parts[2] or {}).get("asset_keys") != keys
    ):
        from ..word_problems.common import rewrite

        changes.append(rewrite(parts[2], "solution", "Решение", plan.solution_html))
    for t in changes:
        if t["transformation_target_id"].startswith("section:solution"):
            t["value"]["asset_keys"] = keys
    return with_condition_repair(
        replace(plan, transformations=tuple(asset_changes) + tuple(changes)),
        condition_change,
    )
