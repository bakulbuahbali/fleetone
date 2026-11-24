
# -*- coding: utf-8 -*-
"""Immutable Contract audit evidence."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError

from .common import is_internal_contract_operation, require_contract_viewer


class FleetOneContractEvent(models.Model):
    _name = "fleetone.contract.event"
    _description = "FleetOne Contract Event"
    _order = "event_datetime desc, id desc"
    _rec_name = "message"

    contract_id = fields.Many2one("fleetone.contract", required=True, ondelete="cascade", index=True, readonly=True)
    company_id = fields.Many2one("res.company", required=True, index=True, readonly=True)
    event_type = fields.Selection(
        [
            ("created", "Created"), ("updated", "Updated"), ("activated", "Activated"),
            ("held", "On Hold"), ("resumed", "Resumed"), ("expired", "Expired"),
            ("closed", "Closed"), ("cancelled", "Cancelled"), ("renewed", "Renewed"),
            ("line_added", "Line Added"), ("unit_added", "Unit Added"),
            ("unit_closed", "Unit Coverage Closed"), ("primary_changed", "Primary Contract Changed"),
            ("bridge", "Bridge / Integration"),
        ],
        required=True,
        index=True,
        readonly=True,
    )
    event_datetime = fields.Datetime(required=True, default=fields.Datetime.now, readonly=True, index=True)
    user_id = fields.Many2one("res.users", required=True, default=lambda self: self.env.user, ondelete="restrict", readonly=True)
    vehicle_id = fields.Many2one("fleet.vehicle", ondelete="set null", readonly=True)
    source_model = fields.Char(readonly=True)
    source_res_id = fields.Integer(readonly=True)
    message = fields.Text(required=True, readonly=True)
    reason = fields.Text(readonly=True)

    @api.model_create_multi
    def create(self, vals_list):
        if not is_internal_contract_operation(self.env):
            raise AccessError(_("Contract Events are created only by controlled Contract workflows."))
        return super().create(vals_list)

    def write(self, vals):
        raise AccessError(_("Contract Events are immutable."))

    def unlink(self):
        raise AccessError(_("Contract Events are immutable."))

    def action_open_contract(self):
        self.ensure_one(); require_contract_viewer(self.env)
        return {"type": "ir.actions.act_window", "name": _("Contract"), "res_model": "fleetone.contract", "res_id": self.contract_id.id, "view_mode": "form", "target": "current"}

    def action_open_vehicle(self):
        self.ensure_one(); require_contract_viewer(self.env)
        if not self.vehicle_id:
            return False
        return {"type": "ir.actions.act_window", "name": _("Unit"), "res_model": "fleet.vehicle", "res_id": self.vehicle_id.id, "view_mode": "form", "target": "current"}

