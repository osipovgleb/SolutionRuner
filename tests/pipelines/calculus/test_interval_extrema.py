from bs4 import BeautifulSoup
import pytest
from solution_runner.pipelines.calculus.interval_extrema import build_context_repair_plan as build, diagram_specs
from solution_runner.pipelines.probability.common import UnsupportedCondition


def context(formula,span,target='наименьшее'):
 return {'normalized_content':{'format':'teacherhelper-normalized','schema_version':3,'assets':[],'sections':[
  {'key':'condition','section_id':'condition:1','asset_keys':[],'html':f'<p>Найдите {target} значение функции <span data-inline-latex="{formula}"></span> на отрезке <span data-inline-latex="{span}"></span>.</p>'},
  {'key':'answer','section_id':'answer:1','asset_keys':[],'html':'<p>0</p>'}]}}


def formulas(plan): return [x['data-inline-latex'] for x in BeautifulSoup(plan.solution_html,'html.parser').select('[data-inline-latex]')]


def build_context_repair_plan(ctx):
 specs=diagram_specs(ctx)
 assets=tuple({'asset_key':s['asset_key'],'sha256':s['sha256'],'source_asset_id':'preview-'+s['sha256'][:16],'url':'/assets/preview-'+s['sha256'][:16]} for s in specs)
 return build(ctx,generated_solution_assets=assets)


def test_compare_endpoints_and_all_interior_zeros():
 p=build_context_repair_plan(context('y=x^{3}-3x','[-2;2]'))
 assert p.answer=='-2'
 f=formulas(p)
 assert all(any(s.startswith('y('+x+')=') and s.endswith('='+v) for s in f) for x,v in [('-2','-2'),('2','2'),('-1','2'),('1','-2')])
 assert r'y(-2)=\left(-2\right)^{3}-3\cdot \left(-2\right)=-2' in f
 alternative=plan_alternative(p)
 assert 'Найдём производную' in alternative and 'Найдём нули производной' in alternative
 assert r'y(-2)=\left(-2\right)^{3}-3\cdot \left(-2\right)=-2' in alternative
 assert r'y(1)=1^{3}-3\cdot 1=-2' in alternative
 assert 'в точке минимума и на конце отрезка' in alternative
 assert 'Сравним значения функции' in alternative


def plan_alternative(plan):
 section=BeautifulSoup(plan.solution_html,'html.parser').select_one('section[data-solution-title="Альтернативное решение"]')
 assert section is not None
 return str(section)


def test_endpoint_zero_evaluated_once():
 p=build_context_repair_plan(context('y=x^{3}-3x','[-1;2]'))
 assert sum(f.startswith('y(-1)=') for f in formulas(p))==1


def test_reversed_endpoints_are_corrected_before_calculation():
 plan=build_context_repair_plan(context(r'y=x\sqrt{x}-3x+27','[4;2]'))
 assert plan.answer=='23'
 condition=next(t['value']['html'] for t in plan.transformations if t['transformation_target_id'].startswith('section:condition'))
 assert BeautifulSoup(condition,'html.parser').select('[data-inline-latex]')[1]['data-inline-latex']=='[2;4]'
 assert 'без калькулятора это значение не посчитать и не записать в ответ' in plan.solution_html
 assert r'y(4)=4\cdot \sqrt{4}-3\cdot 4+27=23' in formulas(plan)


def test_radical_nonrational_endpoint_is_not_written():
 with pytest.raises(UnsupportedCondition): build_context_repair_plan(context(r'y=x\sqrt{x}-3x+1','[5;7]','наибольшее'))


def test_irrational_endpoint_can_be_excluded_by_monotonicity():
 p=build_context_repair_plan(context(r'y=3x-2x\sqrt{x}','[0;7]','наибольшее'))
 assert p.answer=='1'
 soup=BeautifulSoup(p.solution_html,'html.parser')
 primary=soup.select_one('section[data-solution-title="Решение"]')
 assert primary.find('img') is None and 'функция убывает' not in primary.get_text()
 assert any(n['data-inline-latex'].startswith('y(7)=') for n in primary.select('[data-inline-latex]'))
 assert 'без калькулятора это значение не посчитать и не записать в ответ' in primary.get_text()
 assert 'Из вычисленных значений наибольшее' in primary.get_text()
 assert soup.select_one('section[data-solution-title="Альтернативное решение"] img') is not None


@pytest.mark.parametrize('formula,span,answer',[
 (r'y=3+3x-2x\sqrt{x}','[-1;7]','4'),
 (r'y=3+3x-4x\sqrt{x}',r'[-0{,}75;9{,}25]','3,25'),
])
def test_radical_interval_intersects_domain_without_changing_condition(formula,span,answer):
 ctx=context(formula,span,'наибольшее');p=build_context_repair_plan(ctx)
 assert p.answer==answer
 soup=BeautifulSoup(p.solution_html,'html.parser')
 for section in soup.select('section[data-solution-title]'):
  assert 'На заданном отрезке функция определена' in section.get_text()
  assert any(n['data-inline-latex'].startswith(r'x\in [0;') for n in section.select('[data-inline-latex]'))
 assert any(s.startswith('y(0)=') for s in formulas(p))
 assert not any(s.startswith('y(-1)=') for s in formulas(p))
 condition=next((t['value']['html'] for t in p.transformations if t['transformation_target_id'].startswith('section:condition')),ctx['normalized_content']['sections'][0]['html'])
 assert BeautifulSoup(condition,'html.parser').select('[data-inline-latex]')[1]['data-inline-latex'].startswith('[-')


def test_two_irrational_endpoints_lead_directly_to_interior_extremum():
 plan=build_context_repair_plan(context(r'y=x\sqrt{x}-18x+15','[3;244]'))
 primary=BeautifulSoup(plan.solution_html,'html.parser').select_one('section[data-solution-title="Решение"]')
 assert primary.find('img') is None and 'функция убывает' not in primary.get_text()
 assert 'без калькулятора это значение не посчитать и не записать в ответ' in primary.get_text()
 assert all(any(n['data-inline-latex'].startswith('y('+x+')=') for n in primary.select('[data-inline-latex]')) for x in ('3','244','144'))
 assert plan.answer=='-849'


def test_radical_rational_values_are_calculated():
 p=build_context_repair_plan(context(r'y=x\sqrt{x}-3x+1','[1;9]'))
 assert p.answer=='-3'
 assert all(any(s.startswith('y('+x+')=') and s.endswith('='+v) for s in formulas(p)) for x,v in [('1','-1'),('9','1'),('4','-3')])
 assert r'y(4)=4\cdot \sqrt{4}-3\cdot 4+1=-3' in formulas(p)


def test_irrational_roots_are_not_written():
 with pytest.raises(UnsupportedCondition): build_context_repair_plan(context('y=x^{3}-6x','[-2;2]'))


def test_function_expression_without_assignment_is_supported():
 assert build_context_repair_plan(context('x^{5}-5x','[-5;0]','наибольшее')).answer=='4'


def test_plain_superscript_condition_is_supported():
 ctx=context('y=x','[0;1]')
 ctx['normalized_content']['sections'][0]['html']='<p>Найдите наименьшее значение функции <i>y</i> = 15 + 12<i>x</i> + <i>x</i><sup>3</sup> на отрезке [−2; 2].</p>'
 assert build_context_repair_plan(ctx).answer=='-17'


def test_cancellation_is_shown_only_when_zero_is_outside_interval():
 formula=r'y=-\frac{3x^{2}+24x}{x}'
 plan=build_context_repair_plan(context(formula,'[-18;-2]','наибольшее'))
 assert plan.answer=='30' and 'сократим дробь' in plan.solution_html
 with pytest.raises(UnsupportedCondition): build_context_repair_plan(context(formula,'[-2;2]','наибольшее'))


def test_seventh_degree_with_rational_critical_point():
 assert build_context_repair_plan(context('y=x^{7}+5x^{3}-16','[-9;1]','наибольшее')).answer=='-10'


def test_product_rule_is_explained_in_both_methods():
 plan=build_context_repair_plan(context('y=(x-2)^{2}(x-4)+5','[1;3]','наибольшее'))
 assert plan.answer=='5'
 assert sum(r'2\left(x-2\right)\left(x-4\right)+\left(x-2\right)^{2}' in f for f in formulas(plan))==2


def test_exponential_endpoint_values_are_skipped_when_monotonicity_proves_minimum():
 plan=build_context_repair_plan(context('y=(x-8)e^{x-7}','[6;8]'))
 assert plan.answer=='-1'
 assert 'без калькулятора это значение не посчитать и не записать в ответ' in plan.solution_html
 assert 'y(7)=(7-8)e^{7-7}=-1' in formulas(plan)


def test_sum_of_exponentials_keeps_logarithmic_root_and_exact_value():
 plan=build_context_repair_plan(context('y=e^{2x}-6e^{x}+3','[1;3]'))
 assert plan.answer=='-6'
 assert any(r'\iff e^{x}=3\iff' in f for f in formulas(plan))
 assert 'её второй множитель' not in plan.solution_html
 assert any(r'\ln' in f and f.endswith('=-6') for f in formulas(plan))
 assert 'не требуется вычислять' not in plan.solution_html


def test_fourth_power_of_exponential_is_supported():
 plan=build_context_repair_plan(context('y=e^{4x}-4e^{x}+8','[-2;2]'))
 assert plan.answer=='5'


def test_logarithm_uses_monotonicity_to_skip_nonrational_endpoints():
 plan=build_context_repair_plan(context(r'y=3x-\ln (x+3)^{3}','[-2{,}5;0]'))
 assert plan.answer=='-6'
 assert any(f.startswith(r'y(-2)=' ) and f.endswith('=-6') for f in formulas(plan))
 soup=BeautifulSoup(plan.solution_html,'html.parser')
 primary=soup.select_one('section[data-solution-title="Решение"]')
 alternative=soup.select_one('section[data-solution-title="Альтернативное решение"]')
 assert primary.find('img') is None and 'знаки производной определим' not in primary.get_text()
 assert len([n for n in primary.select('[data-inline-latex]') if n['data-inline-latex'].startswith('y(')])==3
 assert 'без калькулятора это значение не посчитать и не записать в ответ' in primary.get_text()
 primary_formulas=[n['data-inline-latex'] for n in primary.select('[data-inline-latex]')]
 assert any(r'- \frac{15}{2} + 3 \ln' in f for f in primary_formulas)
 assert any(r'- 3 \ln' in f for f in primary_formulas)
 assert 'Полученное числовое значение' in primary.get_text()
 assert 'альтернативном решении' not in primary.get_text()
 assert alternative.find('img') is not None and 'Найдём производную' in alternative.get_text()


def test_positive_base_with_quadratic_exponent_on_interval():
 plan=build_context_repair_plan(context('y=3^{x^{2}+18x+82}','[-10;10]'))
 assert plan.answer=='3'


def test_decreasing_logarithm_of_quadratic_on_interval():
 plan=build_context_repair_plan(context(r'y=\log_{(\frac{1}{3})}(x^{2}+6x+12)','[-19;-1]','наибольшее'))
 assert plan.answer=='-1'
 assert 'в точке максимума' in plan_alternative(plan)


def test_rational_function_on_interval_without_poles():
 plan=build_context_repair_plan(context(r'y=2x+\frac{2}{x}+14','[-7;-0{,}5]','наибольшее'))
 assert plan.answer=='10'
 assert r'y(- \frac{1}{2})=2\cdot \left(- \frac{1}{2}\right)+\frac{2}{\left(- \frac{1}{2}\right)}+14=9' in formulas(plan)


@pytest.mark.parametrize('formula,span,target,expected',[
 (r'y=\frac{x^{2}+25}{x}','[1;10]','наименьшее','10'),
 (r'y=\frac{x^{2}+25}{x}','[-10;-1]','наибольшее','-10'),
 (r'y=2x+\frac{288}{x}+14','[0{,}5;25]','наименьшее','62'),
])
def test_quotient_interval_extrema(formula,span,target,expected):
 plan=build_context_repair_plan(context(formula,span,target))
 assert plan.answer==expected
 if formula.startswith(r'y=\frac{x'):
  assert 'преобразуем функцию' in plan.solution_html


def test_old_solution_image_is_removed_when_replacing_the_solution():
 ctx=context('y=x^{3}-3x','[-2;2]')
 ctx['normalized_content']['assets'].append({'asset_key':'old','asset_id':'old-id','kind':'ordinary_image'})
 ctx['normalized_content']['sections'].append({'key':'solution','section_id':'solution:1','asset_keys':['old'],'html':'<p>Старое решение</p>'})
 plan=build_context_repair_plan(ctx)
 assert any(t['transformation_target_id']=='asset:old' and t['operation']=='remove' for t in plan.transformations)
