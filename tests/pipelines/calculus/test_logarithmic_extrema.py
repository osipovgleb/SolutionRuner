from xml.etree import ElementTree as ET
import pytest
from solution_runner.pipelines.calculus import logarithmic_extrema as q


def context(formula,target):
 return {'normalized_content':{'format':'teacherhelper-normalized','schema_version':3,'assets':[],'sections':[
  {'key':'condition','section_id':'condition:1','asset_keys':[],'html':f'<p>Найдите точку {target} функции <span data-inline-latex="{formula}"></span>.</p>'},
  {'key':'answer','section_id':'answer:1','asset_keys':[],'html':'<p>0</p>'}]}}


def prepare(ctx):
 specs=q.diagram_specs(ctx);assets=tuple({'asset_key':s['asset_key'],'sha256':s['sha256'],'source_asset_id':'preview-'+s['sha256'][:16],'url':'/assets/preview-'+s['sha256'][:16]} for s in specs)
 return q.build_context_repair_plan(ctx,generated_solution_assets=assets),specs


@pytest.mark.parametrize('formula,target,answer,boundary',[
 (r'y=\ln (x+5)-2x+9','максимума','-4,5','-5'),
 (r'y=2x-\ln (x+3)+7','минимума','-2,5','-3'),
 (r'y=4x-4\ln (x+7)','минимума','-6','-7'),
 (r'y=8\ln (x+7)-8x+3','максимума','-6','-7'),
 (r'y=2x^{2}-13x+9\ln x+8','максимума','1','0'),
 (r'y=2x^{2}-5x+\ln x-3','минимума','1','0'),
])
def test_log_extrema_and_domain(formula,target,answer,boundary):
 plan,specs=prepare(context(formula,target));assert plan.answer==answer
 root=ET.fromstring(specs[0]['svg_text'])
 marker=root.find(".//*[@data-boundary-point='"+boundary+"']")
 assert marker is not None and marker.get('data-closed')=='false'
 assert root.find(".//*[@data-domain-direction='right']") is not None


def test_even_log_power_has_two_domain_components():
 plan,specs=prepare(context(r'y=2x-\ln (x+3)^{2}','минимума'))
 assert plan.answer=='-2'
 assert r'\ln\left|x+3\right|' in plan.solution_html
 root=ET.fromstring(specs[0]['svg_text'])
 assert root.find(".//*[@data-domain-direction='left']") is not None
 assert root.find(".//*[@data-domain-direction='right']") is not None


def test_odd_power_inside_logarithm_uses_its_domain_and_chain_rule():
 plan,_=prepare(context(r'y=3x-\ln (x+3)^{3}','минимума'))
 assert plan.answer=='-2'


def test_mixed_group_with_unrestricted_logarithmic_value_uses_quadratic_vertex():
 ctx=context(r'y=\log_5 (x^{2}-12x+61)-10','минимума')
 ctx['normalized_content']['sections'][0]['html']=ctx['normalized_content']['sections'][0]['html'].replace('точку минимума','наименьшее значение')
 assert q.diagram_specs(ctx)==()
 assert q.build_context_repair_plan(ctx).answer=='-8'
