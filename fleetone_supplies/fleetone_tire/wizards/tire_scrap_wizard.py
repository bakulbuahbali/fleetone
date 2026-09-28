
# -*- coding: utf-8 -*-
from odoo import fields, models, _
from odoo.exceptions import UserError

from odoo.addons.fleetone_tire.models.common import _TIRE_INTERNAL_TOKEN, require_tire_manager


class FleetOneTireScrapWizard(models.TransientModel):
    _name = "fleetone.tire.scrap.wizard"
    _description = "FleetOne Tire Scrap Wizard"

    tire_id = fields.Many2one("fleetone.tire", required=True, readonly=True)
    company_id = fields.Many2one(related="tire_id.company_id", readonly=True)
    scrap_location_id = fields.Many2one(
        "fleetone.tire.location", string="Scrap / Disposal Location", required=True,
        domain="[('company_id','=',company_id),('active','=',True),('is_mounted','=',False)]",
    )
    scrap_date = fields.Date(required=True, default=fields.Date.context_today)
    reason = fields.Text(required=True)

    def action_confirm(self):
        self.ensure_one()
        require_tire_manager(self.env)
        tire = self.tire_id
        if tire.state == "scrapped":
            raise UserError(_("This Tire is already scrapped."))
        tire._apply_placement(False, self.scrap_location_id, "scrap", fields.Datetime.now(), self.reason)
        tire.with_context(_fleetone_tire_internal_token=_TIRE_INTERNAL_TOKEN).write({
            "state": "scrapped", "vehicle_id": False, "scrapped_date": self.scrap_date,
            "scrap_reason": self.reason, "active": False,
        })
        tire.message_post(body=_("Tire scrapped on %s. Reason: %s") % (self.scrap_date, self.reason))
        return {"type": "ir.actions.act_window_close"}

