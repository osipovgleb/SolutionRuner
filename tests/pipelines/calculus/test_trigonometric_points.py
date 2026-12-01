import pytest
from solution_runner.pipelines.calculus import trigonometric_points as q


def context(formula,span,target):
 return {'normalized_content':{'format':'teacherhelper-normalized','schema_version':3,'assets':[],'sections':[
  {'key':'condition','section_id':'condition:1','asset_keys':[],'html':f'<p>Найдите точку {target} функции <span data-inline-latex="{formula}"></span>, принадлежащую промежутку <span data-inline-latex="{span}"></span>.</p>'},
  {'key':'answer','section_id':'answer:1','asset_keys':[],'html':'<p>0</p>'}]}}


def prepare(ctx):
 specs=q.diagram_specs(ctx);assets=tuple({'asset_key':s['asset_key'],'sha256':s['sha256'],'source_asset_id':'preview-'+s['sha256'][:16],'url':'/assets/preview-'+s['sha256'][:16]} for s in specs)
 return q.build_context_repair_plan(ctx,generated_solution_assets=assets)


@pytest.mark.parametrize('formula,span,target,answer',[
 (r'y=(2x-3)\cos x-2\sin x+5',r'(0;\frac{\pi}{2})','максимума','1,5'),
 (r'y=(0{,}5-x)\cos x+\sin x',r'(0;\frac{\pi}{2})','минимума','0,5'),
 (r'y=(2x-3)\cos x-2\sin x+2',r'(0;2\pi)','максимума','1,5'),
])
def test_interval_selected_extremum(formula,span,target,answer):
 assert prepare(context(formula,span,target)).answer==answer


def test_source_wording_without_comma_or_using_na_promezhutke():
 ctx=context(r'y=(2x-1)\cos x-2\sin x+3',r'(0;\frac{\pi}{2})','максимума')
 section=ctx['normalized_content']['sections'][0]
 section['html']=section['html'].replace(', принадлежащую',' принадлежащую')
 assert prepare(ctx).answer=='0,5'
 section['html']=section['html'].replace(' принадлежащую промежутку',' на промежутке')
 assert prepare(ctx).answer=='0,5'


def test_factor_roots_are_shown_before_interval_selection():
 plan=prepare(context(r'y=(2x-3)\cos x-2\sin x+5',r'(0;\frac{\pi}{2})','максимума'))
 assert r'\sin x&amp;=0' in plan.solution_html
 assert r'\pi k' in plan.solution_html and r'\overset' in plan.solution_html
