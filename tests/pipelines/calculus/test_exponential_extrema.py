from bs4 import BeautifulSoup
import pytest
from solution_runner.pipelines.calculus import exponential_extrema as q


def context(formula,target):
 return {'normalized_content':{'format':'teacherhelper-normalized','schema_version':3,'assets':[],'sections':[
  {'key':'condition','section_id':'condition:1','asset_keys':[],'html':f'<p>Найдите точку {target} функции <span data-inline-latex="{formula}"></span>.</p>'},
  {'key':'answer','section_id':'answer:1','asset_keys':[],'html':'<p>0</p>'}]}}


def prepare(ctx):
 specs=q.diagram_specs(ctx);assets=tuple({'asset_key':s['asset_key'],'sha256':s['sha256'],'source_asset_id':'preview-'+s['sha256'][:16],'url':'/assets/preview-'+s['sha256'][:16]} for s in specs)
 return q.build_context_repair_plan(ctx,generated_solution_assets=assets)


@pytest.mark.parametrize('formula,target,answer',[
 ('y=(x+16)e^{x-16}','минимума','-17'),
 ('y=(9-x)e^{x+9}','максимума','8'),
 (r'y=(54-x)\cdot e^{x+54}','максимума','53'),
 ('y=(3-x)e^{3-x}','минимума','4'),
 ('y=(x-2)^{2}e^{x-6}','максимума','0'),
 (r'y=e^{2x}\cdot (2-x^{2})','минимума','-2'),
])
def test_exponential_product(formula,target,answer):
 plan=prepare(context(formula,target))
 assert plan.answer==answer
 assert 'по правилу произведения' in plan.solution_html
 assert 'положительна' in plan.solution_html


def test_explicit_positivity_is_used_for_signs():
 plan=prepare(context('y=(3x^{2}-36x+36)e^{x-36}','минимума'))
 assert plan.answer=='10'
 assert len(BeautifulSoup(plan.solution_html,'html.parser').select('[data-inline-latex]'))>=3


def test_sum_factor_remains_parenthesized_before_exponential():
 plan=prepare(context('y=(x+16)e^{x-16}','минимума'))
 derivative=next(n['data-inline-latex'] for n in BeautifulSoup(plan.solution_html,'html.parser').select('[data-inline-latex]') if n['data-inline-latex'].startswith("y'="))
 assert r'\left(x + 17\right) e^{' in derivative
