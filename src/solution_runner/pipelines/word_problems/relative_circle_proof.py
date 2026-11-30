"""The same relative displacement applied to laps and opposite starting points."""

from ..probability.common import line
from .math_common import fraction as frac
from .math_common import number as n
from .motion_chase_proof import section


def opposite_points(a):
    v = a.question.values
    hours = a.result / 60
    html = "<p>Пусть v км/ч — скорость первого мотоциклиста, тогда скорость второго равна:</p>"
    html += line("v+" + n(a.rate))
    header = '<th data-align="center" data-cell-tone="source-header" data-valign="middle">'
    def cell(expr):
        return '<td data-align="center" data-valign="middle"><span data-inline-latex="' + expr + '"></span></td>'
    html += '<p>Пусть до встречи прошло t часов. Запишем пройденные пути:</p><table><tbody><tr>' + ''.join(header + label + '</th>' for label in ('Мотоциклист', 'S, км', 'v, км/ч', 't, ч')) + '</tr>'
    html += '<tr><td data-align="center" data-valign="middle">Медленный</td>' + cell('vt') + cell('v') + cell('t') + '</tr>'
    html += '<tr><td data-align="center" data-valign="middle">Быстрый</td>' + cell('(v+' + n(a.rate) + ')t') + cell('v+' + n(a.rate)) + cell('t') + '</tr></tbody></table>'
    html += "<p>Чтобы поравняться в первый раз, более быстрый должен преодолеть начальное расстояние между ними, равное половине длины трассы. Пусть это произойдёт через t часов:</p>"
    html += line("d=" + frac(n(v["distance"]), "2") + "=" + n(a.displacement))
    html += line("(v+" + n(a.rate) + ")t-vt=" + n(a.displacement))
    html += line(n(a.rate) + "t=" + n(a.displacement))
    html += line("t=" + n(hours) + r"\,\mathrm{ч}=" + n(a.result) + r"\,\mathrm{мин}")
    other = "<p>Быстрый мотоциклист движется относительно медленного со скоростью, равной разности их скоростей. Разделим половину длины трассы на эту скорость:</p>"
    other += line(
        "t=" + frac(n(a.displacement), n(a.rate)) + "=" + n(hours) + r"\,\mathrm{ч}"
    )
    other += line("60\\cdot(" + n(hours) + ")=" + n(a.result) + r"\,\mathrm{мин}")
    return section(html, "Решение") + section(other, "Приведём другое решение")


def lap_speed(a):
    v = a.question.values
    hours = a.question.time.total_seconds / 3600
    html = "<p>Пусть скорость второго автомобиля равна v км/ч. Переведём указанное время в часы:</p>"
    conversion = frac(n(a.question.time.minutes), "60")
    if a.question.time.seconds:
        conversion += "+" + frac(n(a.question.time.seconds), "3600")
    html += line("t=" + conversion + "=" + n(hours))
    header = '<th data-align="center" data-cell-tone="source-header" data-valign="middle">'
    def cell(expr):
        return '<td data-align="center" data-valign="middle"><span data-inline-latex="' + expr + '"></span></td>'
    html += '<p>За это время каждый автомобиль прошёл путь:</p><table><tbody><tr>' + ''.join(header + label + '</th>' for label in ('Автомобиль', 'S, км', 'v, км/ч', 't, ч')) + '</tr>'
    html += '<tr><td data-align="center" data-valign="middle">Первый</td>' + cell(n(v['first']) + r'\cdot(' + n(hours) + ')') + cell(n(v['first'])) + cell(n(hours)) + '</tr>'
    html += '<tr><td data-align="center" data-valign="middle">Второй</td>' + cell('v\\cdot(' + n(hours) + ')') + cell('v') + cell(n(hours)) + '</tr></tbody></table>'
    html += "<p>Первый автомобиль прошёл за это время на один круг больше второго:</p>"
    html += line(
        n(v["first"])
        + r"\cdot("
        + n(hours)
        + ")=v\\cdot("
        + n(hours)
        + ")+"
        + n(v["distance"])
    )
    html += line(
        "v\\cdot(" + n(hours) + ")=" + n(v["first"] * hours) + "-" + n(v["distance"])
    )
    return html + line(
        "v="
        + n(v["first"])
        + "-"
        + frac(n(v["distance"]), n(hours))
        + "="
        + n(a.result)
    )


def lap_chase(a):
    v = a.question.values
    lag, catch, lap = (v[k] for k in ("lag_minutes", "catch_minutes", "lap_minutes"))
    ratio = (lag + catch) / catch
    bicycle = a.result - a.rate
    def time_in_hours(label, minutes):
        original = frac(n(minutes), "60")
        simplified = n(minutes / 60)
        expression = label + "=" + original
        if simplified != original:
            expression += "=" + simplified
        return line(expression + r"\,\text{ч}")
    html = "<p>К моменту первого обгона мотоциклист ехал с момента своего выезда указанное в условии время:</p>"
    html += line("t_{\\mathrm{м}}=" + n(catch) + r"\,\text{мин}")
    html += "<p>Велосипедист выехал раньше и ехал всё это время, поэтому до первого обгона он был в пути:</p>"
    html += line("t_{\\mathrm{в}}=" + n(lag) + "+" + n(catch) + "=" + n(lag + catch) + r"\,\text{мин}")
    html += "<p>Оба стартовали из одной точки и до первого обгона прошли одинаковый путь. При одинаковом пути скорость обратно пропорциональна времени: во сколько раз меньше время, во столько раз больше скорость.</p>"
    html += line(
        frac(r"v_{\mathrm{м}}", r"v_{\mathrm{в}}")
        + "=" + frac("S/t_{\\mathrm{м}}", "S/t_{\\mathrm{в}}")
        + "=" + frac(n(lag + catch), n(catch))
        + "=" + n(ratio)
    )
    html += "<p>Пусть x км/ч — скорость велосипедиста. Тогда скорость мотоциклиста равна:</p>"
    html += line(r"v_{\mathrm{м}}=" + n(ratio) + "x")
    html += "<p>Они движутся в одном направлении. За час мотоциклист сокращает расстояние до велосипедиста на разность их скоростей — это скорость сближения:</p>"
    html += line(r"u=v_{\mathrm{м}}-v_{\mathrm{в}}=" + n(ratio) + "x-x=(" + n(ratio) + "-1)x=" + n(ratio - 1) + "x")
    header = '<th data-align="center" data-cell-tone="source-header" data-valign="middle">'
    def cell(expr):
        return '<td data-align="center" data-valign="middle"><span data-inline-latex="' + expr + '"></span></td>'
    cyclist_time, moto_time = n((lag + catch) / 60), n(catch / 60)
    html += '<p>Переведём время каждого участника в часы и запишем данные до первого обгона в таблицу:</p>'
    html += time_in_hours(r"t_{\mathrm{в}}", lag + catch)
    html += time_in_hours(r"t_{\mathrm{м}}", catch)
    html += '<table><tbody><tr>' + ''.join(header + label + '</th>' for label in ('Участник', 'S, км', 'v, км/ч', 't, ч')) + '</tr>'
    html += '<tr><td data-align="center" data-valign="middle">Велосипедист</td>' + cell('x\\cdot' + cyclist_time) + cell('x') + cell(cyclist_time) + '</tr>'
    html += '<tr><td data-align="center" data-valign="middle">Мотоциклист</td>' + cell(n(ratio) + 'x\\cdot' + moto_time) + cell(n(ratio) + 'x') + cell(moto_time) + '</tr></tbody></table>'
    html += "<p>При первом обгоне участники находятся в одной точке. Чтобы догнать велосипедиста ещё раз, мотоциклист должен пройти относительно него ровно один круг — столько составляет разность их путей между обгонами.</p>"
    html += "<p>Переведём время между обгонами из минут в часы:</p>"
    html += time_in_hours("t", lap)
    html += "<p>За это время разность пройденных путей равна длине круга. Скорость сближения — это разность путей, делённая на время:</p>"
    html += line("u=" + frac("S_{\\mathrm{круга}}", "t"))
    t_hours = lap / 60
    html += line("u=" + frac(n(v["distance"]), n(t_hours)))
    if t_hours.q != 1:
        html += line("u=" + n(v["distance"]) + r"\cdot" + frac(n(t_hours.q), n(t_hours.p)))
    html += line("u=" + n(a.rate) + r"\,\text{км/ч}")
    html += "<p>Ранее мы выразили скорость сближения через x. Приравняем её найденному значению и найдём скорость велосипедиста:</p>"
    html += line("(" + n(ratio) + "-1)x=" + n(a.rate))
    html += line(n(ratio - 1) + "x=" + n(a.rate))
    html += line("x=" + frac(n(a.rate), n(ratio - 1)) + "=" + n(bicycle))
    html += "<p>Скорость мотоциклиста во столько раз больше скорости велосипедиста, сколько мы нашли в начале:</p>"
    return html + line(
        r"v_{\mathrm{м}}=" + n(ratio) + r"\cdot" + n(bicycle) + "=" + n(a.result)
    )


PROOFS = {
    "opposite_points": opposite_points,
    "lap_speed": lap_speed,
    "lap_chase": lap_chase,
    "lap_chase_source": lap_chase,
}
