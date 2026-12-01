"""Extrema of a*x*sqrt(x)+b*x+c with explicit nonnegative domain."""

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
from ..probability.common import UnsupportedCondition,line,rewrite
from .function_sign_chart import render

T=sp.Symbol('t',real=True)
KEY='radical_extrema_math_chart'
ALT='ОДЗ, знаки производной и поведение функции'


def _read(context):
 content,condition,formulas,text=read_math_markup(context,indexed=True)
 match=re.fullmatch(r'Найдите точку (?P<target>максимума|минимума) функции \ufff00\.?',text)
 if not match or len(formulas)!=1 or condition.get('asset_keys') or not formulas[0].startswith('y='):
  raise UnsupportedCondition('one complete radical extremum question is required')
 formula=formulas[0];raw=formula[2:].replace('x^{\\frac{3}{2}}','t^{3}').replace('x\\sqrt{x}','t^{3}').replace('x','t^{2}')
 parsed=LaurentParser(raw);expr=symbolic(parsed.parse());poly=sp.Poly(expr,T)
 if parsed.nonzero or poly.degree()!=3 or any(poly.nth(i)!=0 for i in (1,)) or not poly.nth(3) or not poly.nth(2):
  raise UnsupportedCondition('unsupported radical expression')
 a,b=poly.nth(3),poly.nth(2);threshold=-2*b/(3*a)
 if threshold.is_Rational is not True or threshold<=0:
  raise UnsupportedCondition('the interior stationary point must be positive and rational')
 signs=(int(sp.sign(b)),int(sp.sign(a)))
 target=match['target'];required=(1,-1) if target=='максимума' else (-1,1)
 if signs!=required:raise UnsupportedCondition('the requested interior extremum does not exist')
 return content,condition,formula,target,a,b,threshold,threshold**2,signs


def diagram_specs(context):
 *_,point,signs=_read(context)
 return (solution_diagrams.spec(KEY,render((point,),signs,domain=sp.Interval(0,sp.oo))),)


def build_context_repair_plan(context,*,generated_solution_assets=()):
 content,condition,formula,target,a,b,threshold,point,signs=_read(context)
 sections=content['sections'];ans=next((s for s in sections if s['key']=='answer'),None);solution=next((s for s in sections if s['key']=='solution'),None)
 svg=render((point,),signs,domain=sp.Interval(0,sp.oo));figure,key,changes=solution_diagrams.image(content,KEY,ALT,svg=svg,generated=generated_solution_assets)
 coefficient=sp.Rational(3,2)*a
 coefficient_text='' if coefficient==1 else '-' if coefficient==-1 else sp.latex(coefficient)
 constant=('+'+sp.latex(b)) if b>0 else sp.latex(b) if b<0 else ''
 power_form=coefficient_text+r'x^{\frac{1}{2}}'+constant
 derivative=coefficient_text+r'\sqrt{x}'+constant
 html=''
 if r'x\sqrt{x}' in formula:
  html='<p>Запишем функцию в степенном виде:</p>'+line(formula+'='+formula[2:].replace(r'x\sqrt{x}',r'x^{\frac{3}{2}}'))
 html+='<p>Найдём производную заданной функции по правилу степени:</p>'+line("y'="+power_form+'='+derivative)
 html+='<p>Найдём нуль производной:</p>'+line(derivative+'=0'+r'\iff \sqrt{x}='+sp.latex(threshold)+r'\iff x='+sp.latex(point))
 html+='<p>Определим знаки производной и изобразим поведение функции на ОДЗ:</p>'+figure
 change='с «+» на «−»' if target=='максимума' else 'с «−» на «+»'
 html+=f'<p>При <span data-inline-latex="x={escape(sp.latex(point),quote=True)}"></span> производная меняет знак {change}, поэтому это искомая точка {target}.</p>'
 html=_presentation_html(html);compared={**solution,'html':_presentation_html(solution['html'])} if solution else None
 result=format_answer(Fraction(int(point.p),int(point.q)),allow_latex_fraction=True)
 plan=solution_diagrams.repair(condition,ans,compared,result,html,(key,),changes)
 if r'\frac' in result:
  answer_html=f'<p><span data-inline-latex="{escape(result,quote=True)}"></span></p>';current=ans and _presentation_html(ans.get('html',''))==_presentation_html(answer_html)
  transformations=[t for t in plan.transformations if not t['transformation_target_id'].startswith('section:answer')]
  if not current:transformations.append(rewrite(ans,'answer','Ответ',answer_html))
  plan=replace(plan,transformations=tuple(transformations))
 canonical=f'<p>Найдите точку {target} функции <span data-inline-latex="{escape(formula,quote=True)}"></span>.</p>';extra=[]
 if _presentation_html(condition['html'])!=canonical:
  change=rewrite(condition,'condition',condition.get('title','Условие'),canonical);change['value']['asset_keys']=[];extra.append(change)
 others={k for s in sections if s.get('key')!='solution' for k in s.get('asset_keys',[])}
 for old in (solution or {}).get('asset_keys',[]):
  if old!=key and old not in others:extra.append({'transformation_target_id':'asset:'+old,'operation':'remove'})
 return replace(plan,transformations=(*extra,*plan.transformations))
