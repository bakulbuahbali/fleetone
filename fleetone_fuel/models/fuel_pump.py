


# -*- coding: utf-8 -*-
"""FleetWise Pump Code master."""

import re

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError

from .common import _FUEL_IMPORT_TOKEN

_CODE_RE = re.compile(r"^[A-Z0-9][A-Z0-9_-]{0,31}$")


class FleetOneFuelPump(models.Model):
    _name = "fleetone.fuel.pump"
    _description = "FleetOne Fuel Pump"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "code, id"

    name = fields.Char(required=True, tracking=True, index=True)
    code = fields.Char(required=True, tracking=True, index=True)
    company_id = fields.Many2one("res.company", related="tank_id.company_id", store=True, readonly=True, index=True)
    tank_id = fields.Many2one("fleetone.fuel.tank", required=True, ondelete="restrict", tracking=True, index=True, domain="[('state', '=', 'active')]")
    fuel_type_id = fields.Many2one("fleetone.fuel.type", related="tank_id.fuel_type_id", store=True, readonly=True)
    state = fields.Selection([("draft", "Draft"), ("active", "Active"), ("hold", "On Hold"), ("retired", "Retired")], default="draft", required=True, tracking=True, index=True)
    active = fields.Boolean(default=True, tracking=True)
    external_pump_code = fields.Char(index=True, tracking=True, help="Identifier used by pump-interface import files.")
    controller_name = fields.Char(tracking=True)
    hose_number = fields.Char(tracking=True)
    meter_counter = fields.Float(digits=(16, 4), tracking=True, help="Operational pump counter snapshot; not a vehicle Meter.")
    last_import_at = fields.Datetime(readonly=True, copy=False)
    notes = fields.Text()
    ticket_count = fields.Integer(compute="_compute_ticket_count")

    _code_company_unique = models.Constraint("UNIQUE(code, company_id)", "Fuel Pump Code must be unique per company.")
    _external_company_unique = models.Constraint("UNIQUE(external_pump_code, company_id)", "External Pump Code must be unique per company.")
    _counter_nonnegative = models.Constraint("CHECK(meter_counter >= 0)", "Pump Meter Counter cannot be negative.")

    @api.model
    def _normalize(self, value):
        return (value or "").strip().upper().replace(" ", "_")

    @api.model_create_multi
    def create(self, vals_list):
        clean = []
        for source in vals_list:
            vals = dict(source)
            vals["code"] = self._normalize(vals.get("code"))
            if vals.get("external_pump_code"):
                vals["external_pump_code"] = self._normalize(vals["external_pump_code"])
            clean.append(vals)
        return super().create(clean)

    def write(self, vals):
        vals = dict(vals)
        if "code" in vals:
            vals["code"] = self._normalize(vals.get("code"))
        if "external_pump_code" in vals and vals.get("external_pump_code"):
            vals["external_pump_code"] = self._normalize(vals["external_pump_code"])
        identity = {"code", "tank_id", "external_pump_code"}
        if identity.intersection(vals):
            for rec in self:
                has_history = self.env["fleetone.fuel.ticket"].search_count([("pump_id", "=", rec.id)], limit=1)
                if rec.state != "draft" or has_history:
                    raise AccessError(_("Fuel Pump identity is frozen after activation or imported/posted history."))
        if self.filtered(lambda r: r.state == "retired") and set(vals) - {"active", "notes"}:
            raise AccessError(_("Retired Fuel Pumps cannot be rewritten."))
        return super().write(vals)

    @api.constrains("code", "external_pump_code")
    def _check_codes(self):
        for rec in self:
            if not _CODE_RE.fullmatch(rec.code or ""):
                raise ValidationError(_("Fuel Pump Code must use 1-32 uppercase letters, numbers, '-' or '_'."))
            if rec.external_pump_code and not _CODE_RE.fullmatch(rec.external_pump_code):
                raise ValidationError(_("External Pump Code must use uppercase letters, numbers, '-' or '_'."))

    def _compute_ticket_count(self):
        Ticket = self.env["fleetone.fuel.ticket"]
        for rec in self:
            rec.ticket_count = Ticket.search_count([("pump_id", "=", rec.id)])

    def _require_manager(self):
        if not self.env.user.has_group("fleetone_fuel.group_fleetone_fuel_manager"):
            raise AccessError(_("FleetOne Fuel Manager access is required."))

    def action_activate(self):
        self._require_manager()
        for rec in self:
            if rec.tank_id.state != "active":
                raise UserError(_("Activate the Fuel Tank before activating its Pump."))
        self.write({"state": "active", "active": True}); return True

    def action_hold(self):
        self._require_manager(); self.write({"state": "hold"}); return True

    def action_retire(self):
        self._require_manager(); self.write({"state": "retired", "active": False}); return True


    def apply_import_snapshot(self, token=None):
        """Narrow trusted import update; no generic Pump write privilege is granted."""
        if token is not _FUEL_IMPORT_TOKEN:
            raise AccessError(_("Invalid Fuel Pump import capability."))
        for rec in self:
            rec.sudo().write({"last_import_at": fields.Datetime.now()})
        return True

    def action_open_tank(self):
        self.ensure_one(); return {"type": "ir.actions.act_window", "res_model": "fleetone.fuel.tank", "res_id": self.tank_id.id, "view_mode": "form"}

    def action_view_tickets(self):
        self.ensure_one(); return {"type": "ir.actions.act_window", "name": _("Fuel Tickets"), "res_model": "fleetone.fuel.ticket", "view_mode": "list,form", "domain": [("pump_id", "=", self.id)]}
