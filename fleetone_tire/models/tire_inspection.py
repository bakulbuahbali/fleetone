# -*- coding: utf-8 -*-
"""Tire tread/condition inspection with controlled master snapshot update."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError

from .common import _TIRE_EVENT_POST_TOKEN, require_tire_user


class FleetOneTireInspection(models.Model):
    _name = "fleetone.tire.inspection"
    _description = "FleetOne Tire Inspection"
    _inherit = ["mail.thread"]
    _order = "inspection_date desc, id desc"

    name = fields.Char(required=True, default="New", readonly=True, copy=False, index=True)
    company_id = fields.Many2one("res.company", required=True, default=lambda self: self.env.company, index=True)
    tire_id = fields.Many2one("fleetone.tire", required=True, ondelete="restrict", tracking=True, check_company=True,
        domain="[('company_id','=',company_id),('state','!=','scrapped')]", index=True)
    state = fields.Selection([("draft", "Draft"), ("posted", "Posted")], default="draft", required=True, copy=False, index=True, tracking=True)
    inspection_date = fields.Date(required=True, default=fields.Date.context_today, index=True, tracking=True)
    vehicle_id = fields.Many2one("fleet.vehicle", readonly=True, copy=False, ondelete="set null", index=True)
    location_id = fields.Many2one("fleetone.tire.location", readonly=True, copy=False, ondelete="set null", index=True)
    tread_depth = fields.Float(required=True, digits=(16, 3), tracking=True)
    pressure = fields.Float(digits=(16, 2), tracking=True)
    condition = fields.Selection(
        [("good", "Good"), ("watch", "Watch"), ("repair", "Repair"), ("replace", "Replace")],
        default="good", required=True, tracking=True,
    )
    recommendation = fields.Selection(
        [("continue", "Continue Service"), ("rotate", "Rotate"), ("repair", "Repair"), ("retread", "Retread"), ("replace", "Replace / Scrap")],
        default="continue", required=True, tracking=True,
    )
    inspector_user_id = fields.Many2one("res.users", default=lambda self: self.env.user, tracking=True)
    posted_by_id = fields.Many2one("res.users", readonly=True, copy=False)
    posted_at = fields.Datetime(readonly=True, copy=False)
    note = fields.Text()

    _name_company_unique = models.Constraint("UNIQUE(name, company_id)", "Tire Inspection number must be unique per company.")
    _tread_nonnegative = models.Constraint("CHECK(tread_depth >= 0)", "Inspection tread depth cannot be negative.")
    _pressure_nonnegative = models.Constraint("CHECK(pressure >= 0)", "Tire pressure cannot be negative.")

    @api.model_create_multi
    def create(self, vals_list):
        require_tire_user(self.env)
        for vals in vals_list:
            if vals.get("name", "New") == "New":
                vals["name"] = self.env["ir.sequence"].next_by_code("fleetone.tire.inspection") or "New"
            if vals.get("state", "draft") != "draft" or vals.get("posted_by_id") or vals.get("posted_at"):
                raise AccessError(_("Tire Inspections must start in Draft."))
        return super().create(vals_list)

    def write(self, vals):
        trusted = self.env.context.get("_fleetone_tire_event_post_token") is _TIRE_EVENT_POST_TOKEN
        if not trusted:
            require_tire_user(self.env)
            if {"state", "vehicle_id", "location_id", "posted_by_id", "posted_at"}.intersection(vals):
                raise AccessError(_("Tire Inspection status/evidence is workflow controlled."))
            if self.filtered(lambda r: r.state == "posted") and set(vals) - {"note"}:
                raise AccessError(_("Posted Tire Inspections are immutable except for Note."))
        return super().write(vals)

    def unlink(self):
        require_tire_user(self.env)
        if self.filtered(lambda r: r.state == "posted"):
            raise UserError(_("Posted Tire Inspections cannot be deleted."))
        return super().unlink()

    @api.constrains("company_id", "tire_id", "tread_depth")
    def _check_scope(self):
        for rec in self:
            if rec.tire_id.company_id != rec.company_id:
                raise ValidationError(_("Tire and Inspection must belong to the same company."))
            if rec.tire_id.original_tread_depth and rec.tread_depth > rec.tire_id.original_tread_depth:
                raise ValidationError(_("Inspection tread depth cannot exceed the Tire lifecycle original tread depth."))

    def action_post(self):
        require_tire_user(self.env)
        for rec in self:
            if rec.state != "draft":
                raise UserError(_("Only Draft Tire Inspections can be posted."))
            rec._check_scope()
            if rec.tire_id.state == "scrapped":
                raise UserError(_("A scrapped Tire cannot receive new service events."))
            rec.tire_id.write({"current_tread_depth": rec.tread_depth})
            rec.with_context(_fleetone_tire_event_post_token=_TIRE_EVENT_POST_TOKEN).write({
                "state": "posted", "vehicle_id": rec.tire_id.vehicle_id.id or False,
                "location_id": rec.tire_id.location_id.id or False,
                "posted_by_id": self.env.user.id, "posted_at": fields.Datetime.now(),
            })
            rec.tire_id.message_post(body=_("Tire Inspection posted: %s") % rec.name)
        return True

    def action_open_tire(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "res_model": "fleetone.tire",
            "res_id": self.tire_id.id,
            "view_mode": "form",
        }

    def action_open_record(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "res_model": self._name,
            "res_id": self.id,
            "view_mode": "form",
            "target": "current",
        }


