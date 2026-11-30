"""Parent methods: elapsed-time equations, physical roots and harmonic mean."""

import sympy as sp

from ..probability.common import line
from .math_common import fraction as frac
from .math_common import number as n
from .motion_models import X


def half_setup(q):
    known, gap = map(n, (q.values["known"], q.values["gap"]))
    sign = "+" if q.kind == "half_gain" else "-"
    part = "второй" if sign == "+" else "первой"
    total = "2"
    html = f"<p>Пусть v км/ч — скорость первого автомобиля, тогда скорость второго автомобиля на {part} половине пути равна:</p>"
    html += line("v" + sign + gap)
    html += "<p>Расстояние не дано и не спрашивается, поэтому можем принять половину пути за 1, тогда весь путь равен 2. Запишем расстояния, скорости и время движения в таблицу, используя формулу t=S/v.</p>"
    half = "1"
    first_speed = known if sign == "+" else "v-" + gap
    second_speed = "v+" + gap if sign == "+" else known
    def cell(expr):
        return '<td data-align="center" data-valign="middle"><span data-inline-latex="' + expr + '"></span></td>'
    html += '<table><tbody><tr><th data-align="center" data-cell-tone="source-header" data-valign="middle">Участок</th><th data-align="center" data-cell-tone="source-header" data-valign="middle">S</th><th data-align="center" data-cell-tone="source-header" data-valign="middle">v</th><th data-align="center" data-cell-tone="source-header" data-valign="middle">t</th></tr>'
    html += '<tr><td data-align="center" data-valign="middle">Первый автомобиль</td>' + cell(total) + cell('v') + cell(frac(total, 'v')) + '</tr>'
    html += '<tr><td data-align="center" data-valign="middle">Второй автомобиль: первая половина</td>' + cell(half) + cell(first_speed) + cell(frac(half, first_speed)) + '</tr>'
    html += '<tr><td data-align="center" data-valign="middle">Второй автомобиль: вторая половина</td>' + cell(half) + cell(second_speed) + cell(frac(half, second_speed)) + '</tr></tbody></table>'
    html += '<p>Автомобили были в пути одно и то же время, поэтому составим уравнение:</p>'
    if sign == "+":
        equation = (
            frac("2", "v")
            + "="
            + frac("1", known)
            + "+"
            + frac("1", "v+" + gap)
        )
    else:
        equation = frac("2", "v") + "=" + frac("1", known) + "+" + frac("1", "v-" + gap)
    return html, equation


def speed_setup(q):
    gap, distance = n(q.values["gap"]), n(q.values["distance"])
    delay = n(q.durations["delay"].total)
    sign = "-" if q.target_fast else "+"
    if q.kind == "later":
        html = "<p>Пусть v км/ч — скорость велосипедиста, тогда скорость автомобилиста равна:</p>"
        explanation = "Велосипедист был в пути на указанное время больше автомобилиста. Используем формулу времени t=S/v:"
    elif q.kind == "race":
        place = "первым" if q.target_fast else "вторым"
        other = "вторым" if q.target_fast else "первым"
        html = f"<p>Пусть v км/ч — скорость {q.actor}, пришедшего к финишу {place}, тогда скорость {q.actor}, пришедшего {other}, равна:</p>"
        explanation = "Первый участник прибыл к финишу раньше второго. Разность времени прохождения одного и того же расстояния равна указанному времени:"
    else:
        route = "В в А" if q.target_fast else "А в В"
        other = "А в В" if q.target_fast else "В в А"
        html = f"<p>Пусть v км/ч — скорость велосипедиста на пути из {route}, тогда скорость на пути из {other} равна:</p>"
        explanation = "Сделав на обратном пути остановку, велосипедист затратил на обратный путь столько же времени, сколько на путь из А в В:"
    html += line("v" + sign + gap)
    if q.kind == "later":
        labels = ("Велосипедист", "Автомобилист")
    elif q.kind == "race":
        labels = ("Искомый участник", "Другой участник")
    else:
        labels = ("Участок с искомой скоростью", "Другой участок")
    other_speed = "v" + sign + gap
    def cell(expr):
        return '<td data-align="center" data-valign="middle"><span data-inline-latex="' + expr + '"></span></td>'
    html += '<p>Запишем расстояния, скорости и время движения в таблицу:</p>'
    html += '<table><tbody><tr><th data-align="center" data-cell-tone="source-header" data-valign="middle">Участок</th><th data-align="center" data-cell-tone="source-header" data-valign="middle">S</th><th data-align="center" data-cell-tone="source-header" data-valign="middle">v</th><th data-align="center" data-cell-tone="source-header" data-valign="middle">t</th></tr>'
    for label, speed in zip(labels, ("v", other_speed)):
        html += '<tr><td data-align="center" data-valign="middle">' + label + '</td>' + cell(distance) + cell(speed) + cell(frac(distance, speed)) + '</tr>'
    html += '</tbody></table><p>' + explanation + '</p>'
    if q.kind == "later":
        equation = frac(distance, "v") + "-" + frac(distance, "v+" + gap) + "=" + delay
    elif q.target_fast:
        equation = frac(distance, "v") + "+" + delay + "=" + frac(distance, "v-" + gap)
    else:
        equation = frac(distance, "v") + "=" + frac(distance, "v+" + gap) + "+" + delay
    return html, equation


def trip_setup(q):
    delay = n(q.durations["delay"].total)
    meet = n(q.durations["meeting"].total)
    html = "<p>Примем расстояние между городами за 1. Пусть время движения велосипедиста равно x ч, тогда время движения мотоциклиста равно:</p>"
    html += line("x-" + delay)
    header = '<th data-align="center" data-cell-tone="source-header" data-valign="middle">'
    def cell(expr):
        return '<td data-align="center" data-valign="middle"><span data-inline-latex="' + expr + '"></span></td>'
    html += '<p>Для полного пути запишем расстояние, скорость и время:</p><table><tbody><tr>' + ''.join(header + label + '</th>' for label in ('Участник', 'S', 'v', 't')) + '</tr>'
    html += '<tr><td data-align="center" data-valign="middle">Велосипедист</td>' + cell('1') + cell(frac('1', 'x')) + cell('x') + '</tr>'
    html += '<tr><td data-align="center" data-valign="middle">Мотоциклист</td>' + cell('1') + cell(frac('1', 'x-' + delay)) + cell('x-' + delay) + '</tr></tbody></table>'
    html += "<p>Их скорости равны обратным величинам полного времени пути. К моменту встречи они в сумме преодолели всё расстояние между городами:</p>"
    return html, r"\left(" + frac("1", "x") + "+" + frac(
        "1", "x-" + delay
    ) + r"\right)\cdot" + meet + "=1"


def conversions(q):
    html = ""
    for key, duration in q.durations.items():
        if duration.minutes:
            purpose = {
                "meeting": "Время до встречи",
                "total": "Всё время пути",
                "down": "Время спуска",
                "lap_time": "Время до первого обгона",
                "stop": "Время стоянки",
                "elapsed": "Всё время рейса",
            }.get(key, "Указанное время")
            html += f"<p>{purpose} переведём в часы:</p>"
            html += line(
                n(duration.hours)
                + "+"
                + frac(n(duration.minutes), "60")
                + "="
                + n(duration.total)
            )
    return html


def quadratic_steps(a, *, quantities="времени и скоростей"):
    symbol = a.question.symbol
    poly = sp.Poly(a.polynomial, X)
    c2, c1, c0 = (poly.nth(i) for i in (2, 1, 0))
    disc = c1**2 - 4 * c2 * c0
    html = "<p>При указанных ограничениях знаменатели не равны нулю. Умножим уравнение на общий знаменатель:</p>"
    denominator = sp.together(a.balance.left - a.balance.right).as_numer_denom()[1]
    def multiplied_terms(side):
        return [sp.factor(sp.cancel(term * denominator)) for term in sp.Add.make_args(side)]
    left_terms, right_terms = (multiplied_terms(side) for side in (a.balance.left, a.balance.right))
    def unsummed(terms):
        return sp.Add(*terms, evaluate=False)
    def expanded_terms(terms):
        return unsummed([part for term in terms for part in sp.Add.make_args(sp.expand(term))])
    html += line(
        sp.latex(unsummed(left_terms), symbol_names={X: symbol})
        + "="
        + sp.latex(unsummed(right_terms), symbol_names={X: symbol})
    )
    html += line(
        sp.latex(expanded_terms(left_terms), symbol_names={X: symbol})
        + "="
        + sp.latex(expanded_terms(right_terms), symbol_names={X: symbol})
    )
    combined = sp.expand(sum(left_terms) - sum(right_terms))
    if sp.Poly(combined, X).LC() / poly.LC() < 0:
        combined = -combined
    if sp.expand(combined - a.polynomial) != 0:
        html += line(sp.latex(combined, symbol_names={X: symbol}) + "=0")
    html += line(sp.latex(a.polynomial, symbol_names={X: symbol}) + "=0")
    def factor(value):
        return "(" + n(value) + ")" if value < 0 else n(value)

    html += line(
        "D=" + factor(c1) + "^2-4\\cdot" + factor(c2) + "\\cdot" + factor(c0) + "=" + n(disc)
    )
    minus = sp.simplify((-c1 - sp.sqrt(disc)) / (2 * c2))
    plus = sp.simplify((-c1 + sp.sqrt(disc)) / (2 * c2))
    denominator = "2\\cdot" + factor(c2)
    numerator = "-" + factor(c1)
    square_root = sp.sqrt(disc)
    def root_line(sign, result):
        raw = frac(numerator + sign + r"\sqrt{" + n(disc) + "}", denominator)
        evaluated = ""
        if square_root.is_Integer:
            evaluated = "=" + frac(n(-c1) + sign + n(square_root), n(2 * c2))
        return symbol + "&=" + raw + evaluated + "=" + n(result)
    html += line(
        r"\left[\begin{aligned}"
        + root_line("-", minus)
        + r"\\[6pt]" + root_line("+", plus)
        + r"\end{aligned}\right."
    )
    html += f"<p>Выберем корень, удовлетворяющий ограничениям условия и положительности {quantities}:</p>"
    return html + line(symbol + "=" + n(a.root))


def harmonic_note(a):
    q = a.question
    first, second = a.root - q.values["gap"], q.values["known"]
    html = "<p><b>Примечание.</b> Оба автомобиля проехали одинаковое расстояние за одно и то же время, значит, средние скорости их движения равны. Скорости второго автомобиля на половинах пути равны:</p>"
    html += line(
        n(a.root) + "-" + n(q.values["gap"]) + "=" + n(first) + r",\quad " + n(second)
    )
    if first != second:
        html += line(frac(n(first) + "+" + n(second), "2") + r"\ne " + n(a.root))
        html += "<p>Противоречия нет: на половину пути с меньшей скоростью затрачено больше времени. Поэтому среднюю скорость нельзя находить как среднее арифметическое. Пусть каждая половина пути равна z км. Время прохождения каждой половины и средняя скорость равны:</p>"
    else:
        html += "<p>В этом случае скорости на обеих половинах совпали. В общем случае равные пути проходят за разное время. Пусть каждая половина пути равна z км:</p>"
    html += line("t_1=" + frac("z", n(first)) + r",\quad t_2=" + frac("z", n(second)))
    html += line(
        r"v_{\mathrm{ср}}="
        + frac("2z", frac("z", n(first)) + "+" + frac("z", n(second)))
        + "="
        + frac("2\\cdot" + n(first) + r"\cdot" + n(second), n(first) + "+" + n(second))
        + "="
        + n(a.root)
    )
    return (
        html
        + "<p>Средняя скорость второго автомобиля действительно равна скорости первого.</p>"
    )


def delayed_point_proof(a):
    q, v = a.question, a.question.values
    distance = n(v["distance"])
    delay = n(q.durations["delay"].total)
    first, second = n(v["first"]), n(v["second"])
    html = "<p>Пусть автомобили встретятся на расстоянии S км от города А, тогда второй автомобиль пройдёт расстояние:</p>"
    def cell(expr):
        return '<td data-align="center" data-valign="middle"><span data-inline-latex="' + expr + '"></span></td>'
    html += '<table><tbody><tr><th data-align="center" data-cell-tone="source-header" data-valign="middle">Автомобиль</th><th data-align="center" data-cell-tone="source-header" data-valign="middle">S, км</th><th data-align="center" data-cell-tone="source-header" data-valign="middle">v, км/ч</th><th data-align="center" data-cell-tone="source-header" data-valign="middle">t, ч</th></tr>'
    html += '<tr><td data-align="center" data-valign="middle">Из А</td>' + cell('S') + cell(first) + cell(frac('S', first)) + '</tr>'
    html += '<tr><td data-align="center" data-valign="middle">Из В</td>' + cell(distance + '-S') + cell(second) + cell(frac(distance + '-S', second)) + '</tr></tbody></table>'
    html += (
        line(distance + "-S")
        + "<p>Второй автомобиль находился в пути на указанное время меньше первого:</p>"
    )
    html += line(frac("S", first) + "=" + frac(distance + "-S", second) + "+" + delay)
    html += line(
        second
        + "S="
        + first
        + r"\left("
        + distance
        + "-S+"
        + second
        + r"\cdot"
        + delay
        + r"\right)"
    )
    rhs = v["first"] * (v["distance"] + v["second"] * q.durations["delay"].total)
    html += line(n(v["first"] + v["second"]) + "S=" + n(rhs))
    return html + line("S=" + n(a.result))


def linear_proof(a):
    q, v = a.question, a.question.values
    distance = n(v["distance"])
    if q.kind == "meeting":
        first, second = n(v["first"]), n(v["second"])
        html = "<p>Пусть t ч — время движения автомобилей до встречи. Запишем скорости, время и пройденные расстояния:</p>"
        html += '<table><tbody><tr><th data-align="center" data-cell-tone="source-header" data-valign="middle">Автомобиль</th><th data-align="center" data-cell-tone="source-header" data-valign="middle">S, км</th><th data-align="center" data-cell-tone="source-header" data-valign="middle">v, км/ч</th><th data-align="center" data-cell-tone="source-header" data-valign="middle">t, ч</th></tr>'
        for label, speed in (("Первый", first), ("Второй", second)):
            html += f'<tr><td data-align="center" data-valign="middle">{label}</td><td data-align="center" data-valign="middle"><span data-inline-latex="{speed}t"></span></td><td data-align="center" data-valign="middle">{speed}</td><td data-align="center" data-valign="middle"><span data-inline-latex="t"></span></td></tr>'
        html += '</tbody></table><p>До встречи автомобили в сумме проедут всё расстояние между городами:</p>'
        return (
            html
            + line(first + "t+" + second + "t=" + distance)
            + line(n(v["first"] + v["second"]) + "t=" + distance)
            + line(
                "t=" + frac(distance, n(v["first"] + v["second"])) + "=" + n(a.result)
            )
        )
    delay = n(q.durations["delay"].total)
    point = n(v["point"])
    remaining = n(v["distance"] - v["point"])
    if q.kind == "meeting_point":
        html = "<p>Пусть v км/ч — скорость автомобиля из А. Запишем данные до встречи:</p>"
        html += '<table><tbody><tr><th data-align="center" data-cell-tone="source-header" data-valign="middle">Автомобиль</th><th data-align="center" data-cell-tone="source-header" data-valign="middle">S, км</th><th data-align="center" data-cell-tone="source-header" data-valign="middle">v, км/ч</th><th data-align="center" data-cell-tone="source-header" data-valign="middle">t, ч</th></tr>'
        html += f'<tr><td data-align="center" data-valign="middle">Из А</td><td data-align="center" data-valign="middle">{distance}−{point}</td><td data-align="center" data-valign="middle">v</td><td data-align="center" data-valign="middle">{delay}</td></tr>'
        html += f'<tr><td data-align="center" data-valign="middle">Из В</td><td data-align="center" data-valign="middle">{point}</td><td data-align="center" data-valign="middle"><span data-inline-latex="{frac(point, delay)}"></span></td><td data-align="center" data-valign="middle">{delay}</td></tr></tbody></table>'
        html += "<p>Автомобиль, выехавший из города А, преодолел расстояние:</p>"
        html += line(distance + "-" + point + "=" + remaining)
        return (
            html
            + "<p>Разделим пройденное расстояние на время до встречи:</p>"
            + line("v=" + frac(remaining, delay) + "=" + n(a.result))
        )
    html = "<p>Пусть v км/ч — скорость первого автомобиля. Запишем данные до встречи:</p>"
    header = '<th data-align="center" data-cell-tone="source-header" data-valign="middle">'
    def cell(expr):
        return '<td data-align="center" data-valign="middle"><span data-inline-latex="' + expr + '"></span></td>'
    html += '<table><tbody><tr>' + ''.join(header + label + '</th>' for label in ('Автомобиль', 'S, км', 'v, км/ч', 't, ч')) + '</tr>'
    html += '<tr><td data-align="center" data-valign="middle">Из А</td>' + cell(point) + cell('v') + cell(frac(point, 'v')) + '</tr>'
    html += '<tr><td data-align="center" data-valign="middle">Из В</td>' + cell(distance + '-' + point) + cell(n(v['second'])) + cell(frac(distance + '-' + point, n(v['second']))) + '</tr></tbody></table>'
    html += "<p>Второй автомобиль преодолел расстояние:</p>"
    html += line(distance + "-" + point + "=" + remaining)
    html += (
        "<p>Первый автомобиль находился в пути на указанное время больше второго:</p>"
    )
    total = q.durations["delay"].total + (v["distance"] - v["point"]) / v["second"]
    html += line(
        frac(point, "v")
        + "="
        + delay
        + "+"
        + frac(remaining, n(v["second"]))
        + "="
        + n(total)
    )
    return html + line("v=" + frac(point, n(total)) + "=" + n(a.result))


def proof(a):
    from .motion_extended_proof import PROOFS

    q = a.question
    if q.kind.startswith("water_"):
        from .water_proof import proof as water

        return water(a)
    if q.kind in PROOFS:
        return PROOFS[q.kind](a)
    html = conversions(q)
    if q.kind in {"meeting", "meeting_point", "delayed_point", "delayed_speed"}:
        return html + (
            delayed_point_proof(a) if q.kind == "delayed_point" else linear_proof(a)
        )
    if q.kind in {"half_gain", "half_loss", "half_loss_upper"}:
        setup, equation = half_setup(q)
    elif q.kind == "trip_time":
        setup, equation = trip_setup(q)
    else:
        setup, equation = speed_setup(q)
    html += setup
    domain = a.balance.domain
    html += line(q.symbol + ">" + n(domain.start))
    if q.kind == "half_loss_upper":
        html += line(q.symbol + "<" + n(domain.end))
    if q.kind == "half_loss":
        html += "<p>Учтём указанную нижнюю границу скорости и положительность скорости на первой половине пути.</p>"
    html += line(equation) + quadratic_steps(a)
    return html
