"""Database regressions for event identity; require an actual Odoo 19 test database."""
from odoo.exceptions import UserError
from .common import ComponentCase

class ComponentEventNumberingCase(ComponentCase):
    def _event_values(self,registry,**extra):
        return dict({'company_id':registry.company_id.id,'registry_id':registry.id,'template_id':registry.template_id.id,'event_type':'note','description':'Numbering regression'},**extra)

    def test_falsey_sequence_proxy_batch_create(self):
        registry=self._registry()
        model=self.env['fleetone.component.event'].with_user(self.manager_user)
        self.assertFalse(model.env['ir.sequence'])
        events=model.create([self._event_values(registry),self._event_values(registry)])
        self.assertEqual(len(set(events.mapped('name'))),2)
        self.assertNotIn('New',events.mapped('name'))

    def test_stale_counter_consumes_candidate_without_reset(self):
        registry=self._registry()
        sequence=self.env['ir.sequence'].create({'name':'Component Event QA','code':'fleetone.component.event','company_id':self.env.company.id,'prefix':'QA-CME-','padding':4,'number_next':1})
        model=self.env['fleetone.component.event'].with_user(self.manager_user)
        manual=model.create(self._event_values(registry,name='QA-CME-0001'))
        event=model.create(self._event_values(registry))
        self.assertEqual(manual.name,'QA-CME-0001');self.assertEqual(event.name,'QA-CME-0002')

    def test_missing_active_sequence_does_not_create_new(self):
        registry=self._registry()
        self.env['ir.sequence'].search([('code','=','fleetone.component.event'),('company_id','in',[False,self.env.company.id])]).write({'active':False})
        with self.assertRaises(UserError):self.env['fleetone.component.event'].with_user(self.manager_user).create(self._event_values(registry))
