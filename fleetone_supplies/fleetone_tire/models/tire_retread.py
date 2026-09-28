
# -*- coding: utf-8 -*-
"""FleetWise Tire Retread cost and tread-renewal history."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError

from .common import _TIRE_EVENT_POST_TOKEN, _TIRE_INTERNAL_TOKEN, require_tire_user


class FleetOneTireRetread(models.Model):
    _name = "fleetone.tire.retread"
    _description = "FleetOne Tire Retread"
    _inherit = ["mail.thread"]
    _order = "event_date desc, id desc"

    name = fields.Char(required=True, default="New", readonly=True, copy=False, index=True)
    company_id = fields.Many2one("res.company", required=True, default=lambda self: self.env.company, index=True)
    tire_id = fields.Many2one("fleetone.tire", required=True, ondelete="restrict", tracking=True, check_company=True,
        domain="[('company_id','=',company_id),('state','!=','scrapped')]", index=True)
    state = fields.Selection([("draft", "Draft"), ("posted", "Posted")], default="draft", required=True, copy=False, index=True, tracking=True)
    event_date = fields.Date(required=True, default=fields.Date.context_today, tracking=True, index=True)
    vendor_id = fields.Many2one("fleetone.vendor", required=True, ondelete="restrict", tracking=True, check_company=True,
        domain="[('company_id','=',company_id),('active','=',True)]")
    cost = fields.Monetary(currency_field="currency_id", tracking=True)
    currency_id = fields.Many2one("res.currency", related="company_id.currency_id", store=True, readonly=True)
    retread_batch = fields.Char(index=True, tracking=True)
    tread_depth_after = fields.Float(digits=(16, 3), tracking=True)
    anticipated_distance_after = fields.Float(digits=(16, 2), tracking=True)
    posted_by_id = fields.Many2one("res.users", readonly=True, copy=False)
    posted_at = fields.Datetime(readonly=True, copy=False)
    note = fields.Text()

    _name_company_unique = models.Constraint("UNIQUE(name, company_id)", "Tire Retread number must be unique per company.")
    _cost_nonnegative = models.Constraint("CHECK(cost >= 0)", "Tire Retread cost cannot be negative.")
    _tread_nonnegative = models.Constraint("CHECK(tread_depth_after >= 0)", "Retread tread depth cannot be negative.")
    _distance_nonnegative = models.Constraint("CHECK(anticipated_distance_after >= 0)", "Retread anticipated distance cannot be negative.")

    @api.model_create_multi
    def create(self, vals_list):
        require_tire_user(self.env)
        for vals in vals_list:
            if vals.get("name", "New") == "New":
                vals["name"] = self.env["ir.sequence"].next_by_code("fleetone.tire.retread") or "New"
            if vals.get("state", "draft") != "draft" or vals.get("posted_by_id") or vals.get("posted_at"):
                raise AccessError(_("Tire Retread records must start in Draft."))
        return super().create(vals_list)

    def write(self, vals):
        trusted = self.env.context.get("_fleetone_tire_event_post_token") is _TIRE_EVENT_POST_TOKEN
        if not trusted:
            require_tire_user(self.env)
            if {"state", "posted_by_id", "posted_at"}.intersection(vals):
                raise AccessError(_("Tire Retread status/evidence is workflow controlled."))
            if self.filtered(lambda r: r.state == "posted") and set(vals) - {"note"}:
                raise AccessError(_("Posted Tire Retread records are immutable except for Note."))
        return super().write(vals)

    def unlink(self):
        require_tire_user(self.env)
        if self.filtered(lambda r: r.state == "posted"):
            raise UserError(_("Posted Tire Retread records cannot be deleted."))
        return super().unlink()

    @api.constrains("company_id", "tire_id", "vendor_id")
    def _check_scope(self):
        for rec in self:
            if rec.tire_id.company_id != rec.company_id or rec.vendor_id.company_id != rec.company_id:
                raise ValidationError(_("Tire, Retread Vendor and Retread record must belong to the same company."))

    def action_post(self):
        require_tire_user(self.env)
        for rec in self:
            if rec.state != "draft":
                raise UserError(_("Only Draft Tire Retread records can be posted."))
            rec._check_scope()
            values = {}
            if rec.tread_depth_after:
                values.update({
                    "original_tread_depth": rec.tread_depth_after,
                    "current_tread_depth": rec.tread_depth_after,
                })
            if rec.anticipated_distance_after:
                # FleetWise compares Anticipated Miles with total Actual Miles.
                # A retread renews expected remaining service without erasing
                # mileage accumulated before the retread.
                if rec.tire_id.state == "mounted":
                    rec.tire_id._checkpoint_distance(event_date=fields.Datetime.now())
                values["anticipated_distance"] = (
                    rec.tire_id.distance_accumulated + rec.anticipated_distance_after
                )
            if values:
                rec.tire_id.with_context(_fleetone_tire_internal_token=_TIRE_INTERNAL_TOKEN).write(values)
            rec.with_context(_fleetone_tire_event_post_token=_TIRE_EVENT_POST_TOKEN).write({
                "state": "posted", "posted_by_id": self.env.user.id, "posted_at": fields.Datetime.now(),
            })
            self.env["fleetone.vendor.history"].sudo().log_event(
                vendor=rec.vendor_id,
                event_type="service",
                summary=_("Tire retread service"),
                reference=rec.name,
                source_model=rec._name,
                source_res_id=rec.id,
                amount_total=rec.cost,
                vehicle=rec.tire_id.vehicle_id,
                responsible=self.env.user,
                notes=rec.note,
                direction="in",
                company=rec.company_id,
            )
            rec.tire_id.message_post(body=_("Tire Retread posted: %s") % rec.name)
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


