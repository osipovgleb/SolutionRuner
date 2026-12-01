import pytest
from solution_runner.pipelines.calculus.monotone_quadratic import build_context_repair_plan


def context(formula,question):
 return {'normalized_content':{'format':'teacherhelper-normalized','schema_version':3,'assets':[],'sections':[
  {'key':'condition','section_id':'condition:1','asset_keys':[],'html':f'<p>Найдите {question} функции <span data-inline-latex="{formula}"></span>.</p>'},
  {'key':'answer','section_id':'answer:1','asset_keys':[],'html':'<p>0</p>'}]}}


@pytest.mark.parametrize('formula,question,answer',[
 (r'y=\sqrt{4-4x-x^{2}}','точку максимума','-2'),
 (r'y=\sqrt{x^{2}-6x+11}','точку минимума','3'),
 (r'y=\sqrt{x^{2}-6x+13}','наименьшее значение','2'),
 (r'y=\log_2 (2+2x-x^{2})-2','точку максимума','1'),
 (r'y=\log_3 (x^{2}-6x+10)+2','наименьшее значение','2'),
 (r'y=\log_{(\frac{1}{4})} (x^{2}+4x+8)','наибольшее значение','-1'),
 (r'y=11^{6x-x^{2}}','точку максимума','3'),
 (r'y=2^{x^{2}+2x+5}','наименьшее значение','16'),
])
def test_composite_quadratic_extrema(formula,question,answer):
 plan=build_context_repair_plan(context(formula,question));assert plan.answer==answer
 assert 'вершины квадратного трёхчлена' in plan.solution_html


def test_irrational_value_is_not_approximated():
 with pytest.raises(ValueError):build_context_repair_plan(context(r'y=\sqrt{x^{2}+2}','наименьшее значение'))


def test_negative_vertex_has_minus_before_the_fraction():
 plan=build_context_repair_plan(context(r'y=\sqrt{4-4x-x^{2}}','точку максимума'))
 assert r'-\frac{4}{2}=-2' in plan.solution_html
 assert r'\frac{-4}{2}' not in plan.solution_html
