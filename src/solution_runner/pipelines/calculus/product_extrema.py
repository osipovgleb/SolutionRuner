"""Dispatch products to exact point or closed-interval extrema handlers."""
from ..equations.expression_condition import read_math_markup
from . import interval_extrema, polynomial_extrema


def _handler(context):
    _,_,_,text=read_math_markup(context,indexed=True)
    return interval_extrema if 'значение функции' in text or text.startswith('Укажите ') else polynomial_extrema


def diagram_specs(context):
    return _handler(context).diagram_specs(context)


def build_context_repair_plan(context,*,generated_solution_assets=()):
    return _handler(context).build_context_repair_plan(context,generated_solution_assets=generated_solution_assets)
