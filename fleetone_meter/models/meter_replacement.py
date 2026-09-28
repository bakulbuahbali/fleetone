# -*- coding: utf-8 -*-
"""Immutable FleetOne meter replacement evidence."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError


class FleetOneMeterReplacement(models.Model):
    _name = "fleetone.meter.replacement"
    _description = "FleetOne Meter Replacement"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "replacement_date desc, id desc"

    _replacement_code_company_uniq = models.Constraint(
        "UNIQUE (company_id, code)",
        "Meter Replacement reference must be unique per company.",
    )
    _old_meter_replaced_once = models.Constraint(
        "UNIQUE (old_meter_id)",
        "A Meter can be replaced only once.",
    )

    code = fields.Char(default="New", required=True, copy=False, readonly=True, index=True)
    company_id = fields.Many2one(
        "res.company", related="old_meter_id.company_id", store=True, readonly=True, index=True,
    )
    vehicle_id = fields.Many2one(
        "fleet.vehicle", related="old_meter_id.vehicle_id", store=True, readonly=True, index=True,
    )
    old_meter_id = fields.Many2one(
        "fleetone.vehicle.meter", required=True, readonly=True, ondelete="restrict", index=True,
    )
    new_meter_id = fields.Many2one(
        "fleetone.vehicle.meter", required=True, readonly=True, ondelete="restrict", index=True,
    )
    replacement_date = fields.Datetime(required=True, readonly=True, index=True)
    old_close_value = fields.Float(digits=(16, 4), readonly=True)
    old_lifetime_value = fields.Float(digits=(16, 4), readonly=True)
    new_start_value = fields.Float(digits=(16, 4), readonly=True)
    new_reading_offset = fields.Float(digits=(16, 4), readonly=True)
    carry_pm_schedules_requested = fields.Boolean(readonly=True)
    copy_recent_readings = fields.Boolean(readonly=True)
    note = fields.Text(readonly=True)
    created_by_id = fields.Many2one(
        "res.users", default=lambda self: self.env.user, required=True, readonly=True,
    )
    state = fields.Selection(
        [("completed", "Completed")], default="completed", required=True, readonly=True, index=True,
    )
    document_count = fields.Integer(compute="_compute_document_count")

    @api.constrains(
        "old_meter_id", "new_meter_id", "replacement_date",
        "old_close_value", "new_start_value", "new_reading_offset",
    )
    def _check_replacement_integrity(self):
        for rec in self:
            if rec.old_meter_id and rec.new_meter_id:
                if rec.old_meter_id == rec.new_meter_id:
                    raise ValidationError(_("Old Meter and New Meter must be different records."))
                if rec.old_meter_id.vehicle_id != rec.new_meter_id.vehicle_id:
                    raise ValidationError(_("Old Meter and New Meter must belong to the same Unit."))
                if rec.old_meter_id.meter_type != rec.new_meter_id.meter_type:
                    raise ValidationError(_("Replacement must retain the same Meter Type."))
                if rec.old_meter_id.uom != rec.new_meter_id.uom:
                    raise ValidationError(_("Replacement must retain the same Unit of Measure."))
            if rec.old_close_value < 0 or rec.new_start_value < 0:
                raise ValidationError(_("Replacement readings cannot be negative."))
            expected = rec.old_lifetime_value - rec.new_start_value
            if abs(expected - rec.new_reading_offset) > 0.0001:
                raise ValidationError(_("Replacement continuity offset does not reconcile."))

    def _compute_document_count(self):
        document_model = self.env["fleetone.document"]
        for rec in self:
            rec.document_count = document_model.search_count([
                ("meter_replacement_id", "=", rec.id)
            ])

    @api.model_create_multi
    def create(self, vals_list):
        if not self.env.user.has_group("fleetone_meter.group_fleetone_meter_manager"):
            raise AccessError(_("FleetOne Meter Manager access is required to replace a Meter."))
        clean = []
        for source_vals in vals_list:
            vals = dict(source_vals)
            if not vals.get("code") or vals.get("code") == "New":
                vals["code"] = self.env["ir.sequence"].next_by_code("fleetone.meter.replacement") or "New"
            clean.append(vals)
        return super().create(clean)

    def write(self, vals):
        raise UserError(_("Meter Replacement evidence is immutable. Create a correction note/document instead."))

    def unlink(self):
        raise UserError(_("Meter Replacement evidence cannot be deleted."))

    def action_open_old_meter(self):
        self.ensure_one()
        return self.old_meter_id.action_open_record()

    def action_open_new_meter(self):
        self.ensure_one()
        return self.new_meter_id.action_open_record()

    def action_open_documents(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Meter Replacement Documents"),
            "res_model": "fleetone.document",
            "view_mode": "list,form",
            "domain": [("meter_replacement_id", "=", self.id)],
            "context": {
                "default_document_scope": "meter",
                "default_vehicle_id": self.vehicle_id.id,
                "default_meter_replacement_id": self.id,
            },
        }

    def action_open_record(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Meter Replacement"),
            "res_model": self._name,
            "view_mode": "form",
            "res_id": self.id,
            "target": "current",
        }

