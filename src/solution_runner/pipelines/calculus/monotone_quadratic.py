"""Extrema of a monotone outer function applied to a quadratic."""
from dataclasses import replace
from fractions import Fraction
from html import escape
import re
import sympy as sp
from ..core.content_readback import _presentation_html
from ..core.numbers import format_answer,parse_rational
from ..equations.expression_condition import read_math_markup
from ..probability.common import UnsupportedCondition,line,rewrite,finish
from .common import X,polynomial
from .interval_extrema import _substitution
from . import interval_extrema


def _group(raw,start,left,right):
 if start>=len(raw) or raw[start]!=left:raise UnsupportedCondition('missing expression group')
 depth=0
 for i in range(start,len(raw)):
  if raw[i]==left:depth+=1
  elif raw[i]==right:
   depth-=1
   if not depth:return raw[start+1:i],raw[i+1:]
 raise UnsupportedCondition('unterminated expression group')


def _read(context):
 content,condition,formulas,text=read_math_markup(context,indexed=True)
 m=re.fullmatch(r'Найдите (?:(точку) (максимума|минимума)|(наибольшее|наименьшее) значение) функции \ufff00\.?',text)
 if not m or len(formulas)!=1 or condition.get('asset_keys'):raise UnsupportedCondition('one unrestricted extremum question required')
 formula=formulas[0] if formulas[0].startswith('y=') else 'y='+formulas[0][5:] if formulas[0].startswith('f(x)=') else None
 if formula is None:raise UnsupportedCondition('a function assignment is required')
 raw=formula[2:].replace(' ','');base=None
 if raw.startswith(r'\sqrt{'):
  inner,tail=_group(raw,5,'{','}');kind='квадратного корня';outer='sqrt'
 elif raw.startswith(r'\log_'):
  prefix=re.match(r'\\log_(?:\{(\d+)\}|(\d+))',raw)
  if prefix:base=sp.Integer(prefix.group(1) or prefix.group(2));end=prefix.end()
  elif raw.startswith(r'\log_{'):
   base_raw,rest=_group(raw,5,'{','}');end=len(raw)-len(rest)
   try:base=sp.Rational(parse_rational(base_raw.strip('()')))
   except ValueError as e:raise UnsupportedCondition('exact logarithm base required') from e
  else:raise UnsupportedCondition('exact logarithm base required')
  if base<=0 or base==1:raise UnsupportedCondition('invalid logarithm base')
  inner,tail=_group(raw,end,'(',')');kind='логарифма';outer='log'
 else:
  prefix=re.match(r'(\d+)\^',raw)
  if not prefix:raise UnsupportedCondition('unsupported outer function')
  base=sp.Integer(prefix.group(1))
  if base<=1:raise UnsupportedCondition('an increasing exponential is required')
  inner,tail=_group(raw,prefix.end(),'{','}');kind='показательная';outer='exp'
 offset=polynomial(tail,X) if tail else sp.S.Zero
 if offset.free_symbols:raise UnsupportedCondition('only constant exterior shifts are supported')
 q=polynomial(inner,X);poly=sp.Poly(q,X)
 if poly.degree()!=2:raise UnsupportedCondition('quadratic inner expression required')
 a,b,_=poly.all_coeffs();point=-b/(2*a);inner_value=sp.simplify(q.subs(X,point))
 minimum=m[2]=='минимума' or m[3]=='наименьшее'
 increasing=outer!='log' or base>1
 if (a>0)!=(minimum==increasing):raise UnsupportedCondition('the requested extremum is not attained at the vertex')
 if outer=='sqrt':
  if inner_value<0:raise UnsupportedCondition('vertex is outside the square root domain')
  value=sp.sqrt(inner_value)+offset
 elif outer=='log':
  if inner_value<=0:raise UnsupportedCondition('vertex is outside the logarithm domain')
  value=sp.expand_log(sp.log(inner_value,base),force=True)+offset
 else:value=base**inner_value+offset
 value=sp.simplify(value)
 result=point if m[1] else value
 if result.is_Rational is not True:raise UnsupportedCondition('exact rational result is required')
 return content,condition,formula,m[1],m[2] or m[3],q,a,b,point,inner_value,result,kind,increasing


def diagram_specs(context):
 _,_,_,text=read_math_markup(context,indexed=True)
 return interval_extrema.diagram_specs(context) if 'на отрезке' in text else ()


def build_context_repair_plan(context,*,generated_solution_assets=()):
 _,_,_,text=read_math_markup(context,indexed=True)
 if 'на отрезке' in text:return interval_extrema.build_context_repair_plan(context,generated_solution_assets=generated_solution_assets)
 content,condition,formula,is_point,target,q,a,b,point,inner_value,result,kind,increasing=_read(context)
 ans=next((s for s in content['sections'] if s['key']=='answer'),None);solution=next((s for s in content['sections'] if s['key']=='solution'),None)
 min_case=target in ('минимума','наименьшее');extremum='минимум' if min_case==increasing else 'максимум'
 outer_name='Показательная функция' if kind=='показательная' else 'Функция '+kind
 html=f'<p>{outer_name} {"возрастает" if increasing else "убывает"}, поэтому достаточно найти {extremum} выражения, стоящего внутри неё.</p>'
 numerator,denominator=-b,2*a
 if denominator<0:numerator,denominator=-numerator,-denominator
 fraction=('-' if numerator<0 else '')+r'\frac{'+sp.latex(abs(numerator))+'}{'+sp.latex(denominator)+'}'
 html+='<p>Найдём абсциссу вершины квадратного трёхчлена:</p>'+line(r'x=-\frac{b}{2a}='+fraction+'='+sp.latex(point))
 if is_point:
  html+=f'<p>В этой точке функция определена и достигает искомого {"минимума" if min_case else "максимума"}.</p>'
 else:
  html+='<p>Найдём значение функции в полученной точке:</p>'+line(_substitution(formula,point,result))
  html+=f'<p>Это и есть {"наименьшее" if min_case else "наибольшее"} значение функции.</p>'
 html=_presentation_html(html);compared={**solution,'html':_presentation_html(solution['html'])} if solution else None
 answer=format_answer(Fraction(int(result.p),int(result.q)),allow_latex_fraction=True)
 plan=finish(condition,ans,compared,answer,html)
 if r'\frac' in answer:
  answer_html=f'<p><span data-inline-latex="{escape(answer,quote=True)}"></span></p>'
  changes=[t for t in plan.transformations if not t['transformation_target_id'].startswith('section:answer')]
  if not ans or _presentation_html(ans.get('html',''))!=_presentation_html(answer_html):changes.append(rewrite(ans,'answer','Ответ',answer_html))
  plan=replace(plan,transformations=tuple(changes))
 text=('точку '+target if is_point else target+' значение')
 canonical=f'<p>Найдите {text} функции <span data-inline-latex="{escape(formula,quote=True)}"></span>.</p>';extra=[]
 if _presentation_html(condition['html'])!=_presentation_html(canonical):extra.append(rewrite(condition,'condition','Условие',canonical))
 others={k for s in content['sections'] if s.get('key')!='solution' for k in s.get('asset_keys',[])}
 for old in (solution or {}).get('asset_keys',[]):
  if old not in others:extra.append({'transformation_target_id':'asset:'+old,'operation':'remove'})
 return replace(plan,transformations=(*extra,*plan.transformations))
