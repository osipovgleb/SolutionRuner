from xml.etree import ElementTree as ET
from bs4 import BeautifulSoup
import pytest
from solution_runner.pipelines.calculus import radical_extrema as subject
from test_polynomial_extrema import context

@pytest.mark.parametrize('formula,target,expected',[
 ('y=x^{\\frac{3}{2}}-3x+1','минимума','4'),
 ('y=-\\frac{2}{3}x\\sqrt{x}+3x+1','максимума','9'),
 ('y=7+6x-2x^{\\frac{3}{2}}','максимума','4')])
def test_radical_extremum_uses_domain_and_correct_stationary_point(formula,target,expected):
 c=context(formula,target);spec=subject.diagram_specs(c)[0];gen=({'asset_key':spec['asset_key'],'sha256':spec['sha256'],'source_asset_id':'preview-'+spec['sha256'][:16],'url':'/assets/preview-'+spec['sha256'][:16]},);plan=subject.build_context_repair_plan(c,generated_solution_assets=gen)
 assert plan.answer==expected
 root=ET.fromstring(spec['svg_text']);assert root.find('.//*[@data-domain-direction="right"]') is not None
 assert root.find('.//*[@data-boundary-point="0"]').get('data-closed')=='true'
 assert root.find('.//*[@data-root="'+expected+'"]') is not None
 assert 'подкоренное выражение' not in BeautifulSoup(plan.solution_html,'html.parser').get_text()
 assert not any(n.get('data-inline-latex')==r'x\geq 0' for n in BeautifulSoup(plan.solution_html,'html.parser').select('[data-inline-latex]'))
 formulas=[n['data-inline-latex'] for n in BeautifulSoup(plan.solution_html,'html.parser').select('[data-inline-latex]')]
 derivative=next(f for f in formulas if f.startswith("y'="))
 assert r'x^{\frac{1}{2}}' in derivative and r'\sqrt{x}' in derivative

def test_rejects_no_interior_extremum():
 with pytest.raises(ValueError):subject.diagram_specs(context('y=x^{\\frac{3}{2}}+3x+1','минимума'))

def test_derivative_coefficient_is_a_fraction_before_the_radical():
 c=context('y=x^{\\frac{3}{2}}-18x+29','минимума');s=subject.diagram_specs(c)[0];g=({'asset_key':s['asset_key'],'sha256':s['sha256'],'source_asset_id':'preview-'+s['sha256'][:16],'url':'/assets/preview-'+s['sha256'][:16]},)
 plan=subject.build_context_repair_plan(c,generated_solution_assets=g)
 f=[n['data-inline-latex'] for n in BeautifulSoup(plan.solution_html,'html.parser').select('[data-inline-latex]')]
 derivative=next(v for v in f if v.startswith("y'="))
 assert r'\frac{3}{2}\sqrt{x}' in derivative
 assert r'\frac{3 \sqrt{x}}{2}' not in derivative

def test_product_with_radical_is_rewritten_as_power_before_differentiation():
 c=context('y=x\\sqrt{x}-3x+1','минимума');s=subject.diagram_specs(c)[0];g=({'asset_key':s['asset_key'],'sha256':s['sha256'],'source_asset_id':'preview-'+s['sha256'][:16],'url':'/assets/preview-'+s['sha256'][:16]},)
 html=subject.build_context_repair_plan(c,generated_solution_assets=g).solution_html
 formulas=[n['data-inline-latex'] for n in BeautifulSoup(html,'html.parser').select('[data-inline-latex]')]
 assert formulas[0]==r'y=x\sqrt{x}-3x+1=x^{\frac{3}{2}}-3x+1'
 assert formulas[1].startswith("y'=")

def test_already_power_form_is_not_rewritten():
 c=context('y=x^{\\frac{3}{2}}-3x+1','минимума');s=subject.diagram_specs(c)[0];g=({'asset_key':s['asset_key'],'sha256':s['sha256'],'source_asset_id':'preview-'+s['sha256'][:16],'url':'/assets/preview-'+s['sha256'][:16]},)
 assert 'Запишем функцию' not in subject.build_context_repair_plan(c,generated_solution_assets=g).solution_html
