"""Reuse the existing serialized Tickler-to-RO owner service."""
from odoo import fields, models, _
from odoo.exceptions import ValidationError
from .common import require_repair_user

class Finding(models.Model):
    _inherit = 'fleetone.vehicle.tickler'

    def action_create_repair_order(self):
        if any(r.di_finding for r in self):
            self.ensure_one()
            return self._di_create_repair()
        return super().action_create_repair_order()

    def _di_create_repair(self):
        self.ensure_one(); require_repair_user(self.env); self.check_access('read')
        if not self.di_finding or self.di_status in ('verified','not_required'):
            raise ValidationError(_('Only unresolved inspection findings can generate RO.'))
        return self.env['fleetone.repair.due.tickler.wizard'].create({
            'vehicle_id':self.vehicle_id.id,'tickler_ids':[(6,0,self.ids)],
            'repair_type':'inside'}).action_create_repair_order()

    def action_di_create_repair(self):
        self.ensure_one()
        return self._di_create_repair()

    def _di_has_repair_evidence(self):
        self.ensure_one()
        jobs = self.env['fleetone.repair.job'].search([
            ('tickler_id','=',self.id),('completed','=',True),('repair_order_id.state','=','closed')])
        return bool(jobs)
