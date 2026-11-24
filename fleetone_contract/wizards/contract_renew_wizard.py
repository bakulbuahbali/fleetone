
# -*- coding: utf-8 -*-

from datetime import timedelta

from odoo import fields, models, _
from odoo.exceptions import ValidationError

from ..models.common import require_contract_manager


class FleetOneContractRenewWizard(models.TransientModel):
    _name = "fleetone.contract.renew.wizard"
    _description = "Renew FleetOne Contract"

    contract_id = fields.Many2one("fleetone.contract", required=True, readonly=True)
    new_start = fields.Date(required=True)
    new_end = fields.Date()
    copy_unit_coverage = fields.Boolean(default=True)
    copy_scope_lines = fields.Boolean(default=True)
    note = fields.Text()

    def action_confirm(self):
        self.ensure_one()
        require_contract_manager(self.env)
        if self.new_end and self.new_end < self.new_start:
            raise ValidationError(_("New End Date cannot precede New Start Date."))
        source = self.contract_id
        defaults = {
            "name": _("%s Renewal") % source.name,
            "contract_code": False,
            "state": "draft",
            "stage_id": False,
            "date_start": self.new_start,
            "date_end": self.new_end,
            "renewal_date": False,
            "renewal_of_id": source.id,
            "activated_by_id": False,
            "activated_at": False,
            "closed_by_id": False,
            "closed_at": False,
            "close_reason": False,
            "cancel_reason": False,
            "event_ids": False,
            "line_ids": False,
            "vehicle_ids": False,
        }
        renewed = source.copy(default=defaults)
        if self.copy_scope_lines:
            for line in source.line_ids:
                line.copy(default={"contract_id": renewed.id})
        if self.copy_unit_coverage:
            duration = (self.new_end - self.new_start).days if self.new_end else None
            for row in source.vehicle_ids.filtered("active"):
                end = self.new_end if duration is not None else False
                row.copy(default={
                    "contract_id": renewed.id,
                    "date_start": self.new_start,
                    "date_end": end,
                    "active": True,
                })
        source._create_event("renewed", _("Renewal draft created: %s") % renewed.contract_code, reason=self.note)
        renewed._create_event("created", _("Renewal created from Contract %s") % source.contract_code, reason=self.note)
        return {"type": "ir.actions.act_window", "name": _("Renewed Contract"), "res_model": "fleetone.contract", "res_id": renewed.id, "view_mode": "form", "target": "current"}

