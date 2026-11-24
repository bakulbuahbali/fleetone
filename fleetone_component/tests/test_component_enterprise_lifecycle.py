"""Database tests for the new lifecycle. Prepared; require Odoo 19 + dependencies."""
from odoo import fields
from odoo.exceptions import AccessError,UserError,ValidationError
from .common import ComponentCase


class ComponentEnterpriseLifecycleCase(ComponentCase):
    def _op(self,record,operation,**kwargs):
        return self.env['fleetone.component.operation.wizard'].with_user(self.manager_user).create(dict({'registry_id':record.id,'operation':operation,'reference':'UT-REF'},**kwargs)).action_confirm()

    def _receive(self,record):
        record.with_user(self.manager_user).action_set_in_stock()
        return record.with_user(self.manager_user)

    def test_context_cannot_forge_lifecycle(self):
        r=self._registry()
        with self.assertRaises(AccessError):r.with_user(self.manager_user).with_context(_fleetone_component_lifecycle_internal=True).write({'state':'installed'})

    def test_new_record_cannot_start_installed(self):
        with self.assertRaises(AccessError):self.env['fleetone.component.registry'].with_user(self.manager_user).with_context(_fleetone_component_lifecycle_internal=True).create({'template_id':self.template.id,'state':'installed'})

    def test_cycle_rejected(self):
        a=self._receive(self._registry());b=self._receive(self._registry())
        self._op(b,'attach',parent_id=a.id)
        with self.assertRaises(UserError):self._op(a,'attach',parent_id=b.id)

    def test_child_has_one_parent(self):
        a=self._receive(self._registry());b=self._receive(self._registry());c=self._receive(self._registry())
        self._op(c,'attach',parent_id=a.id)
        with self.assertRaises(UserError):self._op(c,'attach',parent_id=b.id)

    def test_install_cascades_and_zero_is_valid(self):
        a=self._receive(self._registry());b=self._receive(self._registry());v=self._managed_vehicle('COMP-LEDGER-01')
        self.env['fleet.vehicle.odometer'].create({'vehicle_id':v.id,'value':0,'date':fields.Date.today()})
        self._op(b,'attach',parent_id=a.id)
        a._action_install_component(v)
        self.assertEqual(a.vehicle_id,v);self.assertEqual(b.vehicle_id,v)
        self.assertEqual(a.installation_ids.start_km,0)
        self.assertEqual(b.installation_ids.source_km,'native')

    def test_custody_history_immutable(self):
        a=self._receive(self._registry())
        loc=self.env['fleetone.component.location'].with_user(self.manager_user).create({'name':'Warehouse A','code':'WH-A'})
        self._op(a,'place',location_id=loc.id)
        self.assertEqual(a.current_location_id,loc)
        with self.assertRaises(AccessError):a.movement_ids.with_user(self.manager_user).write({'reference':'rewrite'})

    def test_external_work_does_not_post_local_cost(self):
        a=self._registry()
        with self.assertRaises(ValidationError):
            self.env['fleetone.component.service'].with_user(self.manager_user).create({'name':'RO-linked work','registry_id':a.id,'work_detail':'External order','cost_owner':'external','external_reference':'RO-001','parts_cost':100})

    def test_policy_baseline_and_revision_guard(self):
        a=self._registry()
        policy=self.env['fleetone.component.policy'].with_user(self.manager_user).create({'name':'Engine service','registry_id':a.id,'interval_km':10000})
        self.assertEqual(policy.due_state,'review')
        policy.action_set_baseline();self.assertEqual(policy.due_state,'normal')
        with self.assertRaises(UserError):policy.write({'interval_km':5000})

    def test_reader_cannot_operate_assembly(self):
        a=self._registry()
        with self.assertRaises(AccessError):a.with_user(self.read_user).action_set_in_stock()


