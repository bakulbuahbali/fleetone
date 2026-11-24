
# -*- coding: utf-8 -*-
"""Bridge predecessor-owned Vendor Contract into the #32 enterprise layer."""

from odoo import fields, models, _
from odoo.exceptions import UserError

from .common import require_contract_manager, require_contract_viewer


class FleetOneVendorContract(models.Model):
    _inherit = "fleetone.vendor.contract"

    master_contract_id = fields.Many2one(
        "fleetone.contract",
        string="Enterprise Contract",
        ondelete="set null",
        copy=False,
        index=True,
        help="Optional #32 Contract governing this predecessor-owned vendor sub-agreement.",
    )

    def action_create_master_contract(self):
        self.ensure_one()
        require_contract_manager(self.env)
        if self.master_contract_id:
            raise UserError(_("This Vendor Contract is already linked to an Enterprise Contract."))
        ctype = self.env.ref("fleetone_contract.contract_type_service", raise_if_not_found=False)
        if not ctype:
            raise UserError(_("FleetOne Contract Type 'Service Agreement' is required."))
        master = self.env["fleetone.contract"].create({
            "name": self.name,
            "company_id": self.company_id.id,
            "contract_type_id": ctype.id,
            "partner_id": self.partner_id.id,
            "vendor_id": self.vendor_id.id,
            "vendor_contract_id": self.id,
            "external_reference": self.contract_code or self.reference,
            "date_start": self.date_start,
            "date_end": self.date_end,
            "renewal_date": self.renewal_date,
            "auto_renew": self.auto_renew,
            "contract_value": self.contract_value,
            "base_rate": self.labor_rate,
            "discount_pct": self.discount_pct,
            "sla_enabled": self.sla_enabled,
            "sla_response_hours": self.sla_response_hours,
            "sla_resolution_hours": self.sla_resolution_hours,
            "notes": self.internal_notes,
        })
        self.master_contract_id = master.id
        master._create_event("bridge", _("Enterprise Contract created from Vendor Contract."), source_model=self._name, source_res_id=self.id)
        return {"type": "ir.actions.act_window", "name": _("Enterprise Contract"), "res_model": "fleetone.contract", "res_id": master.id, "view_mode": "form", "target": "current"}

    def action_open_master_contract(self):
        self.ensure_one(); require_contract_viewer(self.env)
        if not self.master_contract_id:
            return False
        return {"type": "ir.actions.act_window", "name": _("Enterprise Contract"), "res_model": "fleetone.contract", "res_id": self.master_contract_id.id, "view_mode": "form", "target": "current"}

