"""Exact endpoint and stationary-point comparison on a closed interval."""
import re
from fractions import Fraction
from html import escape
from dataclasses import replace
from copy import deepcopy
from bs4 import BeautifulSoup
import sympy as sp
from ..core.content_readback import _presentation_html
from ..core.numbers import parse_rational, format_answer
from ..equations.expression_condition import read_math_markup
from ..equations.laurent_parser import LaurentParser
from ..equations.laurent_arithmetic import symbolic
from ..probability.common import UnsupportedCondition, line, rewrite
from ..probability import solution_diagrams
from .common import X, polynomial, product_rule_step
from .function_sign_chart import render
from .exponential_product import parts as exponential_parts, derivative_steps as exponential_derivative_steps
from .logarithmic_expression import parts as logarithmic_parts, power_identity

T=sp.Symbol('t',real=True)
KEY='interval_extrema_math_chart'
ALT='Знаки производной и поведение функции на отрезке'


def _read(context):
    source_content=context['normalized_content']
    source_condition=next(s for s in source_content['sections'] if s['key']=='condition')
    source_html=source_condition.get('html','')
    prepared=context
    if 'data-inline-latex' not in source_html:
        soup=BeautifulSoup(source_html,'html.parser')
        for sup in soup.find_all('sup'):
            if sup.attrs or not re.fullmatch(r'\d+',sup.get_text()): raise UnsupportedCondition('unsupported superscript')
            sup.replace_with('^{'+sup.get_text()+'}')
        plain=' '.join(soup.get_text().replace('\xad','').split()).replace('−','-').replace('–','-')
        match=re.fullmatch(r'(Найдите (?:наименьшее|наибольшее) значение функции)\s+y\s*=\s*(.+?)\s+на отрезке\s*(\[.+?\])\.?',plain)
        if not match: raise UnsupportedCondition('unsupported plain function condition')
        formula='y='+re.sub(r'\s+','',match[2])
        prepared=deepcopy(context)
        section=next(s for s in prepared['normalized_content']['sections'] if s['key']=='condition')
        section['html']=f'<p>{match[1]} <span data-inline-latex="{escape(formula,quote=True)}"></span> на отрезке {escape(match[3])}.</p>'
    _,_,formulas,text=read_math_markup(prepared,indexed=True)
    content,condition=source_content,source_condition
    text=text.replace('\u2060','').replace('\u200b','').replace('−','-').replace('–','-')
    text=re.sub(r'^Укажите (наименьшее|наибольшее) значение ',r'Найдите \1 значение функции ',text)
    m=re.fullmatch(r'Найдите (наименьшее|наибольшее) значение функции \ufff00 на (?:отрезке|промежутке) (.+?)\.?',text)
    if not m or not formulas or ('=' in formulas[0] and not formulas[0].startswith(('y=','f(x)='))) or condition.get('asset_keys'):
        raise UnsupportedCondition('a single function and closed interval are required')
    interval=m[2]
    if interval=='\ufff01' and len(formulas)==2: interval=formulas[1]
    elif len(formulas)!=1: raise UnsupportedCondition('ambiguous interval')
    bounds=re.fullmatch(r'\[\s*(.+?)\s*;\s*(.+?)\s*\]',interval)
    if not bounds: raise UnsupportedCondition('unsupported interval')
    try:
        lo,hi=(sp.Rational(parse_rational(v.replace('−','-').replace('–','-'))) for v in bounds.groups())
    except ValueError as e: raise UnsupportedCondition('interval endpoints must be rational') from e
    if lo==hi: raise UnsupportedCondition('interval endpoints must be distinct')
    if lo>hi: lo,hi=hi,lo
    original_lo=lo
    formula=('y='+formulas[0][5:] if formulas[0].startswith('f(x)=') else formulas[0] if formulas[0].startswith('y=') else 'y='+formulas[0])
    raw=formula[2:]
    exponential_sum=raw.count('e^{')>1
    log_base_match=re.fullmatch(r'\\log_\{\(\\frac\{(\d+)\}\{(\d+)\}\)\}\((.+)\)',raw.replace(' ',''))
    exponential='e^{' in raw
    power_match=re.fullmatch(r'(\d+)\^\{(.+)\}',raw)
    logarithmic=r'\ln' in raw
    radical=r'\sqrt{x}' in raw or r'x^{\frac{3}{2}}' in raw
    simplified=None
    if exponential_sum:
        converted=re.sub(r'e\^\{(\d*)x\}',lambda m:'t^{'+(m.group(1) or '1')+'}',raw)
        parser=LaurentParser(converted);p=sp.Poly(symbolic(parser.parse()),T)
        if parser.nonzero or p.as_expr().free_symbols-{T} or p.degree()<1 or p.degree()>4:raise UnsupportedCondition('unsupported polynomial in the exponential')
        positive_roots=tuple(dict.fromkeys(r for r in sp.Poly(sp.diff(p.as_expr(),T),T).real_roots() if r>0))
        if any(r.is_Rational is not True for r in positive_roots):raise UnsupportedCondition('non-rational exponential substitution is unsupported')
        roots=tuple(sorted(sp.log(r) for r in positive_roots))
        derivative=sp.exp(X)*sp.diff(p.as_expr(),T).subs(T,sp.exp(X))
        def value(x):return sp.simplify(p.as_expr().subs(T,sp.exp(x)))
    elif log_base_match:
        base=sp.Rational(int(log_base_match.group(1)),int(log_base_match.group(2)))
        arg=polynomial(log_base_match.group(3),X)
        if base<=0 or base==1 or sp.Poly(arg,X).degree()!=2:raise UnsupportedCondition('a valid logarithm base and quadratic argument are required')
        vertex=-sp.Poly(arg,X).nth(1)/(2*sp.Poly(arg,X).nth(2))
        candidates_for_domain=[arg.subs(X,lo),arg.subs(X,hi)]
        if lo<vertex<hi:candidates_for_domain.append(arg.subs(X,vertex))
        if min(candidates_for_domain)<=0:raise UnsupportedCondition('interval extends outside the function domain')
        derivative=sp.diff(arg,X)/(arg*sp.log(base))
        roots=tuple(dict.fromkeys(r for r in sp.Poly(sp.diff(arg,X),X).real_roots() if arg.subs(X,r)>0))
        def value(x):return sp.simplify(sp.log(arg.subs(X,x),base))
    elif power_match:
        base=sp.Integer(power_match.group(1));exponent=polynomial(power_match.group(2),X)
        if base<=1 or sp.Poly(exponent,X).degree()!=2:raise UnsupportedCondition('a quadratic exponent and base greater than one are required')
        derivative=base**exponent*sp.log(base)*sp.diff(exponent,X)
        roots=tuple(dict.fromkeys(sp.Poly(sp.diff(exponent,X),X).real_roots()))
        def value(x):return sp.simplify(base**exponent.subs(X,x))
    elif logarithmic:
        expr,derivative,domain=logarithmic_parts(formula)
        if sp.Interval(lo,hi).is_subset(domain) is not True:raise UnsupportedCondition('interval extends outside the function domain')
        numerator,denominator=sp.fraction(sp.together(derivative))
        roots=tuple(dict.fromkeys(r for r in sp.Poly(numerator,X).real_roots() if bool(domain.contains(r)) and denominator.subs(X,r)!=0))
        def value(x):return sp.simplify(expr.subs(X,x))
    elif exponential:
        factor,exponent,_,base=exponential_parts(formula)
        derivative=base*sp.exp(exponent)
        roots=tuple(dict.fromkeys(sp.Poly(base,X).real_roots()))
        def value(x): return sp.simplify(factor.subs(X,x)*sp.exp(exponent.subs(X,x)))
    elif radical:
        if hi<=0: raise UnsupportedCondition('interval has no nontrivial intersection with the function domain')
        if lo<0:lo=sp.S.Zero
        expr_raw=raw.replace(r'x^{\frac{3}{2}}','t^{3}').replace(r'x\sqrt{x}','t^{3}').replace('x','t^{2}')
        parser=LaurentParser(expr_raw); p=sp.Poly(symbolic(parser.parse()),T)
        if parser.nonzero or p.degree()!=3 or p.nth(1)!=0 or not p.nth(3): raise UnsupportedCondition('unsupported radical expression')
        a,b=p.nth(3),p.nth(2); threshold=-2*b/(3*a)
        roots=(threshold**2,) if threshold>=0 else ()
        derivative=sp.Rational(3,2)*a*sp.sqrt(X)+b
        def value(x): return sp.simplify(p.as_expr().subs(T,sp.sqrt(x)))
    else:
        try:
            expr=polynomial(raw,X)
        except UnsupportedCondition:
            parser=LaurentParser(raw); terms=parser.parse()
            if parser.nonzero - {'x'} or (parser.nonzero and lo<=0<=hi) or any(power!=int(power) for term in terms for _,power in term):
                raise UnsupportedCondition('unsupported denominator or domain on the interval')
            expr=symbolic(terms)
            numerator,denominator=sp.fraction(sp.together(expr))
            if expr.free_symbols - {X} or sp.Poly(numerator,X).degree()>7 or sp.Poly(denominator,X).degree()>7: raise UnsupportedCondition('unsupported rational function')
            if parser.nonzero and (denominator==1 or (re.fullmatch(r'-?\\frac\{.+\}\{x\}',raw) and 'x' in raw[6:-3])): simplified=expr
        derivative=sp.diff(expr,X)
        if derivative==0: raise UnsupportedCondition('constant function is unsupported')
        numerator,denominator=sp.fraction(sp.together(derivative))
        roots=tuple(r for r in dict.fromkeys(sp.Poly(numerator,X).real_roots()) if denominator.subs(X,r)!=0)
        def value(x): return sp.simplify(expr.subs(X,x))
    inside=tuple(r for r in roots if lo<r<hi)
    if any(r.is_Rational is not True and not (exponential_sum and r.func==sp.log and r.args[0].is_Rational is True) for r in roots): raise UnsupportedCondition('unsupported stationary point')
    candidates=tuple(dict.fromkeys((lo,hi,*inside)))
    ordered=(lo,*inside,hi)
    discarded={}
    for left,right in zip(ordered,ordered[1:]):
        sign=sp.sign(derivative.subs(X,(left+right)/2))
        if sign not in (-1,1): raise UnsupportedCondition('unable to determine monotonicity')
        better_right=(sign==1) == (m[1]=='наибольшее')
        discarded[left if better_right else right]=right if better_right else left
    calculated=[]; skipped=[]
    for x in candidates:
        v=value(x)
        if v.is_Rational is True: calculated.append((x,v))
        elif x in discarded: skipped.append((x,discarded[x],v))
        else: raise UnsupportedCondition('a potentially optimal value is irrational or symbolic')
    if not calculated: raise UnsupportedCondition('no rational value can determine the answer')
    candidates,values=zip(*calculated)
    result=(min if m[1]=='наименьшее' else max)(values)
    return content,condition,formula,m[1],lo,hi,radical,derivative,roots,candidates,values,result,tuple(skipped),simplified,exponential,original_lo


def _diagram(data):
    _,_,_,_,lo,hi,_,derivative,roots,_,_,_,_,_,_,_=data
    points=tuple(r for r in roots if lo<r<hi)
    edges=(lo,*points,hi)
    signs=tuple(int(sp.sign(derivative.subs(X,(a+b)/2))) for a,b in zip(edges,edges[1:]))
    if any(s not in (-1,1) for s in signs): raise UnsupportedCondition('unable to determine interval signs')
    return render(points,signs,domain=sp.Interval(lo,hi))


def diagram_specs(context):
    return (solution_diagrams.spec(KEY,_diagram(_read(context))),)


def _substitution(formula, x, value=None):
    number=sp.latex(x,ln_notation=True)
    replacement=number if x.is_Integer and x>=0 else r'\left('+number+r'\right)'
    expression=formula[2:]
    def insert(match):
        before=expression[:match.start()].rstrip()
        after=expression[match.end():].lstrip()
        trig_power=re.search(r'\\(?:sin|cos|tg|tan)\^\{[^{}]+\}$',before)
        prefix=r'\cdot ' if before and not trig_power and (before[-1].isdigit() or before[-1] in '})') else ''
        suffix=r'\cdot ' if after.startswith(r'\sqrt') else ''
        return prefix+replacement+suffix
    substituted=re.sub('x',insert,expression)
    return 'y('+number+')='+substituted+(('='+sp.latex(value,ln_notation=True)) if value is not None else '')


def _substitution_line(formula, x, value, *, nonrational=False):
    if not nonrational:return line(_substitution(formula,x,value))
    simplified=sp.expand_log(value,force=True)
    latex=_substitution(formula,x,simplified)
    return f'<center><p><span data-inline-latex="{escape(latex,quote=True)}"></span> — без калькулятора это значение не посчитать и не записать в ответ.</p></center>'


def build_context_repair_plan(context,*,generated_solution_assets=()):
    data=_read(context)
    content,condition,formula,target,lo,hi,radical,derivative,roots,candidates,values,result,skipped,simplified,exponential,original_lo=data
    ans=next((s for s in content['sections'] if s['key']=='answer'),None)
    solution=next((s for s in content['sections'] if s['key']=='solution'),None)
    html=''
    identity=power_identity(formula) if r'\ln' in formula else None
    if identity:html='<p>Используем свойство логарифма:</p>'+line(identity)
    if simplified is not None:
        verb='сократим дробь' if sp.fraction(sp.together(simplified))[1]==1 else 'преобразуем функцию'
        html=f'<p>На данном отрезке <span data-inline-latex="x\\ne 0"></span>, поэтому {verb}:</p>'+line(formula+'='+sp.latex(simplified))
    if radical and r'x\sqrt{x}' in formula:
        html='<p>Запишем функцию в степенном виде:</p>'+line(formula+'='+formula[2:].replace(r'x\sqrt{x}',r'x^{\frac{3}{2}}'))
    if original_lo!=lo:
        html+=f'<p>На заданном отрезке функция определена при <span data-inline-latex="x\\in [{escape(sp.latex(lo),quote=True)};{escape(sp.latex(hi),quote=True)}]"></span>. Рассмотрим эту часть отрезка.</p>'
    factored=sp.factor(derivative)
    exponential_sum=formula.count('e^{')>1
    if exponential and not exponential_sum:
        exp_first,exp_factored,exp_base,_=exponential_derivative_steps(formula)
        dtex=sp.latex(sp.factor(exp_base))
    elif radical:
        coefficient=sp.simplify(derivative.coeff(sp.sqrt(X)))
        ctex='' if coefficient==1 else '-' if coefficient==-1 else sp.latex(coefficient)
        constant=sp.simplify(derivative-coefficient*sp.sqrt(X))
        tail=('+'+sp.latex(constant) if constant>0 else sp.latex(constant) if constant<0 else '')
        dtex=ctex+r'\sqrt{x}'+tail
        powertex=ctex+r'x^{\frac{1}{2}}'+tail
    else:
        dtex=sp.latex(derivative,ln_notation=True)
    product_step=product_rule_step(formula)
    derivative_line=(exp_first+'='+exp_factored if exponential and not exponential_sum else (powertex+'=' if radical else product_step+'=' if product_step else '')+dtex+(('='+sp.latex(factored,ln_notation=True)) if not radical and factored!=derivative else ''))
    html+='<p>Найдём производную заданной функции:</p>'+line("y'="+derivative_line)
    if exponential: html+='<p>Показательный множитель положителен, поэтому достаточно приравнять к нулю оставшийся множитель.</p>'
    if re.fullmatch(r'y=\d+\^\{.+\}',formula):html+='<p>Показательный множитель и логарифм основания положительны, поэтому производная равна нулю, когда равна нулю производная показателя степени.</p>'
    if roots:
        rootstex=('x='+sp.latex(roots[0],ln_notation=True) if len(roots)==1 else r'\left[\begin{aligned}'+r'\\'.join('x&='+sp.latex(r,ln_notation=True) for r in roots)+r'\end{aligned}\right.')
        middle=(r'\iff \sqrt{x}='+sp.latex(-constant/coefficient)) if radical else (r'\iff e^{x}='+sp.latex(sp.exp(roots[0])) if exponential_sum and len(roots)==1 else '')
        html+='<p>Найдём нули производной:</p>'+line(dtex+r'=0'+middle+r'\iff '+rootstex)
    else:
        html+='<p>Производная не обращается в нуль.</p>'
    derivation=html
    html+='<p>Подставим концы отрезка и нули производной, принадлежащие ему, в функцию:</p>'
    known=dict(zip(candidates,values))
    symbolic_values={x:v for x,_,v in skipped}
    for x in dict.fromkeys((lo,hi,*(r for r in roots if lo<r<hi))):
        html+=_substitution_line(formula,x,symbolic_values[x],nonrational=True) if x in symbolic_values else _substitution_line(formula,x,known[x])
    if skipped:
        label=('Из вычисленных значений '+('наименьшее' if target=='наименьшее' else 'наибольшее')) if len(candidates)>1 else 'Полученное числовое значение'
        html+=f'<p>{label}: <span data-inline-latex="{escape(sp.latex(result),quote=True)}"></span>.</p>'
    else:
        intro='Сравнивая полученные значения, получаем ' if len(candidates)>1 else ''
        name=('наименьшее' if target=='наименьшее' else 'наибольшее')
        html+=f'<p>{intro}{name if intro else name.capitalize()} значение функции: <span data-inline-latex="{escape(sp.latex(result),quote=True)}"></span>.</p>'
    figure,key,assets=solution_diagrams.image(content,KEY,ALT,svg=_diagram(data),generated=generated_solution_assets)
    html='<section data-content-kind="solution" data-solution-title="Решение">'+html+'</section><section data-content-kind="solution" data-solution-title="Альтернативное решение">'+derivation
    html+='<p>Определим знаки производной и изобразим поведение функции на отрезке:</p>'+figure
    ordered=(lo,*(r for r in roots if lo<r<hi),hi)
    dominated=set()
    for left,right in zip(ordered,ordered[1:]):
        sign=sp.sign(derivative.subs(X,(left+right)/2))
        dominated.add(left if (sign==1)==(target=='наибольшее') else right)
    best=tuple(x for x in ordered if x not in dominated)
    edges=tuple(x for x in best if x in (lo,hi))
    extrema=tuple(x for x in best if x not in (lo,hi))
    kind='минимума' if target=='наименьшее' else 'максимума'
    places=[]
    if extrema: places.append(('в точке ' if len(extrema)==1 else 'в точках ')+kind)
    if edges: places.append('на конце отрезка' if len(edges)==1 else 'на концах отрезка')
    action='Найдём значение функции в этой точке' if len(best)==1 else 'Сравним значения функции в этих точках'
    html+='<p>По рисунку искомое значение может достигаться '+ ' и '.join(places)+'. '+action+':</p>'
    for x in best:
        v=values[candidates.index(x)]
        html+=line(_substitution(formula,x,v))
    html+=f'<p>{"Наименьшее" if target=="наименьшее" else "Наибольшее"} значение функции на отрезке равно <span data-inline-latex="{escape(sp.latex(result),quote=True)}"></span>.</p></section>'
    html=_presentation_html(html); compared={**solution,'html':_presentation_html(solution['html'])} if solution else None
    answer=format_answer(Fraction(int(result.p),int(result.q)),allow_latex_fraction=True)
    plan=solution_diagrams.repair(condition,ans,compared,answer,html,(key,),assets)
    if r'\frac' in answer:
        answer_html=f'<p><span data-inline-latex="{escape(answer,quote=True)}"></span></p>'
        changes=[t for t in plan.transformations if not t['transformation_target_id'].startswith('section:answer')]
        if not ans or _presentation_html(ans.get('html',''))!=_presentation_html(answer_html): changes.append(rewrite(ans,'answer','Ответ',answer_html))
        plan=replace(plan,transformations=tuple(changes))
    canonical=f'<p>Найдите {target} значение функции <span data-inline-latex="{escape(formula,quote=True)}"></span> на отрезке <span data-inline-latex="[{escape(sp.latex(original_lo),quote=True)};{escape(sp.latex(hi),quote=True)}]"></span>.</p>'
    if _presentation_html(condition['html'])!=_presentation_html(canonical):
        plan=replace(plan,transformations=(rewrite(condition,'condition','Условие',canonical),*plan.transformations))
    other_keys={k for s in content['sections'] if s.get('key')!='solution' for k in s.get('asset_keys',[])}
    old_assets=tuple({'transformation_target_id':'asset:'+old,'operation':'remove'} for old in (solution or {}).get('asset_keys',[]) if old!=key and old not in other_keys)
    if old_assets:
        plan=replace(plan,transformations=(*old_assets,*plan.transformations))
    return plan
