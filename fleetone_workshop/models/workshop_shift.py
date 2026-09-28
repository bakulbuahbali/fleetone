# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError
from .common import require_workshop_manager


class FleetOneWorkshopShift(models.Model):
    _name = "fleetone.workshop.shift"
    _description = "FleetOne Workshop Shift"
    _order = "site_id, sequence, start_hour, id"

    name = fields.Char(required=True)
    code = fields.Char(required=True, index=True)
    sequence = fields.Integer(default=10)
    active = fields.Boolean(default=True)
    site_id = fields.Many2one("fleetone.workshop.site", required=True, ondelete="restrict", index=True)
    company_id = fields.Many2one(related="site_id.company_id", store=True, readonly=True, index=True)
    start_hour = fields.Float(required=True, default=8.0)
    end_hour = fields.Float(required=True, default=17.0)
    break_hours = fields.Float(default=1.0)
    capacity_hours = fields.Float(compute="_compute_capacity_hours", store=True)
    notes = fields.Text()

    _site_code_unique = models.Constraint(
        "UNIQUE(site_id, code)",
        "Workshop Shift code must be unique inside a Workshop Site.",
    )

    @api.depends("start_hour", "end_hour", "break_hours")
    def _compute_capacity_hours(self):
        for rec in self:
            rec.capacity_hours = max((rec.end_hour - rec.start_hour) - rec.break_hours, 0.0)

    @api.model_create_multi
    def create(self, vals_list):
        require_workshop_manager(self.env)
        vals_list = [dict(vals, code=(vals.get("code") or "").strip().upper()) for vals in vals_list]
        records = super().create(vals_list)
        records._validate_shift()
        return records

    def write(self, vals):
        require_workshop_manager(self.env)
        vals = dict(vals)
        if "code" in vals:
            vals["code"] = (vals.get("code") or "").strip().upper()
        result = super().write(vals)
        self._validate_shift()
        return result

    def unlink(self):
        require_workshop_manager(self.env)
        if self.env["fleetone.workshop.assignment"].search_count([("shift_id", "in", self.ids)]):
            raise AccessError(_("Workshop Shifts referenced by assignments cannot be deleted. Archive them instead."))
        return super().unlink()

    @api.constrains("code", "start_hour", "end_hour", "break_hours")
    def _validate_shift(self):
        for rec in self:
            if not 0 <= rec.start_hour < 24 or not 0 < rec.end_hour <= 24 or rec.end_hour <= rec.start_hour:
                raise ValidationError(_("Shift start/end must form a valid same-day time range."))
            if rec.break_hours < 0 or rec.break_hours >= rec.end_hour - rec.start_hour:
                raise ValidationError(_("Shift break hours must be non-negative and shorter than the shift."))

