from xml.etree import ElementTree as ET
from bs4 import BeautifulSoup
import pytest
from solution_runner.pipelines.calculus import trigonometric_interval as q


def context(formula,span,target='наибольшее'):
 return {'normalized_content':{'format':'teacherhelper-normalized','schema_version':3,'assets':[],'sections':[
  {'key':'condition','section_id':'condition:1','asset_keys':[],'html':f'<p>Найдите {target} значение функции <span data-inline-latex="{formula}"></span> на отрезке <span data-inline-latex="{span}"></span>.</p>'},
  {'key':'answer','section_id':'answer:1','asset_keys':[],'html':'<p>0</p>'}]}}


def prepare(ctx):
 specs=q.diagram_specs(ctx);assets=tuple({'asset_key':s['asset_key'],'sha256':s['sha256'],'source_asset_id':'preview-'+s['sha256'][:16],'url':'/assets/preview-'+s['sha256'][:16]} for s in specs)
 return q.build_context_repair_plan(ctx,generated_solution_assets=assets),specs


@pytest.mark.parametrize('formula,span,target,expected',[
 (r'y=12\cos x+6\sqrt{3}x-2\sqrt{3}\pi+6',r'[0;\frac{\pi}{2}]','наибольшее','12'),
 (r'y=3+\frac{5\pi}{4}-5x-5\sqrt{2}\cos x',r'[0;\frac{\pi}{2}]','наименьшее','-2'),
 (r'y=15x-3\sin x+5',r'[-\frac{\pi}{2};0]','наибольшее','5'),
 (r'y=3\tg x-3x+5',r'[-\frac{\pi}{4};0]','наибольшее','5'),
])
def test_trigonometric_extrema(formula,span,target,expected):
 plan,specs=prepare(context(formula,span,target));assert plan.answer==expected
 root=ET.fromstring(specs[0]['svg_text']);assert root.find(".//*[@data-domain-span='closed']") is not None


def test_discontinuity_is_not_crossed():
 with pytest.raises(ValueError):prepare(context(r'y=\tg x',r'[0;\pi]'))


def test_comma_interval_with_pi_fraction_is_supported():
 plan,_=prepare(context(r'y=4\cos x-20x+7',r'\left[0,\frac{3\pi}{2}\right].'))
 assert plan.answer=='11'


def test_reciprocal_of_quadratic_cosine():
 plan,_=prepare(context(r'y=\frac{1}{\cos^{2} x-2\cos x+5}',r'[-\pi;\pi]'))
 assert plan.answer=='0,25'


def test_constant_radical_denominator_in_extremum():
 plan,_=prepare(context(r'y=28\sqrt{3}\sin x-14\sqrt{3}x+\frac{14\pi}{\sqrt{3}}+5',r'[0;\frac{\pi}{2}]'))
 assert plan.answer=='47'


def test_stationary_equation_shows_general_roots_and_interval_selection():
 plan,_=prepare(context(r'y=28\sqrt{3}\sin x-14\sqrt{3}x+\frac{14\pi}{\sqrt{3}}+5',r'[0;\frac{\pi}{2}]'))
 formulas=[n['data-inline-latex'] for n in BeautifulSoup(plan.solution_html,'html.parser').select('[data-inline-latex]')]
 equation=next(f for f in formulas if r'\cos' in f and r'\iff' in f)
 assert r'\frac{1}{2}' in equation and r'2\pi k' in equation
 assert r'\overset' in equation and r'k\in\mathbb{Z}' in equation
 assert r'\frac{\pi}{3}' in equation and r'\frac{\pi}{2}' in equation


def test_tangent_stationary_equation_shows_periodic_roots():
 import sympy as sp
 equation=q._stationary_equation(3*sp.tan(q.X)**2,(sp.Integer(0),),-sp.pi/4,sp.pi/4)
 assert r'\tan x=0' in equation
 assert r'\pi k' in equation and r'\overset' in equation


def test_tangent_squared_nonzero_has_two_root_series():
 import sympy as sp
 equation=q._stationary_equation(2*sp.tan(q.X)**2-2,(-sp.pi/4,sp.pi/4),-sp.pi/3,sp.pi/3)
 assert r'\tan^{2}x=1' in equation and r'\tan x=\pm 1' in equation
 assert r'\frac{\pi}{4}+\pi k' in equation and r'-\frac{\pi}{4}+\pi k' in equation


def test_tangent_is_written_as_tg_in_solution():
 plan,_=prepare(context(r'y=2\tg x-4x+\pi-3',r'[-\frac{\pi}{3};\frac{\pi}{3}]','наименьшее'))
 assert r'\tan' not in plan.solution_html
 assert r'\operatorname{tg}' in plan.solution_html


def test_nonrational_substitutions_are_in_primary_diagram_only_in_alternative():
 plan,_=prepare(context(r'y=12\cos x+6\sqrt{3}x-2\sqrt{3}\pi+6',r'[0;\frac{\pi}{2}]'))
 soup=BeautifulSoup(plan.solution_html,'html.parser')
 primary=soup.select_one('section[data-solution-title="Решение"]')
 alternative=soup.select_one('section[data-solution-title="Альтернативное решение"]')
 assert primary.find('img') is None and alternative.find('img') is not None
 assert 'без калькулятора это значение не посчитать и не записать в ответ' in primary.get_text()
 assert len([n for n in primary.select('[data-inline-latex]') if n['data-inline-latex'].startswith('y(')])==3


@pytest.mark.parametrize('formula,expected',[
 (r'y=2\tg x-4x+\pi-3','-1'),
 (r'y=66\tg x-132x+33\pi+7','73'),
])
def test_nondominated_symbolic_endpoint_is_compared_exactly(formula,expected):
 plan,_=prepare(context(formula,r'[-\frac{\pi}{3};\frac{\pi}{3}]','наименьшее'))
 assert plan.answer==expected
 soup=BeautifulSoup(plan.solution_html,'html.parser')
 primary=soup.select_one('section[data-solution-title="Решение"]')
 alternative=soup.select_one('section[data-solution-title="Альтернативное решение"]')
 assert primary.find('img') is None and 'без калькулятора' in primary.get_text()
 formulas=[n['data-inline-latex'] for n in alternative.select('[data-inline-latex]')]
 assert any(r'\pi\approx 3{,}14>3' in f for f in formulas)
 assert any(r'\begin{aligned}' in f and r'\sqrt{3}' in f and r'\cdot 3' in f for f in formulas)
 assert any(r'\sqrt{3}' in f and f.startswith('y(') for f in formulas)
 assert alternative.find('img') is not None


def test_rational_bounds_do_not_prove_a_false_comparison():
 import sympy as sp
 assert q._positive_by_exact_bounds(7*sp.pi/3-2*sp.sqrt(3)-2)
 assert not q._positive_by_exact_bounds(-7*sp.pi/3+2*sp.sqrt(3)+2)
 assert q._positive_by_exact_bounds(42-28*sp.sqrt(3)+7*sp.sqrt(3)*sp.pi/3)


def test_comparison_column_follows_the_requested_inequality_steps():
 import sympy as sp
 explanation,column=q._comparison_column(-8*sp.sqrt(3)-5+28*sp.pi/3,sp.Integer(3),'наименьшее')
 assert explanation==r'\pi\approx 3{,}14>3'
 assert r'\left(3\right)' in column and r'8 \sqrt{3}&<20' in column
 assert r'64\cdot 3&<400' in column and r'192&<400' in column
