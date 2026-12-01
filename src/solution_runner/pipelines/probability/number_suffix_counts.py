"""Count equal and distinct digits in reviewed number-suffix questions."""

import re
from math import prod

from .common import line

_SUFFIX = re.compile(
    r"Какова вероятность того, что последние (?P<length>две|три) цифры "
    r"(?:случайного телефонного номера|номера случайно выбранного паспорта) "
    r"(?P<relation>различны|не одинаковы|одинаковы)\?"
)
_THREE = re.compile(
    r"Рассмотрим случайный телефонный номер\. Какова вероятность того, что среди трех "
    r"последних цифр этого номера (?P<relation>не окажется одинаковых|хотя бы две цифры одинаковы)\?"
)
_THREE_EQUAL = "Какова вероятность того, что в случайном телефонном номере три последние цифры одинаковы?"
_TWO_NUMBERS_EQUAL = {
    "Какова вероятность того два случайных телефонных номера оканчиваются одной и той же цифрой?",
    "Какова вероятность того, что номера двух случайно выбранных паспортов оканчиваются одной и той же цифрой?",
}
_TWO_NUMBERS_DIFFER = {
    "Рассмотрим два случайных паспорта. Какова вероятность того, что последняя цифра в номере первого паспорта отличается от последней цифры в номере второго паспорта?",
    "Рассмотрим два случайных телефонных номера. Какова вероятность того, что последняя цифра в первом номере отличается от последней цифры во втором номере?",
}


def parse(text):
    if match := _SUFFIX.fullmatch(text):
        length = 2 if match["length"] == "две" else 3
        kind = "equal" if match["relation"] == "одинаковы" else "distinct"
    elif match := _THREE.fullmatch(text):
        length = 3
        kind = (
            "distinct" if match["relation"] == "не окажется одинаковых" else "repeat"
        )
    elif text == _THREE_EQUAL:
        length, kind = 3, "equal"
    elif text in _TWO_NUMBERS_EQUAL | _TWO_NUMBERS_DIFFER:
        length, kind = 2, "equal" if text in _TWO_NUMBERS_EQUAL else "distinct"
    else:
        return None

    total = 10**length
    choices = tuple(range(10, 10 - length, -1))
    distinct = prod(choices)
    html = (
        "<p>Считаем все варианты указанных цифр равновозможными. "
        "На каждой позиции возможны цифры от 0 до 9:</p>"
        + line(rf"N_{{\mathrm{{общ}}}}=10^{length}={total}")
    )
    if kind == "equal":
        html += "<p>Первую цифру можно выбрать десятью способами. Остальные цифры должны с ней совпадать:</p>"
        return total, 10, html + line(r"N_{\mathrm{благ}}=10"), "P"
    html += "<p>Посчитаем варианты с различными цифрами. На каждой следующей позиции исключаем уже использованные цифры:</p>"
    html += line(r"N_{\mathrm{разл}}=" + r"\cdot".join(map(str, choices)) + f"={distinct}")
    if kind == "distinct":
        return total, distinct, html, "P"
    html += "<p>Вычтем варианты с различными цифрами из всех вариантов:</p>"
    return total, total - distinct, html + line(
        rf"N_{{\mathrm{{благ}}}}={total}-{distinct}={total - distinct}"
    ), "P"
