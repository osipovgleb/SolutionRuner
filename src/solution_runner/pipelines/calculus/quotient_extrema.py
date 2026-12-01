"""Exact local extrema of reviewed rational functions in task 12."""
from dataclasses import replace
from fractions import Fraction
from html import escape
import re
import sympy as sp
from ..core.content_readback import _presentation_html
from ..core.numbers import format_answer
from ..equations.expression_condition import read_math_markup
from ..equations.laurent_parser import LaurentParser
from ..equations.laurent_arithmetic import symbolic
from ..probability import solution_diagrams
from ..probability.common import UnsupportedCondition, line, rewrite
from .common import X
from .function_sign_chart import render
from . import interval_extrema

KEY='quotient_extrema_math_chart'
ALT='Знаки производной и поведение функции'


def _is_interval(context):
    _,_,_,text=read_math_markup(context,indexed=True)
    return 'значение функции' in text or text.startswith('Укажите ')


def _read(context):
    content,condition,formulas,text=read_math_markup(context,indexed=True)
    match=re.fullmatch(r'Найдите точку (максимума|минимума) функции \ufff00\.?',text)
    if not match or len(formulas)!=1 or not formulas[0].startswith('y=') or condition.get('asset_keys'):
        raise UnsupportedCondition('an explicit rational extremum question is required')
    formula=formulas[0]; raw=formula[2:]; root_fraction=re.fullmatch(r'(-?)\\frac\{x\}\{x\^\{2\}\+(\d+)\}',raw)
    if root_fraction:
        c=sp.Integer(root_fraction[2]); expr=(-1 if root_fraction[1] else 1)*X/(X**2+c)
        if c<=0: raise UnsupportedCondition('positive denominator parameter required')
        domain=sp.S.Reals
    else:
        parser=LaurentParser(raw);terms=parser.parse()
        if parser.nonzero!={'x'} or any(k not in ((),(('x',1),),(('x',-1),)) for k in terms):
            raise UnsupportedCondition('only a*x+b+c/x is supported')
        expr=symbolic(terms);root_fraction=None
        domain=sp.Union(sp.Interval.open(-sp.oo,0),sp.Interval.open(0,sp.oo))
    derivative=sp.diff(expr,X)
    numerator,denominator=sp.fraction(sp.together(derivative))
    roots=tuple(dict.fromkeys(sp.Poly(numerator,X).real_roots()))
    if not roots or any(r.is_Rational is not True or not bool(domain.contains(r)) or denominator.subs(X,r)==0 for r in roots):
        raise UnsupportedCondition('rational stationary points in the function domain are required')
    def sign_at(sample):
        if not bool(domain.contains(sample)):sample+=sp.Rational(1,7)
        value=sp.sign(derivative.subs(X,sample))
        if value not in (-1,1):raise UnsupportedCondition('derivative signs are ambiguous')
        return int(value)
    samples=(roots[0]-1,*((a+b)/2 for a,b in zip(roots,roots[1:])),roots[-1]+1)
    signs=tuple(sign_at(s) for s in samples)
    target=match[1]; wanted=(1,-1) if target=='максимума' else (-1,1)
    candidates=[r for i,r in enumerate(roots) if (signs[i],signs[i+1])==wanted]
    if len(candidates)!=1:raise UnsupportedCondition('a unique requested local extremum is required')
    return content,condition,formula,target,expr,derivative,roots,signs,candidates[0],domain,root_fraction


def diagram_specs(context):
    if _is_interval(context):return interval_extrema.diagram_specs(context)
    *_,roots,signs,point,domain,fraction=_read(context)
    return (solution_diagrams.spec(KEY,render(roots,signs,domain=domain)),)


def build_context_repair_plan(context,*,generated_solution_assets=()):
    if _is_interval(context):return interval_extrema.build_context_repair_plan(context,generated_solution_assets=generated_solution_assets)
    content,condition,formula,target,expr,derivative,roots,signs,point,domain,fraction=_read(context)
    solution=next((s for s in content['sections'] if s['key']=='solution'),None)
    ans=next((s for s in content['sections'] if s['key']=='answer'),None)
    svg=render(roots,signs,domain=domain);figure,key,assets=solution_diagrams.image(content,KEY,ALT,svg=svg,generated=generated_solution_assets)
    html=''
    if not fraction and formula[2:].startswith((r'\frac{x',r'-\frac{x')):
        html='<p>Преобразуем функцию:</p>'+line(formula+'='+sp.latex(expr))
    d=sp.latex(derivative);f=sp.latex(sp.factor(derivative))
    if fraction:
        c=fraction[2];sign='-' if fraction[1] else ''
        quotient=sign+r'\frac{(x^{2}+'+c+r')-x\cdot 2x}{(x^{2}+'+c+r')^{2}}'
        steps=quotient+'='+d
    else: steps=d
    if f!=d:steps+='='+f
    html+='<p>Найдём производную заданной функции:</p>'+line("y'="+steps)
    alternatives=r'\left[\begin{aligned}'+r'\\'.join('x&='+sp.latex(r) for r in roots)+r'\end{aligned}\right.' if len(roots)>1 else 'x='+sp.latex(roots[0])
    html+='<p>Найдём нули производной:</p>'+line(d+r'=0\iff '+alternatives)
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
    canonical=f'<p>Найдите точку {target} функции <span data-inline-latex="{escape(formula,quote=True)}"></span>.</p>'
    extra=[]
    if _presentation_html(condition['html'])!=_presentation_html(canonical):extra.append(rewrite(condition,'condition','Условие',canonical))
    others={k for s in content['sections'] if s.get('key')!='solution' for k in s.get('asset_keys',[])}
    for old in (solution or {}).get('asset_keys',[]):
        if old!=key and old not in others:extra.append({'transformation_target_id':'asset:'+old,'operation':'remove'})
    return replace(plan,transformations=(*extra,*plan.transformations))
