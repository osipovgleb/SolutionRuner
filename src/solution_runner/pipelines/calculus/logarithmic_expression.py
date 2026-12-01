"""Read a polynomial plus one logarithm with a reviewed affine argument."""
import re
import sympy as sp
from .common import X,polynomial
from ..probability.common import UnsupportedCondition


def power_identity(formula):
 match=re.search(r'\\ln\s*\(([^()]*)\)\^\{([1-9]\d*)\}',formula)
 if not match:return None
 left,right=(r'\left|',r'\right|') if int(match.group(2))%2==0 else (r'\left(',r'\right)')
 return match.group(0)+'='+match.group(2)+r'\ln'+left+match.group(1)+right


def parts(formula):
 if not formula.startswith('y='):raise UnsupportedCondition('a function assignment is required')
 raw=formula[2:].replace(' ','')
 lm=re.search(r'\\ln(?:\(([^()]*)\)|(x))(?:\^\{([1-9]\d*)\})?',raw)
 if not lm or raw.count(r'\ln')!=1:raise UnsupportedCondition('one logarithm of an affine expression is required')
 before=raw[:lm.start()];after=raw[lm.end():]
 coeffmatch=re.search(r'([+-]?)(\d*)$',before)
 sign,digits=coeffmatch.groups();prefix=before[:coeffmatch.start()]
 coefficient=sp.Integer(digits or 1)*(-1 if sign=='-' else 1)
 if not sign and prefix:raise UnsupportedCondition('ambiguous logarithm coefficient')
 exponent=int(lm.group(3) or 1)
 p=polynomial(prefix+after or '0',X);arg=polynomial(lm.group(1) or lm.group(2),X)
 if sp.Poly(p,X).degree()>2 or sp.Poly(arg,X).degree()!=1:raise UnsupportedCondition('unsupported logarithmic arguments')
 slope=sp.diff(arg,X);boundary=-arg.subs(X,0)/slope
 domain=(sp.Union(sp.Interval.open(-sp.oo,boundary),sp.Interval.open(boundary,sp.oo)) if exponent%2==0 else sp.Interval.open(boundary,sp.oo) if slope>0 else sp.Interval.open(-sp.oo,boundary))
 derivative=sp.diff(p,X)+coefficient*exponent*slope/arg
 expr=p+coefficient*sp.log(arg**exponent)
 return expr,derivative,domain
