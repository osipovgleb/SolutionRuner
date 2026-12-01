"""Exact cubic extrema and SVG sign charts generated from each condition."""

from copy import deepcopy
from fractions import Fraction
from xml.etree import ElementTree as ET

from bs4 import BeautifulSoup
import pytest

from solution_runner.pipelines.calculus import polynomial_extrema as subject


def test_derivative_is_one_chain_and_signs_appear_only_in_diagram():
    plan,_=prepare(context())
    soup=BeautifulSoup(plan.solution_html,'html.parser')
    formulas=[n['data-inline-latex'] for n in soup.select('[data-inline-latex]')]
    derivatives=[f for f in formulas if f.startswith("y'=")]
    assert len(derivatives)==1 and derivatives[0].count('=')>=2
    assert not any(f.startswith(("y'>", "y'<")) for f in formulas)


def test_quadratic_derivative_is_factored_using_roots_without_nested_negatives():
    plan,_=prepare(context('y=x^{3}+2x^{2}+x+3'))
    formulas=[n['data-inline-latex'] for n in BeautifulSoup(plan.solution_html,'html.parser').select('[data-inline-latex]')]
    derivative=next(f for f in formulas if f.startswith("y'="))
    assert r'3\left(x+1\right)\left(x+\frac{1}{3}\right)' in derivative
    assert r'\frac{4 x}{3}' not in derivative


def test_zero_root_factor_is_written_as_x_without_parentheses():
    plan,_=prepare(context('y=9x^{2}-x^{3}'))
    formulas=[n['data-inline-latex'] for n in BeautifulSoup(plan.solution_html,'html.parser').select('[data-inline-latex]')]
    derivative=next(f for f in formulas if f.startswith("y'="))
    assert r'-3x\left(x-6\right)' in derivative
    assert r'\left(x\right)' not in derivative


def test_factored_function_shows_product_rule():
    plan,_=prepare(context('y=(x-2)^{2}(x-4)+5'))
    derivatives=[n['data-inline-latex'] for n in BeautifulSoup(plan.solution_html,'html.parser').select('[data-inline-latex]') if n['data-inline-latex'].startswith("y'=")]
    assert r"2\left(x-2\right)\left(x-4\right)+\left(x-2\right)^{2}" in derivatives[0]


@pytest.mark.parametrize('sign,root', [('-', 1), ('+', -1)])
def test_squared_cubic_uses_chain_rule_and_grouping(sign, root):
    formula=f'y=(x^{{3}}{sign}x^{{2}}+x{sign}1)^{{2}}'
    plan,_=prepare(context(formula, 'минимума'))
    formulas=[n['data-inline-latex'] for n in BeautifulSoup(plan.solution_html,'html.parser').select('[data-inline-latex]')]
    derivative=next(f for f in formulas if f.startswith("y'="))
    assert r'2\left(' in derivative and '3 x^{2}' in derivative
    assert 'x^{5}' not in derivative
    assert any('x^{2}' in f and r'\left(x' in f and '=0' in f for f in formulas)
    assert plan.answer==str(root)
    assert 'дискриминант' in plan.solution_html.lower()


def test_repeating_rational_extremum_is_an_exact_fraction():
    plan,_=prepare(context('y=x^{3}-7x^{2}+15x-22'))
    assert plan.answer==r'\frac{5}{3}'
    change=next(t for t in plan.transformations if t['transformation_target_id']=='section:answer:1')
    assert BeautifulSoup(change['value']['html'],'html.parser').select_one('[data-inline-latex]')['data-inline-latex']==r'\frac{5}{3}'


def context(formula="y=x^{3}-48x+17", target="максимума", answer="999"):
    return {"normalized_content":{"format":"teacherhelper-normalized", "schema_version":3, "assets":[], "sections":[
        {"key":"condition", "section_id":"condition:1", "transformation_target_id":"section:condition:1", "asset_keys":[],
         "html":f'<p>Найдите точку {target} функции</p><span data-inline-latex="{formula}"></span>.'},
        {"key":"answer", "section_id":"answer:1", "transformation_target_id":"section:answer:1", "html":f'<p>{answer}</p>', "asset_keys":[]}]}}


def prepare(ctx):
    specs=subject.diagram_specs(ctx)
    generated=tuple({"asset_key":s["asset_key"],"sha256":s["sha256"],"source_asset_id":"preview-"+s["sha256"][:16],"url":"/assets/preview-"+s["sha256"][:16]} for s in specs)
    return subject.build_context_repair_plan(ctx,generated_solution_assets=generated),specs


@pytest.mark.parametrize("formula,target,expected,roots",[
    ("y=x^{3}-48x+17","максимума","-4",(-4,4)),
    ("y=x^{3}-300x+5","максимума","-10",(-10,10)),
    ("y=x^{3}-24x^{2}+11","минимума","16",(0,16)),
])
def test_exact_roots_are_alternatives_and_chart_contains_the_actual_values(formula,target,expected,roots):
    ctx=context(formula,target);original=deepcopy(ctx);plan,specs=prepare(ctx)
    assert ctx==original
    assert plan.answer==expected
    assert "x_1" not in plan.solution_html and "x_2" not in plan.solution_html
    formulas=[n["data-inline-latex"] for n in BeautifulSoup(plan.solution_html,"html.parser").select("[data-inline-latex]")]
    assert any(r"\left[\begin{aligned}" in f and all(f"x&={root}" in f for root in roots) for f in formulas)
    root=ET.fromstring(specs[0]["svg_text"])
    assert {n.get("data-root") for n in root.findall(".//*[@data-root]")}==set(map(str,roots))
    assert [n.get("data-sign") for n in root.findall(".//*[@data-sign]")]==["1","-1","1"]
    assert [n.get("data-direction") for n in root.findall(".//*[@data-direction]")]==["increasing","decreasing","increasing"]
    assert "<image" not in specs[0]["svg_text"] and "href=" not in specs[0]["svg_text"]
    rewrite=next(t for t in plan.transformations if t["transformation_target_id"]=="section:condition:1")
    html=BeautifulSoup(rewrite["value"]["html"],"html.parser")
    assert len(html.find_all("p"))==1 and html.p.span["data-inline-latex"]==formula
    assert not html.find_all(["center","br"])


@pytest.mark.parametrize("formula",["y=x^{4}-48x+17","y=x^{3}+x+17","y=x^{3}","y=\\sqrt{x}"])
def test_unsupported_or_degenerate_functions_fail_without_using_the_saved_answer(formula):
    with pytest.raises(ValueError):
        prepare(context(formula))


def test_unchanged_solution_and_condition_are_idempotent_after_server_annotations():
    ctx=context();plan,_=prepare(ctx);content=ctx["normalized_content"]
    for t in plan.transformations:
        if t["transformation_target_id"].startswith("asset:"):
            content["assets"].append(t["value"])
        else:
            name=t["transformation_target_id"].split(":")[1]
            old=next((s for s in content["sections"] if s["key"]==name),None)
            if old:old.update(t["value"])
            else:content["sections"].append({"key":name,"section_id":name+":1","transformation_target_id":"section:"+name+":1",**t["value"]})
    for s in content["sections"]:
        soup=BeautifulSoup(s["html"],"html.parser")
        for n in soup.find_all("img"):n["data-transformation-target-id"]="asset:"+n["data-asset-key"]
        s["html"]=str(soup)
    assert prepare(ctx)[0].transformations==()


@pytest.mark.parametrize('formula,expected,expected_roots',[
    ('y=x^{4}-2x^{2}','0',{'-1','0','1'}),
    ('y=x^{5}/5-x^{3}/3','-1',{'-1','0','1'}),
    ('y=-x^{3}+3x','1',{'-1','1'}),
])
def test_higher_degree_and_repeated_roots_use_actual_sign_changes(formula,expected,expected_roots):
    plan,specs=prepare(context(formula))
    assert plan.answer==expected
    root=ET.fromstring(specs[0]['svg_text'])
    assert {n.get('data-root') for n in root.findall('.//*[@data-root]')}==expected_roots
