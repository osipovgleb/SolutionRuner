"""Read the parent's trigonometric notation, figure placement and selection method."""

import re

import sympy as sp
from bs4 import BeautifulSoup

from ..word_problems.common import UnsupportedCondition
from .exam_trigonometric_compile import C, S, T, U


def parent_with_corrected_circle(parent_html):
    if "exam_trig_circle" not in parent_html:
        return parent_html
    from .exam_trigonometric_circle import KEY, SOURCES

    soup = BeautifulSoup(parent_html, "html.parser")
    for image in soup.select(f'img[data-asset-key="{KEY}"]'):
        center = image.parent
        if center.name != "center":
            continue
        figures = center.find_all("img", recursive=False)
        if len(figures) != 2:
            continue
        original = next(figure for figure in figures if figure is not image)
        if original.get("data-asset-key") == "image_1" and SOURCES.get(
            original.get("data-asset-id"), {}
        ).get("corrected_file"):
            original.decompose()
    return str(soup)


def parent_style(parent_html, *, formula=""):
    from .exam_trigonometric_log_style import style as log_style

    reviewed_log = log_style(parent_html, formula)
    if reviewed_log is not None:
        return reviewed_log
    soup = BeautifulSoup(parent_html, "html.parser")
    text = " ".join(soup.get_text(" ", strip=True).replace("\xad", "").lower().split())
    images = soup.find_all("img")
    selection_method = selection_style(soup, text, images)
    if selection_method is None or any(
        s in text for s in ("другое решение", "еще одно решение", "ещё одно решение")
    ):
        raise UnsupportedCondition("one reviewed interval selection method is required")
    from .exam_trigonometric_methods import preference

    function, _ = preference(parent_html)
    formulas = [
        "".join(n["data-inline-latex"].split())
        for n in soup.select("[data-inline-latex]")
    ]
    position, substitution = presentation(soup, selection_method, formulas, formula)
    return (
        {"sin": S, "cos": C, "tg": T, "ctg": U}[function],
        ("полный квадрат" in text),
        any(re.search(r"\(-\d+\)\^\{?k", f) for f in formulas),
        position,
        substitution,
        selection_method,
    )


def presentation(soup, selection_method, formulas, formula=""):
    from .exam_trigonometric_radical_style import paired_product

    images = soup.find_all("img")
    paired = (
        selection_method == "circle"
        and len(images) == 2
        and "две тригонометрические окружности"
        in soup.get_text(" ").replace("\xad", "").lower()
    )
    allowed_images = (
        (0, 1)
        if selection_method == "progressions"
        or (selection_method == "inequalities" and circle_note(soup))
        else (1,)
        if selection_method in ("circle", "number_line")
        else (0,)
    )
    if (
        len(images) not in allowed_images
        and not paired
        and not (selection_method == "circle" and paired_product(soup, formula))
    ):
        raise UnsupportedCondition(
            "the parent must identify its trigonometric function and one circle"
        )
    position = "none"
    if images:
        image = images[0]
        part = image.find_parent("li")
        position = (
            "outside"
            if part is None
            else "after-intro"
            if any(str(n).strip() for n in image.previous_siblings)
            else "before-intro"
        )
    if paired:
        position = "selection"
    if circle_note(soup) and images[0].find_parent("li") is not None:
        position = "after-steps"
    substitutions = [
        m
        for f in formulas
        for m in re.findall(
            r"(?:([ty])=(?:\\(?:sin|cos|tg|ctg)x|\\frac\{1\}\{\\(?:sin|cos|tg|ctg)x\})|\\(?:sin|cos|tg|ctg)x=([ty]))",
            f,
        )
    ]
    substitution = next((left or right for left, right in substitutions), None)
    return position, substitution


def circle_note(parent_html):
    soup = (
        BeautifulSoup(parent_html, "html.parser")
        if isinstance(parent_html, str)
        else parent_html
    )
    text = " ".join(soup.get_text(" ", strip=True).replace("\xad", "").lower().split())
    before, marker, after = text.partition("примечание")
    return bool(
        marker
        and len(soup.find_all("img")) == 1
        and re.search(r"двойн\w*\s+неравенств", before)
        and "окружност" in after
    )


def division(parent_html):
    text = (
        BeautifulSoup(parent_html, "html.parser")
        .get_text(" ", strip=True)
        .replace("\xad", "")
        .lower()
    )
    return "разделим обе части уравнения на" in text


def homogeneous_method(parent_html):
    text = " ".join(
        BeautifulSoup(parent_html, "html.parser")
        .get_text(" ", strip=True)
        .replace("\xad", "")
        .lower()
        .split()
    )
    return "однородн" in text or "относительно тангенса" in text


def cotangent_method(parent_html):
    formulas = [
        s["data-inline-latex"]
        for s in BeautifulSoup(parent_html, "html.parser").select("[data-inline-latex]")
    ]
    ratios = [
        name
        for formula in formulas
        for name in re.findall(
            r"\\(tg|ctg)(?:\d*)x&?=",
            re.sub(r"\\operatorname\{(tg|ctg)\}", r"\\\1", "".join(formula.split())),
        )
    ]
    return bool(ratios) and ratios[-1] == "ctg"


def zero_square_method(parent_html):
    formulas = [
        "".join(s["data-inline-latex"].split())
        for s in BeautifulSoup(parent_html, "html.parser").select("[data-inline-latex]")
    ]
    return any(
        re.search(r"\\(?:sin|cos)\^\{?2\}?x(?:\\cdot)?\([^()]*\)=0", f)
        for f in formulas
    )


def grouping_method(parent_html):
    formulas = [
        "".join(s["data-inline-latex"].split())
        for s in BeautifulSoup(parent_html, "html.parser").select("[data-inline-latex]")
    ]
    return any(
        re.search(r"\\(?:sin|cos|tg|ctg)\^\{?2\}?x\([^()]+\)[+-]", f) for f in formulas
    )


def selection_note(parent_html):
    text = (
        BeautifulSoup(parent_html, "html.parser")
        .get_text(" ")
        .replace("\xad", "")
        .lower()
    )
    return (
        "пункт" in text
        and "б)" in text
        and "двойных неравенств" in text
        and "примечание" in text
    )


def preference(parent_html):
    from .exam_trigonometric_sine_double import shifted_square_parent

    if shifted_square_parent(parent_html) is not None:
        return "sin", sp.Integer(2)
    formulas = [
        re.sub(
            r"\\operatorname\{(sin|cos|tg|ctg)\}",
            lambda m: "\\" + m[1],
            "".join(s["data-inline-latex"].split()),
        )
        for s in BeautifulSoup(parent_html, "html.parser").select("[data-inline-latex]")
    ]
    matches = []
    for formula in formulas:
        for match in re.finditer(
            r"(?P<wrapped>\()?\\(sin|cos|tg|ctg)(?:\^\{?(\d+)\}?)?(?:(\d*)(\\pi)?x|\\frac\{(\d*)x\}\{(\d+)\})(?(wrapped)\))&?=",
            formula,
        ):
            right = re.split(
                r"\\\\|\\(?:iff|Leftrightarrow|end|quad|implies)",
                formula[match.end() :],
                maxsplit=1,
            )[0]
            if not re.search(r"\\(?:sin|cos|tg)", right):
                function, power, multiple, pi_unit, numerator, denominator = (
                    match.groups()[1:]
                )
                scale = (
                    sp.Rational(numerator or 1, denominator)
                    if denominator
                    else sp.Rational(multiple or 1)
                )
                if pi_unit:
                    scale *= sp.pi
                matches.append((bool(power), function, scale))
    if not matches:
        from .exam_trigonometric_sum_product import compile_reciprocal

        if "Применим формулу суммы и разности синусов" in parent_html and any(
            compile_reciprocal(formula) is not None for formula in formulas
        ):
            return "sin", sp.S.One
        from .exam_trigonometric_radical_style import kind as radical_kind

        if radical_kind(parent_html):
            return "sin", sp.S.One
        from .exam_trigonometric_symmetric import style as combined_style

        if combined_style(parent_html)[2]:
            return "sin", sp.S.One
        from .exam_trigonometric_cosine_equality import reviewed as cosine_equality

        if cosine_equality(parent_html):
            return "cos", sp.S.One
        from .exam_trigonometric_sine_pair import reviewed as equal_sines

        if equal_sines(parent_html):
            return "sin", sp.S.One
        from .exam_trigonometric_sum_identities import style as sum_style

        if sum_style(parent_html) in ("constant_sum", "auxiliary_sine"):
            return "sin", sp.S.One
        raise UnsupportedCondition(
            "a trigonometric equation for the parent method is required"
        )
    _, function, multiple = min(
        enumerate(matches), key=lambda item: (item[1][0], item[0])
    )[1]
    return function, multiple


def _circle_selection(text, images):
    return (
        "окружност" in text
        or (len(images) == 1 and "на указанном промежутке лежат точки" in text)
        or (len(images) == 1 and "среди представленных корней отберём" in text)
        or (len(images) == 1 and "изображается жирной дугой" in text)
        or (len(images) == 1 and "удовлетворяют числа" in text)
        or (
            len(images) == 1
            and "условию" in text
            and "удовлетворяют только числа" in text
        )
        or (len(images) == 1 and "принадлежат корни" in text and "см." in text)
        or (len(images) == 1 and "отрезку" in text and "принадлежат корни" in text)
        or (len(images) == 1 and "получим точку" in text)
        or (
            len(images) == 1
            and "из решений, найденных в пункте а)" in text
            and "принадлежит" in text
        )
        or (
            len(images) == 1
            and "из первой серии" in text
            and "из второй" in text
            and "указанному промежутку" in text
        )
        or (
            len(images) == 1
            and "из найденных решений промежутку" in text
            and "принадлеж" in text
        )
    )


def _inequality_selection(soup, text, images):
    return (
        "решим неравенства" in text
        or "с помощью неравенств" in text
        or "решим эти неравенства" in text
        or "решив неравенство" in text
        or "методом неравенств" in text
        or "двойного неравенства" in text
        or "двойных неравенств" in text
        or "двойные неравенства" in text
        or "двойное неравенство" in text
        or (
            not images
            and "определим корни" in text
            and any(
                n.get("data-inline-latex", "").count(r"\le") >= 2
                for n in soup.select("[data-inline-latex]")
            )
        )
        or (
            not images
            and "найдем корни" in text.replace("ё", "е")
            and any(
                n.get("data-inline-latex", "").count(r"\le") >= 2
                for n in soup.select("[data-inline-latex]")
            )
        )
        or (
            not images
            and "отберем корни" in text
            and any(
                r"\le" in n.get("data-inline-latex", "")
                for n in soup.select("[data-inline-latex]")
            )
        )
    )


def _progression_selection(text, images):
    return (
        (not images and "лежат только два числа такого вида" in text)
        or "разность между соседними членами" in text
        or "разность между соседними корнями" in text
        or "расстояние между соседними членами" in text
        or (
            "длин" in text
            and (
                "серии" in text
                or "корней данного уравнения" in text
                or "задаваемых формулой" in text
            )
            and any(s in text for s in ("не более", "не больше"))
        )
    )


def selection_style(soup, text, images):
    from .exam_trigonometric_global_radical import reviewed as global_radical
    from .exam_trigonometric_neighbors import reviewed as neighbors

    if global_radical(str(soup)):
        return "global_domain"
    if circle_note(soup):
        return "inequalities"
    if _circle_selection(text, images):
        return "circle"
    if len(images) == 1 and ("числовой оси" in text or "числовой прямой" in text):
        return "number_line"
    if _inequality_selection(soup, text, images):
        return "inequalities"
    if _progression_selection(text, images):
        return "progressions"
    return "neighbors" if neighbors(str(soup)) else None
