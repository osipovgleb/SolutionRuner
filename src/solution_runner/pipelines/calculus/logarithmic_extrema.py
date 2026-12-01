"""Local extrema of polynomial plus logarithm of an affine expression."""
from dataclasses import replace
from fractions import Fraction
from html import escape
import re
import sympy as sp
from ..core.content_readback import _presentation_html
from ..core.numbers import format_answer
from ..equations.expression_condition import read_math_markup
from ..probability import solution_diagrams
from ..probability.common import UnsupportedCondition,line,rewrite
from .common import X,polynomial
from .function_sign_chart import render
from .logarithmic_expression import parts,power_identity
from . import interval_extrema,monotone_quadratic

KEY='logarithmic_extrema_math_chart';ALT='ОДЗ, знаки производной и поведение функции'


def _read(context):
 content,condition,formulas,text=read_math_markup(context,indexed=True)
 m=re.fullmatch(r'Найдите точку (максимума|минимума) функции \ufff00\.?',text)
 if not m or len(formulas)!=1 or not formulas[0].startswith('y=') or condition.get('asset_keys'):raise UnsupportedCondition('one complete logarithmic extremum question is required')
 formula=formulas[0];_,derivative,domain=parts(formula)
 num,den=sp.fraction(sp.together(derivative));all_roots=sp.Poly(num,X).real_roots()
 roots=tuple(dict.fromkeys(r for r in all_roots if bool(domain.contains(r)) and den.subs(X,r)!=0))
 if not roots or any(r.is_Rational is not True for r in roots):raise UnsupportedCondition('rational stationary points in domain required')
 boundaries=tuple(x for x in domain.boundary if x not in (-sp.oo,sp.oo))
 breakpoints=tuple(sorted(set(roots)|set(boundaries)))
 def sign_between(a,b):
  sample=b-1 if a==-sp.oo else a+1 if b==sp.oo else (a+b)/2
  sign=sp.sign(derivative.subs(X,sample))
  if sign not in (-1,1):raise UnsupportedCondition('ambiguous derivative sign')
  return int(sign)
 changes={}
 for root in roots:
  i=breakpoints.index(root);left=breakpoints[i-1] if i else -sp.oo;right=breakpoints[i+1] if i+1<len(breakpoints) else sp.oo
  changes[root]=(sign_between(left,root),sign_between(root,right))
 signs=(1,)*(len(roots)+1)
 target=m[1];wanted=(1,-1) if target=='максимума' else (-1,1)
 selected=[r for r in roots if changes[r]==wanted]
 if len(selected)!=1:raise UnsupportedCondition('a unique local extremum is required')
 return content,condition,formula,target,derivative,roots,tuple(signs),selected[0],domain


def diagram_specs(context):
 _,_,_,text=read_math_markup(context,indexed=True)
 if 'значение функции' in text and 'на отрезке' in text:return interval_extrema.diagram_specs(context)
 if 'значение функции' in text:return ()
 *_,roots,signs,point,domain=_read(context)
 derivative=_read(context)[4]
 return (solution_diagrams.spec(KEY,render(roots,signs,domain=domain,sign_at=lambda x:int(sp.sign(derivative.subs(X,x))))),)


def build_context_repair_plan(context,*,generated_solution_assets=()):
 _,_,_,text=read_math_markup(context,indexed=True)
 if 'значение функции' in text and 'на отрезке' in text:return interval_extrema.build_context_repair_plan(context,generated_solution_assets=generated_solution_assets)
 if 'значение функции' in text:return monotone_quadratic.build_context_repair_plan(context)
 content,condition,formula,target,derivative,roots,signs,point,domain=_read(context)
 solution=next((s for s in content['sections'] if s['key']=='solution'),None);ans=next((s for s in content['sections'] if s['key']=='answer'),None)
 svg=render(roots,signs,domain=domain,sign_at=lambda x:int(sp.sign(derivative.subs(X,x))));figure,key,assets=solution_diagrams.image(content,KEY,ALT,svg=svg,generated=generated_solution_assets)
 d=sp.latex(derivative);factored=sp.latex(sp.factor(derivative))
 identity=power_identity(formula)
 html=('<p>Используем свойство логарифма:</p>'+line(identity)) if identity else ''
 html+='<p>Найдём производную заданной функции:</p>'+line("y'="+d+(('='+factored) if d!=factored else ''))
 alternatives='x='+sp.latex(roots[0]) if len(roots)==1 else r'\left[\begin{aligned}'+r'\\'.join('x&='+sp.latex(r) for r in roots)+r'\end{aligned}\right.'
 html+='<p>Найдём нули производной на области определения:</p>'+line(d+r'=0\iff '+alternatives)
 html+='<p>Определим знаки производной и изобразим поведение функции:</p>'+figure
 change='с «+» на «−»' if target=='максимума' else 'с «−» на «+»'
 html+=f'<p>При <span data-inline-latex="x={escape(sp.latex(point),quote=True)}"></span> производная меняет знак {change}, поэтому это искомая точка {target}.</p>'
 html=_presentation_html(html);compared={**solution,'html':_presentation_html(solution['html'])} if solution else None
 answer=format_answer(Fraction(int(point.p),int(point.q)),allow_latex_fraction=True)
 plan=solution_diagrams.repair(condition,ans,compared,answer,html,(key,),assets)
 if r'\frac' in answer:
  answer_html=f'<p><span data-inline-latex="{escape(answer,quote=True)}"></span></p>'
  changes=[t for t in plan.transformations if not t['transformation_target_id'].startswith('section:answer')]
  if not ans or _presentation_html(ans.get('html',''))!=_presentation_html(answer_html):changes.append(rewrite(ans,'answer','Ответ',answer_html))
  plan=replace(plan,transformations=tuple(changes))
 canonical=f'<p>Найдите точку {target} функции <span data-inline-latex="{escape(formula,quote=True)}"></span>.</p>';extra=[]
 if _presentation_html(condition['html'])!=_presentation_html(canonical):extra.append(rewrite(condition,'condition','Условие',canonical))
 others={k for s in content['sections'] if s.get('key')!='solution' for k in s.get('asset_keys',[])}
 for old in (solution or {}).get('asset_keys',[]):
  if old!=key and old not in others:extra.append({'transformation_target_id':'asset:'+old,'operation':'remove'})
 return replace(plan,transformations=(*extra,*plan.transformations))
