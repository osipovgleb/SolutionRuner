"""Exact polynomial extrema, alternative roots and generated shared sign charts."""

from dataclasses import dataclass, replace
from fractions import Fraction
from html import escape
import re

import sympy as sp

from ..core.content_readback import _presentation_html
from ..core.numbers import format_answer
from ..equations.expression_condition import read_math_markup
from ..probability import solution_diagrams
from ..probability.common import UnsupportedCondition,line,rewrite
from .common import X,answer,polynomial,product_rule_step
from .function_sign_chart import render

KEY="polynomial_extrema_math_chart"
ALT="Знаки производной и поведение функции в найденных критических точках"


@dataclass(frozen=True)
class Analysis:
    expression: object
    derivative: object
    roots: tuple
    signs: tuple
    point: object
    target: str
    formula: str


def _read(context):
    content,condition,formulas,text=read_math_markup(context,indexed=True)
    match=re.fullmatch(r"Найдите точку (?P<target>максимума|минимума) функции \ufff00\.?",text)
    if not match or len(formulas)!=1 or condition.get("asset_keys"):
        raise UnsupportedCondition("one complete polynomial extremum question is required")
    formula=('y='+formulas[0][5:] if formulas[0].startswith('f(x)=') else formulas[0])
    if not formula.startswith("y="):
        raise UnsupportedCondition("the function must be explicitly defined as y=...")
    expression=polynomial(formula[2:],X)
    poly=sp.Poly(expression,X)
    if poly.degree()<2:
        raise UnsupportedCondition("a non-linear polynomial is required")
    derivative=sp.diff(expression,X)
    roots=tuple(dict.fromkeys(sp.Poly(derivative,X).real_roots()))
    if not roots:
        raise UnsupportedCondition("the derivative has no real zeros")
    samples=(roots[0]-1,*((a+b)/2 for a,b in zip(roots,roots[1:])),roots[-1]+1)
    signs=tuple(int(sp.sign(derivative.subs(X,p))) for p in samples)
    maximum=match['target']=="максимума"
    points=[r for i,r in enumerate(roots) if (signs[i],signs[i+1])==((1,-1) if maximum else (-1,1))]
    if len(points)!=1:
        raise UnsupportedCondition("the requested extremum must be unique")
    return content,condition,Analysis(expression,derivative,roots,signs,points[0],match['target'],formula)


def diagram_specs(context):
    _,_,a=_read(context)
    return (solution_diagrams.spec(KEY,render(a.roots,a.signs)),)


def _squared_cubic_steps(a):
    match=re.fullmatch(r'y=\((.+)\)\^\{2\}',a.formula)
    if not match:
        return None
    inner=polynomial(match.group(1),X)
    linear,remainder=sp.div(inner,X**2+1,X)
    inner_derivative=sp.diff(inner,X)
    discriminant=sp.discriminant(inner_derivative,X)
    if remainder!=0 or sp.Poly(linear,X).degree()!=1 or sp.Poly(inner_derivative,X).LC()<=0 or discriminant>=0:
        return None
    inner_tex=sp.latex(inner)
    linear_tex=sp.latex(linear)
    outer=r'2\left('+inner_tex+r'\right)\left('+sp.latex(sp.diff(inner,X))+r'\right)'
    grouped=r'2\left(x^{2}\left('+linear_tex+r'\right)+\left('+linear_tex+r'\right)\right)\left('+sp.latex(sp.diff(inner,X))+r'\right)'
    return [outer,grouped,sp.latex(sp.factor(a.derivative))],discriminant


def build_context_repair_plan(context,*,generated_solution_assets=()):
    content,condition,a=_read(context)
    sections=content['sections'];ans=next((s for s in sections if s['key']=='answer'),None)
    solution=next((s for s in sections if s['key']=='solution'),None)
    svg=render(a.roots,a.signs)
    figure,key,changes=solution_diagrams.image(content,KEY,ALT,svg=svg,generated=generated_solution_assets)
    derivative=sp.latex(a.derivative)
    poly=sp.Poly(a.derivative,X);lead=poly.LC()
    squared_cubic=_squared_cubic_steps(a)
    if squared_cubic:
        steps,discriminant=squared_cubic
        factored=steps[-1]
    elif poly.degree()==2 and len(a.roots)==2:
        coefficient="" if lead==1 else "-" if lead==-1 else sp.latex(lead)
        factors=[]
        for root in a.roots:
            term="x" if root==0 else "x+"+sp.latex(-root) if root<0 else "x-"+sp.latex(root)
            factors.append("x" if root==0 else r"\left("+term+r"\right)")
        factored=coefficient+"".join(sorted(factors,key=lambda f:f!="x"))
        steps=[derivative,factored]
    else:
        factored=sp.latex(sp.factor(a.derivative))
        steps=[derivative,factored]
    product_step=product_rule_step(a.formula)
    if product_step: steps.insert(0,product_step)
    html="<p>Найдём производную заданной функции:</p>"+line("y'="+"=".join(s for i,s in enumerate(steps) if i==0 or s!=steps[i-1]))
    roots=("x="+sp.latex(a.roots[0]) if len(a.roots)==1 else r"\left[\begin{aligned}"+r"\\".join("x&="+sp.latex(r) for r in a.roots)+r"\end{aligned}\right.")
    if squared_cubic:
        html+=f'<p>Множитель <span data-inline-latex="x^{{2}}+1"></span> положителен при всех <span data-inline-latex="x"></span>. Дискриминант другого квадратного множителя равен <span data-inline-latex="{escape(sp.latex(discriminant),quote=True)}"></span>, а его старший коэффициент положителен, поэтому он тоже положителен.</p>'
    html+="<p>Найдём нули производной:</p>"+line(factored+r"=0\iff "+roots)
    html+="<p>Определим знаки производной и изобразим поведение функции:</p>"+figure
    change="с «+» на «−»" if a.target=="максимума" else "с «−» на «+»"
    html+=f'<p>При <span data-inline-latex="x={escape(sp.latex(a.point),quote=True)}"></span> производная меняет знак {change}, поэтому это искомая точка {a.target}.</p>'
    html=_presentation_html(html)
    compared={**solution,"html":_presentation_html(solution['html'])} if solution else None
    result=format_answer(Fraction(int(a.point.p),int(a.point.q)),allow_latex_fraction=True)
    plan=solution_diagrams.repair(condition,ans,compared,result,html,(key,),changes)
    if r"\frac" in result:
        answer_html=f'<p><span data-inline-latex="{escape(result,quote=True)}"></span></p>'
        current=ans and _presentation_html(ans.get('html',''))==_presentation_html(answer_html)
        transformations=[t for t in plan.transformations if not t['transformation_target_id'].startswith('section:answer')]
        if not current:
            transformations.append(rewrite(ans,'answer','Ответ',answer_html))
        plan=replace(plan,transformations=tuple(transformations))
    canonical=f'<p>Найдите точку {a.target} функции <span data-inline-latex="{escape(a.formula,quote=True)}"></span>.</p>'
    extra=[]
    if _presentation_html(condition['html'])!=canonical:
        change=rewrite(condition,"condition",condition.get('title','Условие'),canonical)
        change['value']['asset_keys']=[];extra.append(change)
    other_keys={k for s in sections if s.get('key')!='solution' for k in s.get('asset_keys',[])}
    for old in (solution or {}).get('asset_keys',[]):
        if old!=key and old not in other_keys:
            extra.append({'transformation_target_id':'asset:'+old,'operation':'remove'})
    return replace(plan,transformations=(*extra,*plan.transformations))
