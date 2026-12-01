from solution_runner.pipelines.calculus import cosine_quadratic as q


def test_reciprocal_cosine_quadratic_has_parent_method_and_independent_alternative():
 ctx={'normalized_content':{'format':'teacherhelper-normalized','schema_version':3,'assets':[],'sections':[
 {'key':'condition','section_id':'condition:1','asset_keys':[],'html':r'<p>Найдите наибольшее значение функции <span data-inline-latex="y=\frac{1}{\cos^{2} x-2\cos x+5}"></span> на отрезке [−π; π].</p>'},
 {'key':'answer','section_id':'answer:1','asset_keys':[],'html':'<p>0</p>'}]}}
 specs=q.diagram_specs(ctx);assets=tuple({'asset_key':s['asset_key'],'sha256':s['sha256'],'source_asset_id':'preview-'+s['sha256'][:16],'url':'/assets/preview-'+s['sha256'][:16]} for s in specs)
 plan=q.build_context_repair_plan(ctx,generated_solution_assets=assets)
 assert plan.answer=='0,25'
 assert 'Положим' in plan.solution_html and 'Альтернативное решение' in plan.solution_html
 assert r'\left(t-1\right)^{2}+4' in plan.solution_html
 assert r'\cos^{2} 0' in plan.solution_html
 assert r'\cos^{2} \cdot 0' not in plan.solution_html
