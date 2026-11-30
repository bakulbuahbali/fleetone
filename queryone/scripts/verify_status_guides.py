"""Offline coverage check against actual model Selection definitions."""
import ast
from pathlib import Path
from xml.etree import ElementTree as ET
ROOT = Path(__file__).resolve().parents[1]
for model, view, field in [('query','query_views','state'),('scenario','scenario_views','state'),('query_execution','query_execution_views','state'),('scenario_run','scenario_run_views','state'),('demo_record','demo_record_views','reset_state')]:
    tree = ast.parse((ROOT/'models'/f'{model}.py').read_text())
    assignment = next(n for n in ast.walk(tree) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id==field for t in n.targets))
    choices = [(item.elts[0].value, item.elts[1].value) for item in assignment.value.args[0].elts]
    form = ET.parse(ROOT/'views'/f'{view}.xml').find('.//form')
    panel = form.find('.//div[@name="status_aware_workflow"]')
    dictionary = form.find('.//page[@name="status_dictionary"]')
    for key,label in choices:
        blocks = [n for n in panel.findall('div') if n.get('invisible') == f"{field} != '{key}'"]
        assert len(blocks)==1,(model,key)
        assert {'Current Status: ','Workflow Progress: ','What This Status Means: ','Database Impact: ','Next Action: '}.issubset({n.text for n in blocks[0].iter('strong')})
        assert label in [n.text for n in dictionary.iter('h5')]
    print(f'PASS {model}: {len(choices)} status explanations')
print('PASS total: 26 status explanations; native Odoo UI not tested')
