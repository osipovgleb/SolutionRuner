from fractions import Fraction

import pytest

from solution_runner.pipelines.probability.coins import CoinCase
from solution_runner.pipelines.probability.coins import outcomes as coin_outcomes
from solution_runner.pipelines.probability.coins import parse as parse_coin
from solution_runner.pipelines.probability.coins import render as render_coin
from solution_runner.pipelines.probability.common import (
    count,
    probability,
    require_content,
    rounded,
)
from solution_runner.pipelines.probability.counting import solve as solve_counting
from solution_runner.pipelines.probability.dice import DiceCase
from solution_runner.pipelines.probability.dice import outcomes as dice_outcomes
from solution_runner.pipelines.probability.integer_outcomes import (
    solve as solve_integer,
)
from solution_runner.pipelines.probability.rates import solve as solve_rates


@pytest.mark.parametrize(
    ("value", "places", "expected"),
    [
        (Fraction(1, 200), 2, "0,01"),
        (Fraction(199, 200), 2, "1,00"),
        (Fraction(1, 270), 3, "0,004"),
        (Fraction(1, 60), 3, "0,017"),
    ],
)
def test_rounding_is_exact_school_half_up(value, places, expected):
    assert rounded(value, places) == expected


@pytest.mark.parametrize(
    ("token", "expected"),
    [("одного", 1), ("восемь", 8), ("двадцать одна", 21), ("21", 21)],
)
def test_audited_digit_and_word_counts(token, expected):
    assert count(token) == expected


@pytest.mark.parametrize("token", ["один два", "двадцать тридцать", "0 одна", "-1"])
def test_ambiguous_or_unsupported_word_counts_are_rejected(token):
    with pytest.raises(ValueError):
        count(token)


@pytest.mark.parametrize(("m", "n"), [(-1, 10), (11, 10), (0, 0)])
def test_invalid_probability_counts_fail_closed(m, n):
    with pytest.raises(ValueError):
        probability(m, n)


@pytest.mark.parametrize(
    "event,answer",
    [
        ("купленная сумка окажется качественной", "0,92"),
        ("выбранная в~магазине сумка окажется с дефектами", "0,08"),
    ],
)
def test_bag_quality_counts_use_the_event_asked_for(event, answer):
    condition = (
        "Фабрика выпускает сумки. В среднем на 92 качественных сумки приходится "
        "8 сумок, имеющих скрытые дефекты. Найдите вероятность того, что " + event + "."
    )
    actual, _ = solve_counting(condition)
    assert actual == answer


def test_equal_group_complement_uses_free_places_outside_the_first_group():
    condition = (
        "В классе 21 шестиклассник, среди них два друга — Митя и Петя. "
        "Класс случайным образом делят на три группы, по 7 человек в каждой. "
        "Найдите вероятность того, что Митя и Петя окажутся в разных группах."
    )
    assert solve_counting(condition)[0] == "0,7"
    with pytest.raises(ValueError, match="size"):
        solve_counting(condition.replace("по 7", "по 6"))


def test_at_least_two_equal_suffix_digits_includes_three_equal_digits():
    condition = (
        "Рассмотрим случайный телефонный номер. Какова вероятность того, что "
        "среди трех последних цифр этого номера хотя бы две цифры одинаковы?"
    )
    assert solve_counting(condition)[0] == "0,28"


@pytest.mark.parametrize(
    ("m", "n", "decimal_fraction"),
    [
        (42, 48, r"\frac{875}{1000}"),
        (57, 60, r"\frac{95}{100}"),
        (36, 45, r"\frac{8}{10}"),
    ],
)
def test_combined_probability_shows_decimal_denominator(m, n, decimal_fraction):
    _, html = probability(m, n, combine_steps=True)
    assert decimal_fraction in html


def test_rounded_probability_does_not_claim_exact_decimal_equivalence():
    _, html = probability(1, 3, 2, combine_steps=True)
    assert r"\frac{33}{100}" not in html
    assert r"\approx" in html


def test_two_dice_use_ordered_pairs_and_the_correct_sum_distribution():
    counts = [
        len(dice_outcomes(DiceCase(2, "sum", total))[1]) for total in range(2, 13)
    ]
    assert counts == [1, 2, 3, 4, 5, 6, 5, 4, 3, 2, 1]
    assert len(dice_outcomes(DiceCase(2, "sum", 1))[1]) == 0


def test_conditional_dice_counts_are_restricted_to_the_conditioning_event():
    domain, favorable = dice_outcomes(DiceCase(3, "contains", 3, conditional_sum=6))
    assert len(domain) == 10
    assert len(favorable) == 6
    assert all(sum(row) == 6 for row in domain)
    with pytest.raises(ValueError):
        dice_outcomes(DiceCase(3, "contains", 3, conditional_sum=1))


@pytest.mark.parametrize(
    ("kind", "k", "side", "expected"),
    [
        ("exact", 2, 1, 3),
        ("at-least", 2, 0, 4),
        ("at-most", 1, 1, 4),
        ("majority", 0, 0, 4),
    ],
)
def test_coin_counting_handles_both_sides_and_inequality_events(
    kind, k, side, expected
):
    assert len(coin_outcomes(CoinCase(3, kind, k, side))[1]) == expected


def test_a_fixed_coin_sequence_is_not_multiplied_by_a_binomial_coefficient():
    case = CoinCase(3, "sequence", 0, sequence=(1, 0, 0))
    answer, html = render_coin(case, "<p>Формула Бернулли</p>")
    assert answer == "0,125"
    assert "C_{3}^{1}" not in html
    assert "порядок фиксирован" in html


def test_contradictory_coin_sequence_description_fails_closed():
    with pytest.raises(ValueError):
        parse_coin(
            "В случайном эксперименте симметричную монету бросают дважды. Найдите вероятность того, что наступит исход ОР (оба раза выпадет решка)."
        )


def test_total_and_quality_subtotal_have_different_denominators():
    total = "Фабрика выпускает сумки. В среднем 8 сумок из 100 имеют скрытые дефекты. Найдите вероятность того, что купленная сумка окажется без дефектов."
    parts = "Фабрика выпускает сумки. В среднем на 100 качественных сумок приходится восемь сумок со скрытыми дефектами. Найдите вероятность того, что купленная сумка окажется качественной. Результат округлите до сотых."
    assert solve_counting(total)[0] == "0,92"
    assert solve_counting(parts)[0] == "0,93"


def test_clock_wraps_forward_across_twelve_and_rejects_an_ambiguous_full_turn():
    prefix = "Механические часы с двенадцатичасовым циферблатом в какой-то момент сломались и перестали идти. Найдите вероятность того, что часовая стрелка остановилась, достигнув отметки "
    assert solve_integer(prefix + "10, но не дойдя до отметки 1.")[0] == "0,25"
    with pytest.raises(ValueError):
        solve_integer(prefix + "4, но не дойдя до отметки 4.")


def test_frequency_difference_is_an_absolute_difference():
    text = "Вероятность того, что новый ноутбук в течение года поступит в гарантийный ремонт, равна 0,091. В некотором городе из 1000 проданных ноутбуков в течение года в гарантийную мастерскую поступило 80 штук. На сколько отличается частота события «гарантийный ремонт» от его вероятности в этом городе?"
    assert solve_rates(text)[0] == "0,011"


@pytest.mark.parametrize(
    "html",
    [
        '<p style="display:none">не</p>',
        '<p><b class="hidden">не</b></p>',
        '<p><img src="/asset"/></p>',
    ],
)
def test_unknown_markup_is_not_silently_discarded(html):
    context = {
        "normalized_content": {
            "format": "teacherhelper-normalized",
            "schema_version": 3,
            "assets": [],
            "sections": [{"key": "condition", "html": html}],
        }
    }
    with pytest.raises(ValueError):
        require_content(context)


def test_last_helicopter_flight_counts_only_occupied_places():
    prefix = "В группе туристов 14 человек. Их вертолетом в несколько приемов забрасывают в труднодоступный район по 6 человек за рейс. Порядок, в котором вертолет перевозит туристов, случаен. Найдите вероятность того, что турист А. полетит "
    from solution_runner.pipelines.probability.selection_counts import parse

    assert parse(prefix + "последним рейсом вертолета.")[:2] == (14, 2)
    with pytest.raises(ValueError):
        parse(prefix + "четвертым рейсом вертолета.")


@pytest.mark.parametrize(
    ("key", "old", "new"),
    [
        ("320170", "1, 1, 1, 1", "1, 1, 1, 2"),
        ("672740", "100 шариков", "101 шариков"),
        ("285928", "из Парагвая.", "из Китая."),
        ("285925", "26 бадминтонистов", "25 бадминтонистов"),
        ("285922", "75 докладов", "76 докладов"),
        ("500037", "по восьми игровым", "по семи игровым"),
    ],
)
def test_inconsistent_counts_and_unknown_requested_categories_fail_closed(
    key, old, new
):
    import json
    from pathlib import Path

    from solution_runner.pipelines.probability.common import normalize

    data = json.loads((Path(__file__).parent / "fixtures/category_4.json").read_text())
    case = next(c for c in data["cases"] if c["task"] == key)
    text = normalize(require_content(case["context"])[-1])
    assert old in text
    with pytest.raises(ValueError):
        solve_counting(new.join(text.rsplit(old, 1)))


@pytest.mark.parametrize("n", range(3, 9))
@pytest.mark.parametrize(
    "event",
    [
        "девочки будут сидеть рядом",
        "девочки не будут сидеть рядом",
        "между девочками будет сидеть один мальчик",
    ],
)
def test_circular_seating_agrees_with_independent_pairs_of_chairs(n, event):
    from itertools import combinations

    from solution_runner.pipelines.probability.circular_counts import parse

    text = f"За круглый стол на {n} стульев в случайном порядке рассаживаются {n - 2} мальчиков и 2 девочки. Найдите вероятность того, что {event}."
    total, favorable, _, _ = parse(text)
    pairs = list(combinations(range(n), 2))

    def suitable(pair):
        a, b = pair
        adjacent = (b - a) in (1, n - 1)
        if event.startswith("между"):
            return (b - a) in (2, n - 2)
        return not adjacent if "не будут" in event else adjacent

    assert Fraction(favorable, total) == Fraction(sum(map(suitable, pairs)), len(pairs))


@pytest.mark.parametrize(("n", "groups"), [(6, 2), (6, 3), (8, 2), (8, 4), (9, 3)])
def test_friends_same_group_probability_agrees_with_all_group_memberships(n, groups):
    from itertools import combinations

    from solution_runner.pipelines.probability.arrangement_counts import parse

    size = n // groups
    text = f"В классе {n} учащихся, среди них два друга — Андрей и Сергей. Класс случайным образом разбивают на {groups} равные группы. Найдите вероятность того, что Андрей и Сергей окажутся в одной группе."
    total, favorable, html, _ = parse(text)
    companions = list(combinations(range(1, n), size - 1))
    assert Fraction(favorable, total) == Fraction(
        sum(1 in row for row in companions), len(companions)
    )
    assert all(f"Способ {i}." in html for i in range(1, 6))


def test_festival_orders_use_distinct_labels_even_for_equal_country_initials():
    from solution_runner.pipelines.probability.arrangement_counts import parse

    text = "На рок-фестивале выступают группы — по одной от каждой из заявленных стран. Порядок выступления определяется жребием. Какова вероятность того, что группа из Китая будет выступать после группы из Канады и после группы из Англии?"
    total, favorable, html, _ = parse(text)
    assert (total, favorable) == (6, 2)
    assert "1 — группа из Китая" in html and "2 — группа из Канады" in html
    with pytest.raises(ValueError):
        parse(text.replace("из Канады", "из Китая"))


def test_ticket_topic_must_match_the_requested_event_after_wording_variants():
    text = (
        'В сборнике билетов по химии всего 40 билетов, в 20 из них встречается вопрос теме "Соли". '
        "Найдите вероятность того, что в случайно выбранном на экзамене билете школьнику "
        'достанется вопрос по теме "Соли".'
    )
    assert solve_counting(text)[0] == "0,5"
    with pytest.raises(ValueError):
        solve_counting(
            text.replace(
                'достанется вопрос по теме "Соли"',
                'достанется вопрос по теме "Кислоты"',
            )
        )


@pytest.mark.parametrize(
    "target, expected", [("второй", "0,22"), ("первый", "0,34"), ("последний", "0,22")]
)
def test_conference_all_remaining_days_share_the_remainder(target, expected):
    text = (
        "Научная конференция проводится в 4 дня. Всего запланировано 50 докладов — "
        "в первый день 17 докладов, остальные распределены поровну. "
        "Порядок докладов определяется жеребьевкой. Какова вероятность, что доклад "
        f"профессора М. окажется запланированным на {target} день конференции?"
    )
    assert solve_counting(text)[0] == expected
    with pytest.raises(ValueError):
        solve_counting(text.replace("50 докладов", "51 докладов"))


def test_solution_readback_escaping_does_not_trigger_an_identical_rewrite():
    from bs4 import BeautifulSoup

    from solution_runner.pipelines.probability.common import finish

    html = '<center><span data-inline-latex="f&#x27;(x)=1"></span></center>'
    solution = {"key": "solution", "html": str(BeautifulSoup(html, "html.parser"))}
    answer = {"key": "answer", "html": "<p>1</p>"}
    assert (
        finish(
            {"html": "<p>Condition</p>"}, answer, solution, "1", html
        ).transformations
        == ()
    )
    changed = finish(
        {"html": "<p>Condition</p>"}, answer, solution, "1", html.replace("=1", "=2")
    )
    assert len(changed.transformations) == 1


def test_clock_stopped_wording_keeps_the_forward_arc_across_twelve():
    condition = (
        "Механические часы с двенадцатичасовым циферблатом в какой-то момент "
        "сломались и перестали ходить. Найдите вероятность того, что часовая "
        "стрелка застыла, достигнув отметки 10, но не дойдя до отметки 1 час."
    )
    answer, proof = solve_integer(condition)
    assert answer == "0,25"
    assert "(12-10)+1=3" in proof


def test_track_and_field_draw_uses_only_the_requested_country():
    condition = (
        "В соревнованиях по лёгкой атлетике участвуют 6 спортсменов из Финляндии, "
        "7 спортсменов из Дании, 9 спортсменов из Словении и 8 — из Норвегии. "
        "Порядок, в котором выступают спортсмены, определяется жребием. "
        "Найдите вероятность того, что спортсмен, который выступает последним, "
        "окажется из Словении."
    )
    assert solve_counting(condition)[0] == "0,3"


def test_coin_sequence_checks_the_grouped_ordinals_against_the_letters():
    prefix = "В случайном эксперименте симметричную монету бросают трижды. Найдите вероятность того, что наступит исход "
    explanation = "(в первый и третий разы выпадает решка, во второй — орел)."
    assert parse_coin(prefix + "РОР " + explanation).sequence == (0, 1, 0)
    with pytest.raises(ValueError, match="conflicts"):
        parse_coin(prefix + "ОРР " + explanation)


def test_coin_events_accept_no_heads_and_the_same_side_twice():
    prefix = "В случайном эксперименте симметричную монету бросают дважды. Найдите вероятность того, что "
    assert coin_outcomes(parse_coin(prefix + "орел не выпадет ни разу."))[1] == [(0, 0)]
    assert coin_outcomes(
        parse_coin(prefix + "оба раза монетка упадет одной и той же стороной.")
    )[1] == [(1, 1), (0, 0)]


def test_dice_sum_wording_and_quoted_outcome_count():
    from solution_runner.pipelines.probability.dice import parse, render

    text = "В случайном эксперименте бросают две игральные кости. Найдите вероятность того, что сумма выпавших очков равна 5. Результат округлите до сотых."
    assert render(parse(text))[0] == "0,11"
    text = "Игральный кубик бросают дважды. Сколько элементарных исходов опыта благоприятствуют событию А = «сумма очков равна 9»?"
    assert render(parse(text))[0] == "4"


def test_contest_schedule_accepts_the_short_source_wording():
    text = (
        "Конкурс исполнителей проводится в 3 дня. Всего заявлено 60 выступлений − по одному от каждой страны. "
        "В первый день 36 выступлений, остальные распределены поровну между оставшимися днями. "
        "Порядок выступлений определяется жеребьевкой. Каковы вероятность того, что выступление "
        "представителя России состоится в третий день конкурса?"
    )
    assert solve_counting(text)[0] == "0,2"


def test_chess_pairing_excludes_the_named_player_and_requires_an_even_field():
    text = (
        "Перед началом турнира по шахматам участников случайным образом разбивают на пары с помощью жребия. "
        "Всего зарегистрировано 26 шахматистов, среди которых 18 спортсменов из Санкт-Петербурга, "
        "в том числе и Алексей Журавлёв. Найдите вероятность, что Алексей Журавлёв будет играть "
        "с шахматистом из Санкт-Петербурга."
    )
    assert solve_counting(text)[0] == "0,68"
    with pytest.raises(ValueError, match="even positive population"):
        solve_counting(text.replace("26 шахматистов", "25 шахматистов"))


def test_task_count_complement_includes_the_stated_boundary():
    text = (
        "Вероятность того, что на тестировании по истории учащийся Т. верно решит больше 8 задач, равна 0,76. "
        "Найдите вероятность того, что Т. верно решит ровно 8 задач или меньше."
    )
    answer, proof = solve_rates(text)
    assert answer == "0,24"
    assert r"P(X\le 8)=1-P(X&gt;8)" in proof


def test_nested_tail_counts_may_be_spelled_out():
    text = (
        "Вероятность того, что на тестировании по математике учащийся А. верно решит больше четырёх задач, равна 0,73. "
        "Вероятность того, что А. верно решит больше трёх задач, равна 0,86. "
        "Найдите вероятность того, что А. верно решит ровно 4 задачи."
    )
    assert solve_rates(text)[0] == "0,13"


def test_tourist_can_be_selected_to_shop_without_a_store_in_the_first_sentence():
    text = (
        "В группе туристов 8 человек. С помощью жребия они выбирают двух человек, которые должны идти в село за продуктами. "
        "Какова вероятность того, что турист Б., входящий в состав группы, пойдёт в магазин?"
    )
    assert solve_counting(text)[0] == "0,25"


def test_thirtieth_diver_draw_has_the_same_probability_as_other_positions():
    text = (
        "На чемпионате по прыжкам в воду выступают 50 спортсменов, среди них 4 прыгуна из Украины "
        "и 6 прыгунов из Канады. Порядок выступлений определяется жеребьевкой. Найдите вероятность "
        "того, что тридцатым будет выступать прыгун из Канады."
    )
    assert solve_counting(text)[0] == "0,12"


@pytest.mark.parametrize(
    ("question", "expected"),
    [
        (
            "На клавиатуре телефона 10 цифр, от 0 до 9. Какова вероятность того, что случайно нажатая цифра будет меньше 4?",
            "0,4",
        ),
        (
            "На клавиатуре телефона 10 цифр, от 0 до 9. Какова вероятность того, что случайно нажатая цифра будет чётной и больше 3?",
            "0,3",
        ),
        (
            "Какова вероятность того, что случайно выбранное натуральное число от 16 до 43 делится на 4?",
            "0,25",
        ),
        (
            "Из множества натуральных чисел от 87 до 98 наудачу выбирают одно число. Какова вероятность того, что оно делится на 2? Какова вероятность того, что случайно выбранное натуральное число от 87 до 98 делится на 2?",
            "0,5",
        ),
        (
            "Рома, Миша, Петя, Инна и Жанна бросили жребий — кому начинать игру. Найдите вероятность того, что начинать игру должна будет девочка.",
            "0,4",
        ),
        (
            "Вика, Рита, Ульяна и Боря бросили жребий — кому начинать игру. Найдите вероятность того, что начинать игру должен будет мальчик.",
            "0,25",
        ),
    ],
)
def test_complete_uniform_outcome_variants(question, expected):
    solver = solve_counting if "бросили жребий" in question else solve_integer
    assert solver(question)[0] == expected


def test_counting_keeps_nonterminating_probability_exact():
    question = (
        "На олимпиаде по русскому языку 450 участников разместили в трёх аудиториях. "
        "В первых двух удалось разместить по 120 человек, оставшихся перевели в запасную аудиторию в другом корпусе. "
        "Найдите вероятность того, что случайно выбранный участник писал олимпиаду в запасной аудитории."
    )
    answer, proof = solve_counting(question)
    assert answer == r"\frac{7}{15}"
    assert r"\frac{210}{450}=\frac{7}{15}" in proof
