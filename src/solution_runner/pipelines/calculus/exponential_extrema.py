"""Find local extrema of exponential products using their polynomial factor."""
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
from .exponential_product import derivative_steps
from .function_sign_chart import render
from . import interval_extrema

KEY='exponential_extrema_math_chart';ALT='Знаки производной и поведение функции'


def _interval(context):
    _,_,_,text=read_math_markup(context,indexed=True)
    return 'значение функции' in text or text.startswith('Укажите ')


def _read(context):
    content,condition,formulas,text=read_math_markup(context,indexed=True)
    m=re.fullmatch(r'Найдите точку (максимума|минимума) функции \ufff00\.?',text)
    if not m or len(formulas)!=1 or condition.get('asset_keys'):raise UnsupportedCondition('one extremum question is required')
    first,factored,base,q=derivative_steps(formulas[0])
    roots=tuple(dict.fromkeys(sp.Poly(base,X).real_roots()))
    if not roots or any(r.is_Rational is not True for r in roots):raise UnsupportedCondition('exact rational stationary points are required')
    samples=(roots[0]-1,*((a+b)/2 for a,b in zip(roots,roots[1:])),roots[-1]+1)
    signs=tuple(int(sp.sign(base.subs(X,s))) for s in samples)
    wanted=(1,-1) if m[1]=='максимума' else (-1,1)
    points=[r for i,r in enumerate(roots) if (signs[i],signs[i+1])==wanted]
    if len(points)!=1:raise UnsupportedCondition('a unique requested extremum is required')
    return content,condition,formulas[0],m[1],first,factored,base,q,roots,signs,points[0]


def diagram_specs(context):
    if _interval(context):return interval_extrema.diagram_specs(context)
    *_,roots,signs,point=_read(context)
    return (solution_diagrams.spec(KEY,render(roots,signs)),)


def build_context_repair_plan(context,*,generated_solution_assets=()):
    if _interval(context):return interval_extrema.build_context_repair_plan(context,generated_solution_assets=generated_solution_assets)
    content,condition,formula,target,first,factored,base,q,roots,signs,point=_read(context)
    solution=next((s for s in content['sections'] if s['key']=='solution'),None);ans=next((s for s in content['sections'] if s['key']=='answer'),None)
    svg=render(roots,signs);figure,key,assets=solution_diagrams.image(content,KEY,ALT,svg=svg,generated=generated_solution_assets)
    html='<p>Найдём производную по правилу произведения:</p>'+line("y'="+first+(('='+factored) if first!=factored else ''))
    html+='<p>Показательная функция положительна при всех <span data-inline-latex="x"></span>, поэтому нули производной определяются уравнением:</p>'
    alternatives=('x='+sp.latex(roots[0]) if len(roots)==1 else r'\left[\begin{aligned}'+r'\\'.join('x&='+sp.latex(r) for r in roots)+r'\end{aligned}\right.')
    html+=line(sp.latex(sp.factor(base))+r'=0\iff '+alternatives)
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
