# -*- coding: utf-8 -*-
"""FleetWise Tire Flat / repair cost history."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError

from .common import _TIRE_EVENT_POST_TOKEN, require_tire_user


class FleetOneTireFlat(models.Model):
    _name = "fleetone.tire.flat"
    _description = "FleetOne Tire Flat / Repair"
    _inherit = ["mail.thread"]
    _order = "event_date desc, id desc"

    name = fields.Char(required=True, default="New", readonly=True, copy=False, index=True)
    company_id = fields.Many2one("res.company", required=True, default=lambda self: self.env.company, index=True)
    tire_id = fields.Many2one("fleetone.tire", required=True, ondelete="restrict", tracking=True, check_company=True,
        domain="[('company_id','=',company_id),('state','!=','scrapped')]", index=True)
    state = fields.Selection([("draft", "Draft"), ("posted", "Posted")], default="draft", required=True, copy=False, index=True, tracking=True)
    event_date = fields.Datetime(required=True, default=fields.Datetime.now, tracking=True, index=True)
    vehicle_id = fields.Many2one("fleet.vehicle", readonly=True, copy=False, ondelete="set null", index=True)
    location_id = fields.Many2one("fleetone.tire.location", readonly=True, copy=False, ondelete="set null", index=True)
    vendor_id = fields.Many2one("fleetone.vendor", ondelete="restrict", tracking=True, check_company=True,
        domain="[('company_id','=',company_id),('active','=',True)]")
    cost = fields.Monetary(currency_field="currency_id", tracking=True)
    currency_id = fields.Many2one("res.currency", related="company_id.currency_id", store=True, readonly=True)
    cause = fields.Selection([
        ("puncture", "Puncture"), ("impact", "Impact / Road Hazard"), ("sidewall", "Sidewall"),
        ("valve", "Valve"), ("bead", "Bead"), ("unknown", "Unknown"), ("other", "Other")
    ], default="unknown", tracking=True)
    repairable = fields.Boolean(default=True, tracking=True)
    repair_description = fields.Text()
    posted_by_id = fields.Many2one("res.users", readonly=True, copy=False)
    posted_at = fields.Datetime(readonly=True, copy=False)
    note = fields.Text()

    _name_company_unique = models.Constraint("UNIQUE(name, company_id)", "Tire Flat number must be unique per company.")
    _cost_nonnegative = models.Constraint("CHECK(cost >= 0)", "Tire Flat / Repair cost cannot be negative.")

    @api.model_create_multi
    def create(self, vals_list):
        require_tire_user(self.env)
        for vals in vals_list:
            if vals.get("name", "New") == "New":
                vals["name"] = self.env["ir.sequence"].next_by_code("fleetone.tire.flat") or "New"
            if vals.get("state", "draft") != "draft" or vals.get("posted_by_id") or vals.get("posted_at"):
                raise AccessError(_("Tire Flat records must be created in Draft and posted through the workflow."))
        return super().create(vals_list)

    def write(self, vals):
        trusted = self.env.context.get("_fleetone_tire_event_post_token") is _TIRE_EVENT_POST_TOKEN
        if not trusted:
            require_tire_user(self.env)
            if {"state", "vehicle_id", "location_id", "posted_by_id", "posted_at"}.intersection(vals):
                raise AccessError(_("Tire Flat status/evidence is workflow controlled."))
            if self.filtered(lambda r: r.state == "posted") and set(vals) - {"note"}:
                raise AccessError(_("Posted Tire Flat records are immutable except for Note."))
        return super().write(vals)

    def unlink(self):
        require_tire_user(self.env)
        if self.filtered(lambda r: r.state == "posted"):
            raise UserError(_("Posted Tire Flat records cannot be deleted."))
        return super().unlink()

    @api.constrains("company_id", "tire_id", "vendor_id")
    def _check_scope(self):
        for rec in self:
            if rec.tire_id.company_id != rec.company_id:
                raise ValidationError(_("Tire and Flat record must belong to the same company."))
            if rec.vendor_id and rec.vendor_id.company_id != rec.company_id:
                raise ValidationError(_("Flat / Repair Vendor must belong to the same company."))

    def action_post(self):
        require_tire_user(self.env)
        for rec in self:
            if rec.state != "draft":
                raise UserError(_("Only Draft Tire Flat records can be posted."))
            rec._check_scope()
            if rec.tire_id.state == "scrapped":
                raise UserError(_("A scrapped Tire cannot receive new service events."))
            rec.with_context(_fleetone_tire_event_post_token=_TIRE_EVENT_POST_TOKEN).write({
                "state": "posted", "vehicle_id": rec.tire_id.vehicle_id.id or False,
                "location_id": rec.tire_id.location_id.id or False,
                "posted_by_id": self.env.user.id, "posted_at": fields.Datetime.now(),
            })
            if rec.vendor_id:
                self.env["fleetone.vendor.history"].sudo().log_event(
                    vendor=rec.vendor_id,
                    event_type="service",
                    summary=_("Tire flat / repair service"),
                    reference=rec.name,
                    source_model=rec._name,
                    source_res_id=rec.id,
                    amount_total=rec.cost,
                    vehicle=rec.vehicle_id,
                    responsible=self.env.user,
                    notes=rec.note or rec.repair_description,
                    direction="in",
                    company=rec.company_id,
                )
            rec.tire_id.message_post(body=_("Tire Flat / Repair posted: %s") % rec.name)
        return True

    def action_open_tire(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "res_model": "fleetone.tire",
            "res_id": self.tire_id.id,
            "view_mode": "form",
        }
    def action_open_vendor(self):
        self.ensure_one()
        if not self.vendor_id:
            return False
        return {
            "type": "ir.actions.act_window",
            "res_model": "fleetone.vendor",
            "res_id": self.vendor_id.id,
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


