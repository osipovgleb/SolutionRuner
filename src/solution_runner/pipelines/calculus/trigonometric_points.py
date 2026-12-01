"""Local extrema selected inside a bounded trigonometric interval."""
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
from .common import X
from .function_sign_chart import render
from .trigonometric_interval import _parse

KEY='trigonometric_points_math_chart';ALT='Знаки производной и поведение функции на промежутке'


def _read(context):
 content,condition,formulas,text=read_math_markup(context,indexed=True)
 text=text.replace('−','-').replace('–','-').replace('\u2060','').replace('\u200b','')
 m=re.fullmatch(r'Найдите точку (максимума|минимума) функции \ufff00(?:,? принадлежащую промежутку| на промежутке) (.+?)\.?',text)
 if not m or not formulas or not formulas[0].startswith('y=') or condition.get('asset_keys'):raise UnsupportedCondition('a point extremum on an interval is required')
 interval=formulas[1] if m[2]=='\ufff01' and len(formulas)==2 else m[2] if len(formulas)==1 else None
 if interval is None:raise UnsupportedCondition('ambiguous interval')
 bounds=re.fullmatch(r'\(\s*(.+?)\s*;\s*(.+?)\s*\)',interval.replace(r'\left','').replace(r'\right','').rstrip('.'))
 if not bounds:raise UnsupportedCondition('an open interval is required')
 lo,hi=(_parse(v) for v in bounds.groups())
 if lo.free_symbols or hi.free_symbols or (lo<hi) is not sp.S.true:raise UnsupportedCondition('ordered exact endpoints are required')
 expr=sp.expand(_parse(formulas[0][2:]));cos_coeff=sp.expand(expr).coeff(sp.cos(X));sin_coeff=sp.expand(expr).coeff(sp.sin(X))
 remainder=sp.simplify(expr-cos_coeff*sp.cos(X)-sin_coeff*sp.sin(X))
 if sp.Poly(cos_coeff,X).degree()!=1 or sin_coeff.free_symbols or remainder.free_symbols:raise UnsupportedCondition('the reviewed affine cosine family is required')
 derivative=sp.simplify(sp.diff(expr,X));solutions=sp.solveset(derivative,X,domain=sp.Interval.open(lo,hi))
 if sp.simplify(derivative+cos_coeff*sp.sin(X))!=0:raise UnsupportedCondition('the derivative must factor into a linear term and sine')
 if not isinstance(solutions,sp.FiniteSet):raise UnsupportedCondition('stationary points are not exactly resolved')
 roots=tuple(sorted(solutions))
 if not roots or len(roots)>8 or any(not (r.is_Rational or (r/sp.pi).is_Rational) for r in roots):raise UnsupportedCondition('unsupported stationary points')
 edges=(lo,*roots,hi);signs=[]
 for a,b in zip(edges,edges[1:]):
  sign=sp.sign(sp.simplify(derivative.subs(X,(a+b)/2)))
  if sign not in (-1,1):raise UnsupportedCondition('derivative sign is not resolved')
  signs.append(int(sign))
 wanted=(1,-1) if m[1]=='максимума' else (-1,1)
 best=[r for i,r in enumerate(roots) if (signs[i],signs[i+1])==wanted]
 if len(best)!=1 or best[0].is_Rational is not True:raise UnsupportedCondition('a unique rational requested extremum is required')
 return content,condition,formulas[0],m[1],lo,hi,cos_coeff,sin_coeff,derivative,roots,tuple(signs),best[0]


def _chart(data):
 _,_,_,_,lo,hi,_,_,_,roots,signs,_=data
 return render(roots,signs,domain=sp.Interval.open(lo,hi))


def diagram_specs(context):return (solution_diagrams.spec(KEY,_chart(_read(context))),)


def build_context_repair_plan(context,*,generated_solution_assets=()):
 data=_read(context);content,condition,formula,target,lo,hi,p,q,derivative,roots,signs,point=data
 solution=next((s for s in content['sections'] if s['key']=='solution'),None);ans=next((s for s in content['sections'] if s['key']=='answer'),None)
 figure,key,assets=solution_diagrams.image(content,KEY,ALT,svg=_chart(data),generated=generated_solution_assets)
 first=sp.latex(sp.diff(p,X))+r'\cos x-\left('+sp.latex(p)+r'\right)\sin x'+(('+' if q>0 else '')+sp.latex(q)+r'\cos x' if q else '')
 html='<p>Найдём производную по правилу произведения:</p>'+line("y'="+first+'='+sp.latex(sp.factor(derivative)))
 alternatives='x='+sp.latex(roots[0]) if len(roots)==1 else r'\left[\begin{aligned}'+r'\\'.join('x&='+sp.latex(r) for r in roots)+r'\end{aligned}\right.'
 linear_root=sp.solve(p,X)[0]
 factors=r'\left[\begin{aligned}'+sp.latex(p)+r'&=0\\\sin x&=0\end{aligned}\right.'
 general=r'\left[\begin{aligned}x&='+sp.latex(linear_root)+r'\\x&=\pi k\end{aligned}\right.,\quad k\in\mathbb{Z}'
 interval=r'x\in('+sp.latex(lo)+';'+sp.latex(hi)+')'
 html+='<p>Найдём нули производной на заданном промежутке:</p>'+line(sp.latex(sp.factor(derivative))+r'=0\iff '+factors+r'\iff '+general+r'\overset{'+interval+r'}{\iff}'+alternatives)
 html+='<p>Определим знаки производной и изобразим поведение функции:</p>'+figure
 change='с «+» на «−»' if target=='максимума' else 'с «−» на «+»'
 html+=f'<p>При <span data-inline-latex="x={escape(sp.latex(point),quote=True)}"></span> производная меняет знак {change}, поэтому это искомая точка {target}.</p>'
 html=_presentation_html(html);compared={**solution,'html':_presentation_html(solution['html'])} if solution else None
 answer=format_answer(Fraction(int(point.p),int(point.q)),allow_latex_fraction=True)
 plan=solution_diagrams.repair(condition,ans,compared,answer,html,(key,),assets)
 if r'\frac' in answer:
  answer_html=f'<p><span data-inline-latex="{escape(answer,quote=True)}"></span></p>';changes=[t for t in plan.transformations if not t['transformation_target_id'].startswith('section:answer')]
  if not ans or _presentation_html(ans.get('html',''))!=_presentation_html(answer_html):changes.append(rewrite(ans,'answer','Ответ',answer_html))
  plan=replace(plan,transformations=tuple(changes))
 canonical=f'<p>Найдите точку {target} функции <span data-inline-latex="{escape(formula,quote=True)}"></span>, принадлежащую промежутку <span data-inline-latex="({escape(sp.latex(lo),quote=True)};{escape(sp.latex(hi),quote=True)})"></span>.</p>';extra=[]
 if _presentation_html(condition['html'])!=_presentation_html(canonical):extra.append(rewrite(condition,'condition','Условие',canonical))
 others={k for s in content['sections'] if s.get('key')!='solution' for k in s.get('asset_keys',[])}
 for old in (solution or {}).get('asset_keys',[]):
  if old!=key and old not in others:extra.append({'transformation_target_id':'asset:'+old,'operation':'remove'})
 return replace(plan,transformations=(*extra,*plan.transformations))
