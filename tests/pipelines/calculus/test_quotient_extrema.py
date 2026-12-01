from xml.etree import ElementTree as ET
from bs4 import BeautifulSoup
import pytest
from solution_runner.pipelines.calculus import quotient_extrema as q


def context(formula,target):
 return {'normalized_content':{'format':'teacherhelper-normalized','schema_version':3,'assets':[],'sections':[
  {'key':'condition','section_id':'condition:1','asset_keys':[],'html':f'<p>Найдите точку {target} функции <span data-inline-latex="{formula}"></span>.</p>'},
  {'key':'answer','section_id':'answer:1','asset_keys':[],'html':'<p>0</p>'}]}}


def prepare(ctx):
 specs=q.diagram_specs(ctx)
 assets=tuple({'asset_key':s['asset_key'],'sha256':s['sha256'],'source_asset_id':'preview-'+s['sha256'][:16],'url':'/assets/preview-'+s['sha256'][:16]} for s in specs)
 return q.build_context_repair_plan(ctx,generated_solution_assets=assets),specs


@pytest.mark.parametrize('formula,target,expected,excluded',[
 (r'y=-\frac{x^{2}+289}{x}','максимума','17',True),
 (r'y=-\frac{x^{2}+1}{x}','минимума','-1',True),
 (r'y=\frac{16}{x}+x+3','максимума','-4',True),
 (r'y=-\frac{x}{x^{2}+289}','максимума','-17',False),
 (r'y=-\frac{x}{x^{2}+1}','минимума','1',False),
])
def test_roots_signs_and_domain(formula,target,expected,excluded):
 plan,specs=prepare(context(formula,target))
 assert plan.answer==expected
 root=ET.fromstring(specs[0]['svg_text'])
 marker=root.find(".//*[@data-boundary-point='0']")
 assert (marker is not None)==excluded
 if marker is not None: assert marker.get('data-closed')=='false'
 formulas=[n['data-inline-latex'] for n in BeautifulSoup(plan.solution_html,'html.parser').select('[data-inline-latex]')]
 assert any(f.startswith("y'=") and '=' in f[3:] for f in formulas)


def test_unsafe_denominator_is_rejected():
 with pytest.raises(ValueError):prepare(context(r'y=\frac{1}{x-1}','максимума'))
