"""Select polynomial or the reviewed x*sqrt(x) extremum rule from the formula."""

from ..equations.expression_condition import read_math_markup
from . import polynomial_extrema, radical_extrema


def _handler(context):
 _,_,formulas,_=read_math_markup(context,indexed=True)
 return radical_extrema if any(r'\sqrt{x}' in f or r'x^{\frac{3}{2}}' in f for f in formulas) else polynomial_extrema


def diagram_specs(context):
 return _handler(context).diagram_specs(context)


def build_context_repair_plan(context,*,generated_solution_assets=()):
 return _handler(context).build_context_repair_plan(context,generated_solution_assets=generated_solution_assets)
