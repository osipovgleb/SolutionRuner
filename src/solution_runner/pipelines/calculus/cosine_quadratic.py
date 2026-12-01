"""Maximum of a reciprocal quadratic in cos x on a full cosine range."""
from dataclasses import replace
from bs4 import BeautifulSoup
import sympy as sp
from ..probability.common import UnsupportedCondition,line
from ..core.content_readback import _presentation_html
from .common import X,T
from . import trigonometric_interval as trig


def diagram_specs(context):return trig.diagram_specs(context)


def build_context_repair_plan(context,*,generated_solution_assets=()):
 data=trig._read(context)
 _,_,formula,target,lo,hi,_,_,_,_,_,result,_=data
 if target!='наибольшее' or lo!=-sp.pi or hi!=sp.pi:raise UnsupportedCondition('the full cosine range is required')
 expression=trig._parse(formula[2:]);numerator,denominator=sp.fraction(sp.together(expression))
 if numerator!=1:raise UnsupportedCondition('a unit numerator is required')
 quadratic=sp.expand(denominator).subs(sp.cos(X),T)
 if quadratic.has(X) or sp.Poly(quadratic,T).degree()!=2:raise UnsupportedCondition('a quadratic in cosine is required')
 a,b,_=sp.Poly(quadratic,T).all_coeffs();vertex=-b/(2*a);minimum=sp.simplify(quadratic.subs(T,vertex))
 if a<=0 or not (-1<=vertex<=1) or minimum<=0 or sp.simplify(1/minimum-result)!=0:raise UnsupportedCondition('quadratic minimum is not justified')
 term=('t' if vertex==0 else 't+'+sp.latex(-vertex) if vertex<0 else 't-'+sp.latex(vertex))
 coefficient='' if a==1 else sp.latex(a)
 square=coefficient+r'\left('+term+r'\right)^{2}'+('+'+sp.latex(minimum) if minimum>0 else sp.latex(minimum))
 primary='<p>Положим <span data-inline-latex="t=\\cos x"></span>. На данном отрезке <span data-inline-latex="t\\in[-1;1]"></span>.</p>'
 primary+='<p>Преобразуем знаменатель:</p>'+line(sp.latex(quadratic)+'='+square)
 fraction=r'\frac{1}{'+sp.latex(minimum)+'}'
 primary+='<p>Положительный знаменатель наименьший при <span data-inline-latex="t='+sp.latex(vertex)+'"></span>, поэтому дробь в этой точке наибольшая:</p>'+line(r'y_{\max}='+fraction+(('='+sp.latex(result)) if fraction!=sp.latex(result) else ''))
 plan=trig.build_context_repair_plan(context,generated_solution_assets=generated_solution_assets)
 soup=BeautifulSoup(plan.solution_html,'html.parser');alternative=soup.select_one('section[data-solution-title="Альтернативное решение"]')
 if alternative is None:raise UnsupportedCondition('the alternative solution is required')
 html='<section data-content-kind="solution" data-solution-title="Решение">'+primary+'</section>'+str(alternative)
 existing=next((s for s in data[0]['sections'] if s['key']=='solution'),None)
 changes=[]
 for change in plan.transformations:
  if change['transformation_target_id'].startswith('section:solution'):
   if existing and _presentation_html(existing.get('html',''))==_presentation_html(html) and existing.get('asset_keys')==[trig.KEY]:continue
   change={**change,'value':{**change['value'],'html':html}}
  changes.append(change)
 return replace(plan,solution_html=html,transformations=tuple(changes))
