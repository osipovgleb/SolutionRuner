from solution_runner.pipelines.core.group_profiles import all_group_profiles
from solution_runner.pipelines.equations.numeric_rational_expression import (
    build_context_repair_plan,
    build_decimal_sum_difference_plan,
)


def _context(formula: str) -> dict:
    return {
        "normalized_content": {
            "format": "teacherhelper-normalized",
            "schema_version": 3,
            "assets": [],
            "sections": [
                {
                    "key": "condition",
                    "title": "Условие",
                    "section_id": "condition:1",
                    "html": f'<p><span data-inline-latex="{formula}"></span></p>',
                    "asset_keys": [],
                },
                {
                    "key": "answer",
                    "title": "Ответ",
                    "section_id": "answer:1",
                    "html": "<p></p>",
                    "asset_keys": [],
                },
            ],
        }
    }


def _plain_decimal_context(expression: str) -> dict:
    context = _context("0")
    context["normalized_content"]["sections"][0]["html"] = f"<p>Найдите значение выражения {expression}.</p>"
    return context


def test_numeric_rational_expression_handles_all_registered_shapes() -> None:
    cases = (
        (r"(\frac{3}{4}+2\frac{3}{8})\cdot25{,}6", "80"),
        (r"(2\frac{4}{7}-1{,}2)\cdot5\frac{5}{6}", "8"),
        (r"(2\frac{4}{7}-2{,}5)\colon\frac{1}{70}", "5"),
        (r"(\frac{19}{8}+\frac{11}{12})\colon\frac{5}{48}", "31,6"),
        (r"(\frac{14}{11}+\frac{17}{10})\cdot\frac{11}{15}", "2,18"),
    )
    for formula, answer in cases:
        plan = build_context_repair_plan(_context(formula))
        assert plan.answer == answer
        assert len(plan.transformations) == 2


def test_numeric_rational_expression_omits_leading_zero_from_decimal_numerator() -> None:
    plan = build_context_repair_plan(
        _context(r"(3\frac{4}{5}-0{,}6)\colon\frac{2}{25}")
    )
    solution = plan.transformations[0]["value"]["html"]
    assert r"\frac{6}{10}" in solution
    assert r"\frac{06}{10}" not in solution


def test_numeric_rational_expression_handles_the_remaining_base_ege_forms() -> None:
    cases = (
        (r"1\frac{1}{12}\colon(1\frac{13}{18}-2\frac{5}{9})", "-1,3"),
        (r"\frac{14}{15}\colon\frac{7}{3}-0{,}5", "-0,1"),
        (r"\frac{3}{2}\colon(1+\frac{1}{9})", "1,35"),
        (r"\frac{1}{\frac{1}{9}-\frac{1}{12}}", "36"),
        (r"\frac{3{,}1-5{,}7}{2{,}5}", "-1,04"),
        (r"6{,}6-5\cdot(-3{,}5)", "24,1"),
        (r"28\cdot(\frac{2}{7}-\frac{3}{14}-\frac{5}{28})", "-3"),
    )
    for formula, answer in cases:
        assert build_context_repair_plan(_context(formula)).answer == answer


def test_numeric_rational_expression_normalizes_legacy_text_fraction_tokens() -> None:
    assert build_context_repair_plan(_context(r"\text{onehalf}+33\text{over}50")).answer == "1,16"


def test_source_transcription_recovers_the_two_fractions_of_480349() -> None:
    context = _context(r"1\overline{25}+43\overline{50}")
    condition = context["normalized_content"]["sections"][0]
    condition["html"] = (
        '<p>Най­ди­те зна­че­ние вы­ра­же­ния '
        r'<span data-inline-latex="1\overline{25}+43\overline{50}"></span> .</p>'
    )

    plan = build_context_repair_plan(context)

    assert plan.answer == "0,9"
    assert plan.transformations[0]["transformation_target_id"] == "section:condition:1"
    assert r"\frac{1}{25}+\frac{43}{50}" in plan.transformations[0]["value"]["html"]


def test_simple_fraction_sum_shows_common_and_decimal_denominators() -> None:
    solution = build_context_repair_plan(_context(r"\frac{1}{4}+\frac{37}{20}")).transformations[0]["value"]["html"]
    assert r"\frac{5}{20}+\frac{37}{20}=\frac{42}{20}" in solution
    assert r"\frac{42}{20}=\frac{21}{10}=2{,}1" in solution


def test_numeric_rational_expression_reads_plain_decimal_sum() -> None:
    assert build_context_repair_plan(_plain_decimal_context("3,8 + 2,9")).answer == "6,7"


def test_decimal_sum_difference_reads_typographic_minus() -> None:
    plan = build_decimal_sum_difference_plan(_plain_decimal_context("5,7 − 7,6"))

    assert plan.answer == "-1,9"


def test_fraction_product_converts_final_result_to_decimal_denominator() -> None:
    solution = build_context_repair_plan(_context(r"\frac{2}{5}\cdot\frac{9}{8}")).transformations[0]["value"]["html"]

    assert r"\frac{9}{20}=\frac{45}{100}=0{,}45" in solution


def test_decimal_sum_difference_preserves_existing_concise_solution() -> None:
    context = _plain_decimal_context("3,8 + 2,9")
    context["normalized_content"]["sections"][1]["html"] = "<p>6,7</p>"
    context["normalized_content"]["sections"].append(
        {
            "key": "solution",
            "title": "Решение",
            "html": "<p>Найдём значение выражения: 3,8 + 2,9 = 6,7.</p>",
            "asset_keys": [],
        }
    )

    plan = build_decimal_sum_difference_plan(context)

    assert plan.answer == "6,7"
    assert plan.transformations == ()


def test_decimal_sum_difference_adds_short_solution_when_missing() -> None:
    plan = build_decimal_sum_difference_plan(_plain_decimal_context("3,8 + 2,9"))

    assert plan.answer == "6,7"
    assert plan.transformations[0]["value"]["html"] == (
        "<p>Найдём значение выражения: 3,8+2,9 = 6,7.</p>"
    )


def test_numeric_rational_expression_profiles_cover_profile_base_and_oge() -> None:
    profiles = all_group_profiles()
    for key in (
        "26900",
        "77387",
        "77389",
        "ege-base-26900",
        "ege-base-77387",
        "ege-base-77389",
        "oge-314288",
        "314264",
        "oge-333111",
        "383596",
    ):
        assert profiles[key].content_rule_key == "numeric-rational-expression-mixed-decimal"
    for key in ("316784", "369727"):
        assert profiles[key].content_rule_key == "numeric-decimal-sum-difference"
