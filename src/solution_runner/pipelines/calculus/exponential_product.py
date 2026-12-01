"""Product of a polynomial and an exponential with an affine exponent."""
import re
import sympy as sp
from .common import X, polynomial
from ..probability.common import UnsupportedCondition


def parts(formula):
    if not formula.startswith('y='):raise UnsupportedCondition('a function assignment is required')
    raw=formula[2:]
    m=re.fullmatch(r'(.*?)e\^\{([^{}]+)\}(.*)',raw)
    if not m:raise UnsupportedCondition('an exponential product is required')
    before,exponent,after=m.groups()
    if before and after:raise UnsupportedCondition('a single polynomial factor is required')
    factor=(before or after).strip().removeprefix(r'\cdot').removesuffix(r'\cdot').strip()
    if not factor:raise UnsupportedCondition('a polynomial factor is required')
    p=polynomial(factor,X); q=polynomial(exponent,X)
    if sp.Poly(p,X).degree()>2 or sp.Poly(q,X).degree()!=1:
        raise UnsupportedCondition('quadratic factor and affine exponent are required')
    slope=sp.diff(q,X); base=sp.diff(p,X)+slope*p
    if base==0:raise UnsupportedCondition('nonconstant function is required')
    return p,q,slope,base


def derivative_steps(formula):
    p,q,slope,base=parts(formula)
    ptex=sp.latex(p);dtex=sp.latex(sp.diff(p,X)); qtex=sp.latex(q)
    term=('+' if slope>0 else '-')+(('' if abs(slope)==1 else sp.latex(abs(slope))+r'\cdot ') + r'\left('+ptex+r'\right)')
    first=r'\left('+dtex+term+r'\right)e^{'+qtex+'}'
    factored=sp.latex(sp.factor(base)*sp.exp(q))
    return first,factored,base,q
