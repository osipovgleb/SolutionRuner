"""Exact trigonometric extrema on a bounded interval."""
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
from .common import X
from .function_sign_chart import render
from .interval_extrema import _substitution,_substitution_line

KEY='trigonometric_interval_math_chart';ALT='Знаки производной и поведение функции на отрезке'


def _exact_lower_bound(expression):
 """Find a strict rational lower bound using standard bounds for constants."""
 lower=sp.expand(expression);bounds=[]
 ranges=((sp.pi,sp.Rational(3),sp.Rational(22,7)),(sp.sqrt(2),sp.Rational(1),sp.Rational(2)),(sp.sqrt(3),sp.Rational(1),sp.Rational(2)))
 for constant,lo,hi in ranges:
  coefficient=lower.coeff(constant)
  if coefficient==0:continue
  if coefficient.has(constant):return None
  positive=coefficient.is_positive
  if positive is None and not coefficient.is_negative:return None
  bound=lo if positive else hi
  lower=sp.expand(lower.subs(constant,bound))
  bounds.append((constant,bound,bool(positive)))
 if not bounds or not lower.is_Rational:return None
 return lower,tuple(bounds)


def _positive_by_exact_bounds(expression):
 bound=_exact_lower_bound(expression)
 return bound is not None and bound[0]>=0


def _comparison_column(value,result,target):
 """Show sufficient inequalities, with the first bound substituted explicitly."""
 difference=sp.expand(value-result if target=='наименьшее' else result-value)
 _,bounds=_exact_lower_bound(difference)
 relation='<' if target=='наименьшее' else '>'
 result_tex=sp.latex(result)
 def row(rhs):return result_tex+'&'+relation+' '+rhs
 rows=[row(sp.latex(value))]
 current=value
 if bounds[0][0]==sp.pi:
  _,bound,greater=bounds[0]
  rows.append(row(sp.latex(current).replace(r'\pi',r'\left('+sp.latex(bound)+r'\right)')))
  current=sp.expand(current.subs(sp.pi,bound))
  rows.append(row(sp.latex(current)))
  explanation=r'\pi\approx 3{,}14>3' if greater and bound==3 else sp.latex(sp.pi)+('>' if greater else '<')+sp.latex(bound)
 else:explanation=None
 remaining=sp.expand(current-result if target=='наименьшее' else result-current)
 radical=None
 for n in (2,3):
  c=remaining.coeff(sp.sqrt(n));constant=sp.expand(remaining-c*sp.sqrt(n))
  if c.is_Rational and c<0 and constant.is_Rational and constant>0:
   radical=(n,-c,constant);break
 if radical:
  n,c,a=radical
  rows.append(sp.latex(c*sp.sqrt(n))+'&<'+sp.latex(a))
  rows.append(sp.latex(c**2)+r'\cdot '+str(n)+'&<'+sp.latex(a**2))
  rows.append(sp.latex(c**2*n)+'&<'+sp.latex(a**2))
 else:
  rest=bounds[(1 if bounds[0][0]==sp.pi else 0):]
  extra=r',\quad '.join(sp.latex(c)+('>' if greater else '<')+sp.latex(b) for c,b,greater in rest)
  if extra:explanation=(explanation+r',\quad ' if explanation else '')+extra
  for constant,bound,_ in rest:
   current=sp.expand(current.subs(constant,bound))
   rows.append(row(sp.latex(current)))
 return explanation,r'\begin{aligned}'+r'\\'.join(rows)+r'\end{aligned}'


def _parse(raw):
 raw=raw.replace(' ','').replace('−','-').replace('–','-').replace('π',r'\pi').replace(r'\left','').replace(r'\right','')
 fraction=re.fullmatch(r'\\frac\{1\}\{(.+)\}',raw)
 if fraction:return 1/_parse(fraction.group(1))
 for old,new in [(r'\sin^{2}x','(s)^{2}'),(r'\cos^{2}x','(c)^{2}'),(r'\sinx','s'),(r'\cosx','c'),(r'\tgx','t'),(r'\tanx','t'),(r'\sqrt{2}','r'),(r'\sqrt{3}','u'),(r'\pi','p')]:raw=raw.replace(old,new)
 parser=LaurentParser(raw); terms=parser.parse()
 if parser.nonzero-{'p','r','u'}:raise UnsupportedCondition('unsupported variable denominator')
 symbols={sp.Symbol(k,real=True):v for k,v in {'s':sp.sin(X),'c':sp.cos(X),'t':sp.tan(X),'p':sp.pi,'r':sp.sqrt(2),'u':sp.sqrt(3)}.items()}
 result=symbolic(terms).subs(symbols)
 if result.free_symbols-{X}:raise UnsupportedCondition('unsupported trigonometric expression')
 return result


def _read(context):
 content,condition,formulas,text=read_math_markup(context,indexed=True)
 text=text.replace('−','-').replace('–','-').replace('\u2060','').replace('\u200b','')
 m=re.fullmatch(r'Найдите (наименьшее|наибольшее) значение функции \ufff00 на отрезке (.+?)\.?',text)
 if not m or not formulas or not formulas[0].startswith('y=') or condition.get('asset_keys'):raise UnsupportedCondition('one interval extremum question is required')
 interval=formulas[1] if m[2]=='\ufff01' and len(formulas)==2 else m[2] if len(formulas)==1 else None
 if interval is None:raise UnsupportedCondition('ambiguous interval')
 interval=interval.replace(r'\left','').replace(r'\right','').rstrip('.')
 bounds=re.fullmatch(r'\[\s*(.+?)\s*;\s*(.+?)\s*\]',interval)
 if not bounds:
  bounds=re.fullmatch(r'\[\s*([+-]?\d+)\s*,\s*(\\frac\{.+\}\{.+\})\s*\]',interval)
 if not bounds:raise UnsupportedCondition('unsupported interval notation')
 lo,hi=(_parse(v) for v in bounds.groups())
 if lo.free_symbols or hi.free_symbols or (lo<hi) is not sp.S.true:raise UnsupportedCondition('ordered exact constant endpoints are required')
 expr=_parse(formulas[0][2:]); derivative=sp.diff(expr,X)
 denominator=sp.denom(sp.together(expr))
 if denominator.has(X) and sp.solveset(denominator,X,domain=sp.Interval(lo,hi)) is not sp.S.EmptySet:raise UnsupportedCondition('the interval crosses a denominator zero')
 if expr.has(sp.tan):
  poles=sp.solveset(sp.cos(X),X,domain=sp.Interval(lo,hi))
  if poles is not sp.S.EmptySet:raise UnsupportedCondition('the interval crosses a discontinuity')
 solutions=sp.solveset(derivative,X,domain=sp.Interval.open(lo,hi))
 if solutions is sp.S.EmptySet:roots=()
 elif isinstance(solutions,sp.FiniteSet):roots=tuple(sorted(solutions))
 else:raise UnsupportedCondition('stationary points are not exactly resolved')
 if len(roots)>8 or any(not (r.is_Rational or (r/sp.pi).is_Rational) for r in roots):raise UnsupportedCondition('unsupported exact stationary point')
 ordered=(lo,*roots,hi)
 signs=[];discarded={}
 for a,b in zip(ordered,ordered[1:]):
  sample=(a+b)/2;sign=sp.sign(sp.simplify(derivative.subs(X,sample)))
  if sign not in (-1,1):raise UnsupportedCondition('unresolved derivative sign')
  signs.append(int(sign));better_right=(sign==1)==(m[1]=='наибольшее');discarded[a if better_right else b]=b if better_right else a
 candidates=tuple(dict.fromkeys((lo,hi,*roots)));calculated=[];nonrational=[];skipped=[]
 for x in candidates:
  v=sp.simplify(expr.subs(X,x))
  if v.is_Rational:calculated.append((x,v))
  else:nonrational.append((x,v))
 if not calculated:raise UnsupportedCondition('no rational result is available')
 candidates,values=zip(*calculated);result=(min if m[1]=='наименьшее' else max)(values)
 reference=candidates[values.index(result)]
 for x,v in nonrational:
  if x in discarded:skipped.append((x,discarded[x],v,False))
  else:
   difference=v-result if m[1]=='наименьшее' else result-v
   if not _positive_by_exact_bounds(difference):raise UnsupportedCondition('a potentially optimal value is not rational')
   skipped.append((x,reference,v,True))
 return content,condition,formulas[0],m[1],lo,hi,derivative,roots,tuple(signs),candidates,values,result,tuple(skipped)


def _chart(data):
 _,_,_,_,lo,hi,_,roots,signs,*_=data
 return render(roots,signs,domain=sp.Interval(lo,hi))


def diagram_specs(context):return (solution_diagrams.spec(KEY,_chart(_read(context))),)


def _stationary_equation(derivative,roots,lo,hi):
 d=sp.latex(derivative)
 rootstex='x='+sp.latex(roots[0]) if len(roots)==1 else r'\left[\begin{aligned}'+r'\\'.join('x&='+sp.latex(r) for r in roots)+r'\end{aligned}\right.'
 interval=r'x\in['+sp.latex(lo)+';'+sp.latex(hi)+']'
 tangent_square=sp.tan(X)**2
 coefficient=sp.expand(derivative).coeff(tangent_square)
 if coefficient and not coefficient.has(X):
  rest=sp.simplify(derivative-coefficient*tangent_square)
  value=sp.simplify(-rest/coefficient)
  if not rest.has(X) and value==0:
   return d+r'=0\iff \tan x=0\iff x=\pi k,\quad k\in\mathbb{Z}'+r'\overset{'+interval+r'}{\iff}'+rootstex
  if not rest.has(X) and value.is_positive:
   tangent=sp.sqrt(value);angle=sp.simplify(sp.atan(tangent))
   if (angle/sp.pi).is_Rational:
    a=sp.latex(angle)
    general=r'\left[\begin{aligned}x&='+a+r'+\pi k\\x&=-'+a+r'+\pi k\end{aligned}\right.'
    return d+r'=0\iff \tan^{2}x='+sp.latex(value)+r'\iff \tan x=\pm '+sp.latex(tangent)+r'\iff '+general+r',\quad k\in\mathbb{Z}'+r'\overset{'+interval+r'}{\iff}'+rootstex
 for func,tex in ((sp.sin,r'\sin x'),(sp.cos,r'\cos x'),(sp.tan,r'\tan x')):
  term=func(X);coefficient=derivative.coeff(term);rest=sp.simplify(derivative-coefficient*term)
  if not coefficient or coefficient.has(X) or rest.has(X):continue
  value=sp.simplify(-rest/coefficient)
  angle=sp.simplify({sp.sin:sp.asin,sp.cos:sp.acos,sp.tan:sp.atan}[func](value))
  if angle.has(sp.asin,sp.acos,sp.atan) or not (angle/sp.pi).is_Rational:break
  a=sp.latex(angle)
  if func==sp.cos: general=r'\left[\begin{aligned}x&='+a+r'+2\pi k\\x&=-'+a+r'+2\pi k\end{aligned}\right.'
  elif func==sp.sin: general=r'\left[\begin{aligned}x&='+a+r'+2\pi k\\x&='+sp.latex(sp.simplify(sp.pi-angle))+r'+2\pi k\end{aligned}\right.'
  else:general='x='+a+r'+\pi k'
  return d+r'=0\iff '+tex+'='+sp.latex(value)+r'\iff '+general+r',\quad k\in\mathbb{Z}'+r'\overset{'+interval+r'}{\iff}'+rootstex
 return d+r'=0\iff '+rootstex


def build_context_repair_plan(context,*,generated_solution_assets=()):
 data=_read(context);content,condition,formula,target,lo,hi,derivative,roots,signs,candidates,values,result,skipped=data
 ans=next((s for s in content['sections'] if s['key']=='answer'),None);solution=next((s for s in content['sections'] if s['key']=='solution'),None)
 figure,key,assets=solution_diagrams.image(content,KEY,ALT,svg=_chart(data),generated=generated_solution_assets)
 d=sp.latex(derivative)
 derivation='<p>Найдём производную заданной функции:</p>'+line("y'="+d)
 if roots:
  derivation+='<p>Найдём нули производной внутри отрезка:</p>'+line(_stationary_equation(derivative,roots,lo,hi))
 else:derivation+='<p>Внутри отрезка производная не обращается в нуль.</p>'
 html=derivation
 html+='<p>Подставим концы отрезка и нули производной, принадлежащие ему, в функцию:</p>'
 known=dict(zip(candidates,values))
 symbolic_values={x:v for x,_,v,_ in skipped}
 compared_values={x:ref for x,ref,_,compared in skipped if compared}
 for x in dict.fromkeys((lo,hi,*roots)):
  html+=_substitution_line(formula,x,symbolic_values[x],nonrational=True) if x in symbolic_values else _substitution_line(formula,x,known[x])
 if skipped:
  label=('Из вычисленных значений '+('наименьшее' if target=='наименьшее' else 'наибольшее')) if len(candidates)>1 else 'Полученное числовое значение'
  html+=f'<p>{label}: <span data-inline-latex="{escape(sp.latex(result),quote=True)}"></span>.</p>'
 else:html+=f'<p>Искомое значение функции равно <span data-inline-latex="{escape(sp.latex(result),quote=True)}"></span>.</p>'
 html='<section data-content-kind="solution" data-solution-title="Решение">'+html+'</section><section data-content-kind="solution" data-solution-title="Альтернативное решение">'+derivation
 html+='<p>Определим знаки производной и изобразим поведение функции на отрезке:</p>'+figure
 ordered=(lo,*roots,hi);dominated=set()
 for (a,b),sign in zip(zip(ordered,ordered[1:]),signs):dominated.add(a if (sign==1)==(target=='наибольшее') else b)
 best=tuple(x for x in ordered if x not in dominated);edge=[x for x in best if x in (lo,hi)];extreme=[x for x in best if x not in (lo,hi)]
 kind='минимума' if target=='наименьшее' else 'максимума';places=[]
 if extreme:places.append(('в точке ' if len(extreme)==1 else 'в точках ')+kind)
 if edge:places.append('на конце отрезка' if len(edge)==1 else 'на концах отрезка')
 action='Найдём значение функции в этой точке' if len(best)==1 else 'Сравним значения функции в этих точках'
 html+='<p>По рисунку искомое значение может достигаться '+' и '.join(places)+'. '+action+':</p>'
 for x in best:
  if x in known:html+=line(_substitution(formula,x,known[x]))
 for x in best:
  if x in compared_values:
   ref=compared_values[x];value=symbolic_values[x]
   html+=line(_substitution(formula,x,value))
   explanation,column=_comparison_column(value,result,target)
   html+='<p>Сравним значения. Достаточно проверить более строгое неравенство'+(', учитывая '+f'<span data-inline-latex="{escape(explanation,quote=True)}"></span>' if explanation else '')+':</p>'+line(column)
   relation='>' if target=='наименьшее' else '<'
   html+='<p>Следовательно,</p>'+line('y('+sp.latex(x)+')'+relation+'y('+sp.latex(ref)+')='+sp.latex(result))
 html+=f'<p>Искомое значение функции равно <span data-inline-latex="{escape(sp.latex(result),quote=True)}"></span>.</p></section>'
 html=_presentation_html(html.replace(r'\tan',r'\operatorname{tg}'));compared={**solution,'html':_presentation_html(solution['html'])} if solution else None
 answer=format_answer(Fraction(int(result.p),int(result.q)),allow_latex_fraction=True)
 plan=solution_diagrams.repair(condition,ans,compared,answer,html,(key,),assets)
 if r'\frac' in answer:
  answer_html=f'<p><span data-inline-latex="{escape(answer,quote=True)}"></span></p>';changes=[t for t in plan.transformations if not t['transformation_target_id'].startswith('section:answer')]
  if not ans or _presentation_html(ans.get('html',''))!=_presentation_html(answer_html):changes.append(rewrite(ans,'answer','Ответ',answer_html))
  plan=replace(plan,transformations=tuple(changes))
 canonical=f'<p>Найдите {target} значение функции <span data-inline-latex="{escape(formula,quote=True)}"></span> на отрезке <span data-inline-latex="[{escape(sp.latex(lo),quote=True)};{escape(sp.latex(hi),quote=True)}]"></span>.</p>';extra=[]
 if _presentation_html(condition['html'])!=_presentation_html(canonical):extra.append(rewrite(condition,'condition','Условие',canonical))
 others={k for s in content['sections'] if s.get('key')!='solution' for k in s.get('asset_keys',[])}
 for old in (solution or {}).get('asset_keys',[]):
  if old!=key and old not in others:extra.append({'transformation_target_id':'asset:'+old,'operation':'remove'})
 return replace(plan,transformations=(*extra,*plan.transformations))
