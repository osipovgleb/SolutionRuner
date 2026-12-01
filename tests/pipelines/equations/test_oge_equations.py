from html import unescape

import pytest
from bs4 import BeautifulSoup

from solution_runner.pipelines.equations.oge_equations import build_context_repair_plan


def context(condition, answer):
    return {
        "normalized_content": {
            "format": "teacherhelper-normalized",
            "schema_version": 3,
            "sections": [
                {"key": "condition", "html": condition},
                {"key": "answer", "html": f"<p>{answer}</p>"},
            ],
        }
    }


@pytest.mark.parametrize(
    ("condition", "answer", "step"),
    [
        (
            r'<p>Решите уравнение <span data-inline-latex="2-3(2x+2)=5-4x"></span>.</p>',
            "-4,5",
            r"2 x",
        ),
        ("<p>Решите уравнение −2(5 − 3<i>x</i>) = 7<i>x</i> + 3.</p>", "-13", r"x=-13"),
        (
            r'<p>Решите уравнение <span data-inline-latex="\frac{x^2-1}{x-1}=2"></span>. Если уравнение имеет более одного корня, в ответ запишите больший из корней.</p>',
            "1",
            None,
        ),
        (
            r'<p>Решите уравнение <span data-inline-latex="x^{2}+3x=4"></span>.</p><i>Если корней несколько, запишите их в ответ без пробелов в порядке возрастания.</i>',
            "-41",
            r"=-4\\x&=",
        ),
        (
            r'<p>Решите уравнение <span data-inline-latex="2x^{2}-3x+1=0"></span>. Если уравнение имеет более одного корня, в ответ запишите меньший из корней.</p>',
            "0,5",
            r"\frac{1}{2}",
        ),
    ],
)
def test_equation_answers(condition, answer, step):
    if step is None:
        with pytest.raises(ValueError, match="допустимых корней"):
            build_context_repair_plan(context(condition, answer))
        return
    plan = build_context_repair_plan(context(condition, answer))
    assert plan.answer == answer
    assert step in unescape(plan.solution_html)
    assert [change["transformation_target_id"] for change in plan.transformations] == [
        "section:solution"
    ]


def test_conflicting_source_answer_blocks_write():
    with pytest.raises(ValueError, match="Ответ каталога"):
        build_context_repair_plan(context("<p>Решите уравнение 2x=6.</p>", "2"))


def test_linear_solution_keeps_the_equivalent_steps_in_order():
    plan = build_context_repair_plan(
        context("<p>Решите уравнение 2+3x=-7x-5.</p>", "-0,7")
    )
    assert "Последовательно получаем" not in plan.solution_html
    assert "<center>" in plan.solution_html
    assert r"2+3x=-7x-5\iff 3 x+7 x=-5-2\iff 10 x=-7" in plan.solution_html
    assert r"\iff x=-\frac{7}{10}=-0{,}7" in plan.solution_html


def test_reviewed_source_answer_can_be_repaired():
    source = context(
        r'<p>Решите уравнение <span data-inline-latex="5x^{2}-9x+4=0"></span>. Если уравнение имеет более одного корня, в ответ запишите меньший из корней.</p>',
        "1",
    )
    source["problem_id"] = "7c595e1b-1564-4a12-a452-e646b3e6e78e"
    plan = build_context_repair_plan(source)
    assert plan.answer == "0,8"
    assert plan.transformations[-1]["transformation_target_id"] == "section:answer"
    assert "0,8" in plan.transformations[-1]["value"]["html"]


def test_negative_parentheses_stay_linear():
    plan = build_context_repair_plan(
        context("<p>Решите уравнение x+3+2(x+3)=-(3-x)+4.</p>", "-4")
    )
    assert r"x=-4" in plan.solution_html


@pytest.mark.parametrize(
    ("formula", "answer", "roots", "parent"),
    [
        (
            "x^2-5x=0",
            "0;5",
            r"x&=\frac{5-\sqrt{25}}{2}=\frac{5-5}{2}=\frac{0}{2}=0\\x&=\frac{5+\sqrt{25}}{2}=\frac{5+5}{2}=\frac{10}{2}=5",
            "",
        ),
        ("(3x-6)^2(x-6)=(3x-6)(x-6)^2", "0;2;6", r"x&=0\\x&=2\\x&=6", ""),
        (
            "2x^2-3x+1=0",
            "0,5;1",
            r"x&=\frac{3-\sqrt{1}}{4}=\frac{3-1}{4}=\frac{2}{4}=\frac{1}{2}=\frac{5}{10}=0{,}5\\x&=\frac{3+\sqrt{1}}{4}=\frac{3+1}{4}=\frac{4}{4}=1",
            "Используем формулу корней",
        ),
    ],
)
def test_formulas_are_centered_and_roots_are_alternatives(
    formula, answer, roots, parent
):
    plan = build_context_repair_plan(
        context(f"<p>Решите уравнение {formula}.</p>", answer),
        parent_solution_html=parent,
    )
    formulas = BeautifulSoup(plan.solution_html, "html.parser").select(
        "[data-inline-latex]"
    )
    assert all(formula.find_parent("center") for formula in formulas)
    assert all("x_" not in formula["data-inline-latex"] for formula in formulas)
    assert (
        sum(r"\left[\begin{aligned}" in f["data-inline-latex"] for f in formulas) == 1
    )
    assert formulas[-1]["data-inline-latex"] == (
        r"\left[\begin{aligned}" + roots + r"\end{aligned}\right."
    )


@pytest.mark.parametrize(
    ("formula", "answer", "steps"),
    [
        (
            "-15x=9",
            "-0,6",
            r"-\frac{9}{15}=-\frac{3}{5}=-\frac{6}{10}=-0{,}6",
        ),
        (
            "12x=9",
            "0,75",
            r"\frac{9}{12}=\frac{3}{4}=\frac{75}{100}=0{,}75",
        ),
        (
            "8x=1",
            "0,125",
            r"\frac{1}{8}=\frac{125}{1000}=0{,}125",
        ),
        ("10x=8", "0,8", r"\frac{8}{10}=0{,}8"),
        ("6x=2", r"\frac{1}{3}", r"\frac{2}{6}=\frac{1}{3}"),
    ],
)
def test_division_shows_reduction_and_decimal_conversion(formula, answer, steps):
    plan = build_context_repair_plan(
        context(f"<p>Решите уравнение {formula}.</p>", answer)
    )
    assert "x=" + steps in plan.solution_html


def test_expands_parentheses_before_collecting_like_terms():
    plan = build_context_repair_plan(
        context("<p>Решите уравнение 3(x+8)-2(x-8)=8.</p>", "-32")
    )
    formula = BeautifulSoup(plan.solution_html, "html.parser")
    chain = " ".join(
        span["data-inline-latex"] for span in formula.select("[data-inline-latex]")
    )
    assert chain.index("3x+24-2x+16=8") < chain.index("x + 40=8")


def test_replaces_image_description_with_the_equation():
    original = context(
        "<p>Решите уравнение [Описание изображения 1: На изображении одна строка с уравнением: 2(x−5)=x+5. Это уравнение.]</p>",
        "15",
    )
    plan = build_context_repair_plan(original)
    assert (
        plan.condition_html
        == '<p>Решите уравнение <span data-inline-latex="2(x-5)=x+5"></span>.</p>'
    )
    assert plan.transformations[0]["transformation_target_id"] == "section:condition"
    assert plan.answer == "15"


def test_adds_missing_root_instruction_and_matches_oge_answer_format():
    original = context(
        '<p>Решите уравнение <span data-inline-latex="x^2-5x=0"></span>.</p>',
        "0;5",
    )
    plan = build_context_repair_plan(original)
    assert "Если корней несколько" in plan.condition_html
    assert "без пробелов и других разделительных знаков" in plan.condition_html
    assert plan.answer == "05"
    again = build_context_repair_plan(context(plan.condition_html, "05"))
    assert again.condition_html == plan.condition_html
    assert again.answer == "05"


def test_quadratic_uses_the_discriminant_even_if_parent_uses_vieta():
    plan = build_context_repair_plan(
        context(
            '<p>Решите уравнение <span data-inline-latex="x^{2}+3x=4"></span>.</p>',
            "-4;1",
        ),
        parent_solution_html="<p>По теореме Виета.</p>",
    )
    assert "Виета" not in plan.solution_html
    assert r"D=b^2-4ac=3^{2}-4\cdot1\cdot(-4)=9+16=25" in plan.solution_html
    assert r"\sqrt{25}" in plan.solution_html


def test_migrates_published_separator_instruction_and_answer_together():
    plan = build_context_repair_plan(
        context(
            '<p>Решите уравнение <span data-inline-latex="7x^{2}-20x+19=-3x^{2}-x+10"></span>.</p>'
            "<p>Если корней несколько, запишите их в порядке возрастания через точку с запятой.</p>",
            "0,9;1",
        )
    )
    assert "без пробелов и других разделительных знаков" in plan.condition_html
    assert "через точку с запятой" not in plan.condition_html
    assert plan.answer == "0,91"
    assert plan.transformations[-1]["transformation_target_id"] == "section:answer"


def test_negative_quadratic_numerator_is_evaluated_before_moving_the_sign():
    plan = build_context_repair_plan(
        context("<p>Решите уравнение 4x^2+8x-21=0.</p>", "-3,51,5")
    )
    assert (
        r"\frac{-8-\sqrt{400}}{8}=\frac{-8-20}{8}=-\frac{28}{8}" in plan.solution_html
    )
    assert r"\frac{-8+\sqrt{400}}{8}=\frac{-8+20}{8}=\frac{12}{8}" in plan.solution_html
