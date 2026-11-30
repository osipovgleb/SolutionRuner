"""Approved maze explanation, exact diagram binding and catalog corrections."""

from copy import deepcopy
from pathlib import Path

import pytest
from fractions import Fraction
from bs4 import BeautifulSoup

from solution_runner.pipelines.probability import maze_walks


ASSETS = Path(__file__).parents[3] / "src/solution_runner/pipelines/probability/assets"


def test_equal_choice_probabilities_and_the_complete_calculation_each_use_one_line():
    answer, html = maze_walks._explanation("C", [Fraction(1,2)]*4, "")
    formulas = [n["data-inline-latex"] for n in BeautifulSoup(html, "html.parser").select("[data-inline-latex]")]
    assert answer == "0,0625"
    assert formulas == [r"P_1=P_2=P_3=P_4=\frac{1}{2}",
        r"P(C)=\frac{1}{2}\cdot \frac{1}{2}\cdot \frac{1}{2}\cdot \frac{1}{2}=\frac{1}{16}=0{,}0625"]


def test_different_choice_probabilities_are_not_claimed_to_be_equal():
    answer, html = maze_walks._explanation("A", [Fraction(1,2), Fraction(1,4)], "")
    formulas = [n["data-inline-latex"] for n in BeautifulSoup(html, "html.parser").select("[data-inline-latex]")]
    assert answer == "0,125"
    assert formulas == [r"P_1=\frac{1}{2},\quad P_2=\frac{1}{4}",
        r"P(A)=\frac{1}{2}\cdot \frac{1}{4}=\frac{1}{8}=0{,}125"]


def context(asset, target="D"):
    return {"normalized_content": {"format":"teacherhelper-normalized", "schema_version":3, "assets": [{"asset_key":"image_1", "asset_id":asset, "url":"/assets/"+asset}],
        "sections": [{"key":"condition", "section_id":"condition:1", "transformation_target_id":"section:condition:1",
            "asset_keys":["image_1"], "html":'<p>На рисунке изображён лабиринт. Паук заползает в лабиринт в точке «Вход». Развернуться и ползти назад паук не может. На каждом разветвлении паук выбирает путь, по которому ещё не полз. Считая выбор дальнейшего пути случайным, определите, с какой вероятностью паук придёт к выходу <span data-inline-latex="'+target+'"></span>.</p><img data-asset-key="image_1" data-asset-id="'+asset+'" src="/assets/'+asset+'"/>',},
            {"key":"answer", "section_id":"answer:1", "transformation_target_id":"section:answer:1", "asset_keys":[], "html":"<p>123456</p>"}]}}


def prepared(ctx, data):
    specs = maze_walks.diagram_specs(ctx, condition_asset_bytes=data)
    generated = tuple({"asset_key":s["asset_key"], "source_asset_id":"preview-"+s["sha256"][:16],
        "url":"/assets/preview-"+s["sha256"][:16], "sha256":s["sha256"]} for s in specs)
    return maze_walks.build_context_repair_plan(ctx, condition_asset_bytes=data, generated_solution_assets=generated), specs


def test_approved_solution_has_figure_after_first_paragraph_and_two_choices():
    asset = "5a06b63b-b7a3-4479-a05a-84b279d30f2c"
    plan, specs = prepared(context(asset), (ASSETS / (asset+".png")).read_bytes())
    assert plan.answer == "0,25"
    assert "Красными точками" in plan.solution_html
    assert plan.solution_html.index("<img") < plan.solution_html.index("Паук не может возвращаться назад")
    assert "двух развилок" in plan.solution_html
    assert "Повороты без разветвления" in plan.solution_html
    assert "Ответ:" not in plan.solution_html
    assert len(specs) == 2
    assert 'id="solution-choices"' in specs[1]["svg_text"]


def test_current_diagram_bytes_are_mandatory_and_unknown_diagram_fails_closed():
    with pytest.raises(ValueError):
        prepared(context("unknown"), b"unknown image")


def test_condition_svg_is_reused_after_replacement_and_the_answer_is_not_an_input():
    from bs4 import BeautifulSoup
    asset = "5a06b63b-b7a3-4479-a05a-84b279d30f2c"
    ctx = context(asset)
    first, specs = prepared(ctx, (ASSETS/(asset+".png")).read_bytes())
    updated = deepcopy(ctx)
    condition = updated["normalized_content"]["sections"][0]
    for change in first.transformations:
        key = change["transformation_target_id"]
        if key.startswith("asset:"):
            old = next((a for a in updated["normalized_content"]["assets"] if a["asset_key"]==change["value"]["asset_key"]), None)
            if old: old.update(change["value"])
            else: updated["normalized_content"]["assets"].append(change["value"])
        else:
            name=key.split(":")[1]
            old=next((s for s in updated["normalized_content"]["sections"] if s["key"]==name),None)
            if old:old.update(change["value"])
            else:updated["normalized_content"]["sections"].append({"key":name, "section_id":name+":1", "transformation_target_id":key, **change["value"]})
    for section in updated["normalized_content"]["sections"]:
        soup = BeautifulSoup(section["html"], "html.parser")
        for image in soup.find_all("img"):
            image["data-transformation-target-id"] = "asset:"+image["data-asset-key"]
        section["html"] = str(soup)
    second, second_specs = prepared(updated, specs[0]["svg_text"].encode())
    assert not second.transformations
    assert second.answer == first.answer
    assert len(second_specs)==2
