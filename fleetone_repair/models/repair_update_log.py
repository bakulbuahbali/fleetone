

# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import AccessError
from .common import _REPAIR_EVIDENCE_TOKEN, require_repair_viewer

class FleetOneRepairUpdateLog(models.Model):
    _name = "fleetone.repair.update.log"
    _description = "FleetOne RO Update Logging"
    _order = "event_date desc, id desc"

    repair_order_id = fields.Many2one("fleetone.repair.order", required=True, readonly=True, ondelete="restrict", index=True)
    company_id = fields.Many2one("res.company", required=True, readonly=True, index=True)
    vehicle_id = fields.Many2one("fleet.vehicle", required=True, readonly=True, ondelete="restrict", index=True)
    event_date = fields.Datetime(required=True, readonly=True, index=True)
    event_type = fields.Selection(
        [
            ("created","Created"),("edited","Edited"),("opened","Opened"),("work_started","Work Started"),
            ("waiting_parts","Waiting Parts"),("waiting_vendor","Waiting Vendor"),("ready_to_close","Ready to Close"),
            ("job_completed","Job Completed"),("part_issued","Part Issued"),("part_returned","Part Returned"),
            ("pm_loaded","PM Loaded"),("ticklers_loaded","Ticklers Loaded"),("closed","Closed"),
            ("reopened","Reopened"),("cancelled","Cancelled"),("reset","Reset"),
        ],
        required=True, readonly=True, index=True,
    )
    message = fields.Text(required=True, readonly=True)
    user_id = fields.Many2one("res.users", required=True, readonly=True)

    @api.model_create_multi
    def create(self, vals_list):
        if self.env.context.get("_fleetone_repair_evidence_token") is not _REPAIR_EVIDENCE_TOKEN:
            raise AccessError(_("RO Update Logging is created only by controlled Repair workflows."))
        return super().create(vals_list)

    @api.model
    def _create_from_order(self, order, event_type, message):
        if not order.company_id.fleetone_ro_update_logging:
            return self.browse()
        return self.with_context(_fleetone_repair_evidence_token=_REPAIR_EVIDENCE_TOKEN).create({
            "repair_order_id": order.id,
            "company_id": order.company_id.id,
            "vehicle_id": order.vehicle_id.id,
            "event_date": fields.Datetime.now(),
            "event_type": event_type,
            "message": message,
            "user_id": self.env.user.id,
        })

    def write(self, vals):
        raise AccessError(_("RO Update Logging is immutable."))

    def unlink(self):
        raise AccessError(_("RO Update Logging cannot be deleted."))

    def copy(self, default=None):
        raise AccessError(_("RO Update Logging cannot be duplicated."))

    def action_open_repair_order(self):
        self.ensure_one()
        require_repair_viewer(self.env)
        return {"type": "ir.actions.act_window", "res_model": "fleetone.repair.order", "res_id": self.repair_order_id.id, "view_mode": "form"}


