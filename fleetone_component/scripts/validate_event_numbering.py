#!/usr/bin/env python3
"""Run actual numbering methods with a falsey sequence proxy; not Odoo ORM tests."""
import ast,types,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
tree=ast.parse((ROOT/'models/component_event.py').read_text())
owner=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=='FleetOneComponentEvent')
names={'_normalize_vals_list','_normalize_vals','_next_component_event_name','_check_event_numbering_setup'}
namespace={'_':lambda s:s,'UserError':ValueError,'AccessError':PermissionError}
for node in owner.body:
    if isinstance(node,ast.FunctionDef) and node.name in names:
        exec(compile(ast.Module(body=[node],type_ignores=[]),'<actual-event-numbering>','exec'),namespace)
class Companies:
    ids=[1,2]
    def __contains__(self,company):return company.id in self.ids
class Company:
    def __init__(self,id):self.id=id;self.display_name='Company '+str(id)
    def exists(self):return self
    def __bool__(self):return self.id in (1,2)
class Sequence:
    def __init__(self,values=None,available=True):self.values=list(values or []);self.available=available;self.calls=[];self.company=None
    def __bool__(self):return False  # Exactly the behavior that bypassed the old `if seq` branch.
    def with_company(self,company):self.company=company;return self
    def search(self,domain,limit=1):return [1] if self.available else []
    def next_by_code(self,code):
        self.calls.append((self.company.id,code))
        return self.values.pop(0) if self.values else False
class Cursor:
    def __init__(self):self.locks=[]
    def execute(self,query,params):self.locks.append(params)
class Env:
    def __init__(self,seq):self.company=Company(1);self.companies=Companies();self.cr=Cursor();self.seq=seq
    def __getitem__(self,model):
        if model=='ir.sequence':return self.seq
        if model=='res.company':return types.SimpleNamespace(browse=lambda id:Company(id))
        if model=='fleetone.component.registry':return types.SimpleNamespace(browse=lambda id:types.SimpleNamespace(exists=lambda:False))
        raise AssertionError(model)
class Event:
    def __init__(self,seq,existing=()):self.env=Env(seq);self.existing=set(existing)
    def with_context(self,**kwargs):return self
    def search_count(self,domain):return int((domain[0][2],domain[1][2]) in self.existing)
for name in names:setattr(Event,name,namespace[name])

class EventNumberingCase(unittest.TestCase):
    def test_falsey_model_proxy_still_allocates(self):
        seq=Sequence(['CME-00001']);self.assertFalse(seq)
        result=Event(seq)._normalize_vals({},seq)
        self.assertEqual(result['name'],'CME-00001');self.assertEqual(len(seq.calls),1)
    def test_two_events_in_one_batch_are_unique(self):
        seq=Sequence(['CME-00001','CME-00002'])
        rows=Event(seq)._normalize_vals_list([{},{}],seq)
        self.assertEqual([r['name'] for r in rows],['CME-00001','CME-00002'])
    def test_explicit_name_is_preserved(self):
        seq=Sequence(['CME-00001']);self.assertEqual(Event(seq)._normalize_vals_list([{'name':'OWN-42'}],seq)[0]['name'],'OWN-42');self.assertFalse(seq.calls)
    def test_database_collision_is_skipped(self):
        seq=Sequence(['CME-00001','CME-00002'])
        result=Event(seq,[(1,'CME-00001')])._normalize_vals({},seq)
        self.assertEqual(result['name'],'CME-00002')
    def test_same_batch_explicit_future_name_is_reserved(self):
        seq=Sequence(['CME-00001','CME-00002'])
        rows=Event(seq)._normalize_vals_list([{}, {'name':'CME-00001'}],seq)
        self.assertEqual([r['name'] for r in rows],['CME-00002','CME-00001'])
    def test_same_number_in_other_company_is_allowed(self):
        seq=Sequence(['CME-00001']);result=Event(seq,[(1,'CME-00001')])._normalize_vals({'company_id':2},seq)
        self.assertEqual(result['name'],'CME-00001');self.assertEqual(seq.calls[0][0],2)
    def test_missing_sequence_fails_without_fallback(self):
        seq=Sequence(available=False)
        with self.assertRaisesRegex(ValueError,'missing/inactive'):Event(seq)._normalize_vals({},seq)
        self.assertFalse(seq.calls)
    def test_empty_sequence_result_fails(self):
        with self.assertRaisesRegex(ValueError,'no valid number'):Event(Sequence())._normalize_vals({},Sequence())
    def test_placeholder_sequence_result_fails(self):
        seq=Sequence(['New'])
        with self.assertRaises(ValueError):Event(seq)._normalize_vals({},seq)
    def test_collision_loop_is_bounded(self):
        seq=Sequence(['CME-X']*128)
        with self.assertRaisesRegex(ValueError,'128 candidates'):Event(seq,[(1,'CME-X')])._normalize_vals({},seq)
        self.assertEqual(len(seq.calls),128)
    def test_write_normalization_does_not_allocate(self):
        seq=Sequence(['CME-00001']);result=Event(seq)._normalize_vals({'description':' note '})
        self.assertNotIn('name',result);self.assertEqual(result['description'],'note');self.assertFalse(seq.calls)
    def test_invalid_company_is_denied_before_numbering(self):
        seq=Sequence(['CME-00001'])
        with self.assertRaises(PermissionError):Event(seq)._normalize_vals_list([{'company_id':3}],seq)
        self.assertFalse(seq.calls)
    def test_company_locks_are_ordered(self):
        seq=Sequence(['CME-00001','CME-00002']);event=Event(seq)
        event._normalize_vals_list([{'company_id':2},{'company_id':1}],seq)
        self.assertEqual(event.env.cr.locks,[(176032,1),(176032,2)])
    def test_numbered_models_do_not_fallback_to_new(self):
        for path in ['component_event.py','component_meter.py','component_registry.py','component_template.py']:
            source=(ROOT/'models'/path).read_text()
            self.assertNotIn('or _("New")',source)
        self.assertIn('UNIQUE (company_id, name)',(ROOT/'models/component_event.py').read_text())

if __name__=='__main__':unittest.main(verbosity=2)
