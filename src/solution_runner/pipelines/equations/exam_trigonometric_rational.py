"""Keep uncancelled numerators and every original pole of a function fraction."""

import sympy as sp

from ..probability.common import line
from ..word_problems.common import UnsupportedCondition
from .exam_trigonometric_compile import C, S
from .trig_angles import C as NUMERIC_C
from .trig_angles import S as NUMERIC_S


def compile_half_angle_fraction(values, atoms, denominators, preferred):
    half_angles = {symbol for symbol, atom in atoms.items() if atom.coefficient.q == 2}
    if (
        not half_angles
        or half_angles == atoms.keys()
        or not any(d.has(*half_angles) for d in denominators)
    ):
        return None

    from .exam_trigonometric_methods import Equation
    from .exam_trigonometric_radical_equation import compile_values

    (left, right), poles, identities = compile_values(values, atoms, denominators)
    fraction = sp.cancel(left - right)
    numerator, denominator = sp.fraction(fraction)
    if (
        not poles
        or denominator.free_symbols - {S, C}
        or any(
            not pole.is_polynomial(S, C) or sp.Poly(pole, S, C).total_degree() > 2
            for pole in poles
        )
    ):
        raise UnsupportedCondition("the original half-angle poles must be bounded")
    return Equation(
        reviewed_numerator(numerator, preferred),
        identities,
        sp.S.One,
        poles,
        fraction=fraction,
    )


def compile_fraction(values, compiled, poles, scale, identities, preferred=None):
    from .exam_trigonometric_methods import Equation

    variables = set().union(*(p.free_symbols for p in poles))
    if not variables or not variables <= {S, C}:
        raise UnsupportedCondition("the original poles must use sine and cosine")
    if any(
        not p.is_polynomial(S, C) or sp.Poly(p, S, C).total_degree() > 2 for p in poles
    ):
        raise UnsupportedCondition(
            "the original poles must be bounded function polynomials"
        )
    expression = (
        (values[0] - values[1])
        .xreplace(compiled)
        .xreplace({NUMERIC_S: S, NUMERIC_C: C})
    )
    expression, complements = complement_denominators(expression, scale)
    identities += complements
    expression = sp.together(expression)
    numerator, denominator = sp.fraction(expression)
    if denominator.free_symbols - {S, C}:
        raise UnsupportedCondition("the original fraction must use sine and cosine")
    raw = reviewed_numerator(numerator, preferred)
    return Equation(raw, identities, scale, poles, fraction=expression)


def reviewed_numerator(numerator, preferred):
    from .exam_trigonometric_factors import project
    from .exam_trigonometric_linear_phase import branch as phased_branch

    if not numerator.is_polynomial(S, C) or sp.Poly(numerator, S, C).total_degree() > 4:
        raise UnsupportedCondition("a bounded polynomial numerator is required")
    raw, factors = project(numerator, preferred)
    functions = raw.free_symbols
    if functions == {S, C}:
        _, factored = sp.factor_list(raw, S, C, extension=True)
        factors = [f for f, _ in factored]
    if (
        raw == 0
        or not functions <= {S, C}
        or any(
            phased_branch(f) is None
            and (
                len(f.free_symbols) != 1
                or sp.degree(f, next(iter(f.free_symbols))) not in (1, 2)
            )
            for f in factors
        )
    ):
        raise UnsupportedCondition(
            "the uncancelled numerator must split into linear or quadratic function factors"
        )
    return sp.expand(raw)


def complement_denominators(expression, scale):
    replacements = {}
    identities = []
    angle = sp.latex(scale * sp.Symbol("x", real=True))
    for power in expression.atoms(sp.Pow):
        if not power.exp.is_Integer or power.exp >= 0:
            continue
        for variable, other in ((C, S), (S, C)):
            coefficient = sp.cancel(power.base / (1 - variable**2))
            if coefficient and not coefficient.free_symbols:
                replacement = coefficient * other**2
                replacements[power.base] = replacement
                text = sp.latex(
                    power.base,
                    symbol_names={S: r"\sin(" + angle + ")", C: r"\cos(" + angle + ")"},
                )
                identities.append((text, replacement))
                break
    return expression.xreplace(replacements), tuple(identities)


def proof(a):
    from .exam_trigonometric_proof import formula, polynomial

    if len(a.branches) != 1:
        return direct_proof(a)
    branch = a.branches[0]
    if (
        len(a.fraction.free_symbols) > 1
        or sp.degree(branch.polynomial, branch.variable) == 1
        or (
            not a.substitution
            and len(set().union(*(p.free_symbols for p in a.poles))) > 1
        )
    ):
        return direct_proof(a, branch)
    name = a.substitution or "t"
    parameter = sp.Symbol(name, real=True)
    html = (
        "<p>До приведения к общему знаменателю запишем ограничения исходных дробей:</p>"
    )
    for pole in a.poles:
        html += line(formula(pole) + r"\ne0")
    html += "<p>Сделаем замену:</p>" + line(name + "=" + formula(branch.variable))
    html += "<p>Приведём к общему знаменателю без потери исходных ограничений:</p>"
    html += line(sp.latex(a.fraction.subs(branch.variable, parameter)) + "=0")
    html += polynomial(
        branch,
        substitution=name,
        allowed_residues=branch.residues,
        factorization=a.factorization,
        sine_inverse=a.sine_inverse,
    )
    for value in branch.excluded:
        html += (
            "<p>При "
            + name
            + " = "
            + str(value)
            + " один из исходных знаменателей равен нулю; это значение исключено.</p>"
        )
    return (
        "<p>Решим рациональное уравнение относительно тригонометрической функции:</p>",
        html,
    )


def direct_proof(a, branch=None):
    from .exam_trigonometric_compile import T, U
    from .exam_trigonometric_pole_proof import checked_levels, ratio_fraction_proof
    from .exam_trigonometric_proof import formula, polynomial
    from .exam_trigonometric_variants import argument

    if (
        a.raw.free_symbols in ({T}, {U})
        and a.raw.subs(next(iter(a.raw.free_symbols)), 0) == 0
    ):
        return ratio_fraction_proof(a)

    angle = argument(a.scale)
    html = "<p>Запишем ограничения исходной дроби до сокращения:</p>"
    for pole in a.poles:
        html += line(formula(pole, angle) + r"\ne0")
    from .exam_trigonometric_pole_proof import doubled_pole_conditions

    html += doubled_pole_conditions(a)
    html += line(a.original)
    shared = len(a.poles) == 2 and a.poles[0] == a.poles[1]
    if shared:
        sources = tuple(text for text, value in a.identities if value == a.poles[0])
        if len(sources) == 2:
            html += "<p>Знаменатели равны по формуле приведения; на исходной области определения можно приравнять числители:</p>"
            html += line(sources[0] + "=" + sources[1] + r"\ne0")
    for text, value in a.identities:
        if value not in (S, C):
            html += line(text + "=" + formula(value, angle))
    html += "<p>На этой области определения используем формулы приведения и сокращаем только ненулевые множители:</p>"
    html += line(formula(a.fraction, angle) + "=0")
    html += "<p>Числитель должен равняться нулю, а исходный знаменатель — оставаться ненулевым:</p>"
    numerator, _ = sp.fraction(a.fraction)
    if (
        numerator != a.raw
        and numerator.is_polynomial(S, C)
        and a.raw.is_polynomial(S, C)
        and sp.rem(numerator - a.raw, S * S + C * C - 1, S) == 0
    ):
        html += line(formula(S * S + C * C, angle) + "=1")
        html += line(formula(a.raw, angle) + "=0")
    html += line(formula(sp.factor(a.raw, extension=True), angle) + "=0")
    for item in (branch,) if branch is not None else a.branches:
        from .exam_trigonometric_inverse import angles

        partial = any(
            q not in item.residues
            for v in item.values
            for q in angles(item.variable, v, a.allow_inverse)
        )
        html += polynomial(
            item,
            angle=angle,
            root_scale=a.scale,
            allowed_residues=None if partial else item.residues,
            allow_inverse=a.allow_inverse,
            factorization=a.factorization,
            sine_inverse=a.sine_inverse,
        )
        html += checked_levels(a, item)
    if any(
        set(b.residues)
        != {q for v in b.values for q in angles(b.variable, v, a.allow_inverse)}
        for b in a.branches
    ):
        from .exam_trigonometric_proof import families

        html += "<p>После проверки исходных ограничений остаются серии:</p>"
        html += "".join(line(f + r",\quad k\in\mathbb Z") for f in families(a))
    html += "<p>В каждой серии оставлены только корни, не обращающие исходный знаменатель в нуль.</p>"
    if a.merged:
        from .exam_trigonometric_proof import families

        html += "<p>Объединим полученные серии в одну арифметическую прогрессию:</p>"
        for text in families(a):
            html += line(text + r",\quad k\in\mathbb Z")
    return "<p>Решим уравнение с сохранением области определения дроби:</p>", html
