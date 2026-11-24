


# -*- coding: utf-8 -*-
"""Pump-interface import audit evidence.

A pump file creates Draft Fuel Tickets only. Posting remains the normal Fuel
workflow so imported rows never bypass validation, stock, meter or security.
"""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError

from .common import _FUEL_IMPORT_TOKEN


class FleetOneFuelImportBatch(models.Model):
    _name = "fleetone.fuel.import.batch"
    _description = "FleetOne Fuel Pump Import Batch"
    _inherit = ["mail.thread"]
    _order = "imported_at desc, id desc"

    name = fields.Char(required=True, default="New", readonly=True, copy=False, index=True)
    company_id = fields.Many2one("res.company", required=True, default=lambda self: self.env.company, readonly=True, index=True)
    state = fields.Selection([
        ("processing", "Processing"), ("imported", "Imported"), ("partial", "Partial"), ("failed", "Failed")
    ], required=True, default="processing", readonly=True, copy=False, index=True)
    filename = fields.Char(readonly=True)
    file_hash = fields.Char(readonly=True, index=True)
    imported_at = fields.Datetime(default=fields.Datetime.now, readonly=True, index=True)
    imported_by_id = fields.Many2one("res.users", default=lambda self: self.env.user, readonly=True)
    delimiter = fields.Char(readonly=True)
    row_count = fields.Integer(readonly=True)
    success_count = fields.Integer(readonly=True)
    error_count = fields.Integer(readonly=True)
    line_ids = fields.One2many("fleetone.fuel.import.line", "batch_id", readonly=True)
    ticket_ids = fields.One2many("fleetone.fuel.ticket", "import_batch_id", readonly=True)
    ticket_count = fields.Integer(compute="_compute_ticket_count")
    notes = fields.Text(readonly=True)

    _hash_company_unique = models.Constraint("UNIQUE(company_id, file_hash)", "The same Fuel Pump file cannot be imported twice for the same company.")

    @api.model_create_multi
    def create(self, vals_list):
        if self.env.context.get("_fleetone_fuel_import_token") is not _FUEL_IMPORT_TOKEN:
            raise AccessError(_("Fuel Pump Import batches can only be created by the controlled Import wizard."))
        for vals in vals_list:
            if vals.get("name", "New") == "New":
                vals["name"] = self.env["ir.sequence"].next_by_code("fleetone.fuel.import.batch") or "New"
        return super().create(vals_list)

    def write(self, vals):
        if self.env.context.get("_fleetone_fuel_import_token") is not _FUEL_IMPORT_TOKEN:
            raise AccessError(_("Fuel Pump Import evidence is immutable."))
        return super().write(vals)

    def unlink(self):
        raise AccessError(_("Fuel Pump Import evidence cannot be deleted."))

    def copy(self, default=None):
        raise AccessError(_("Fuel Pump Import batches cannot be duplicated."))

    def _compute_ticket_count(self):
        for rec in self:
            rec.ticket_count = len(rec.ticket_ids)

    def action_view_tickets(self):
        self.ensure_one()
        return {"type": "ir.actions.act_window", "name": _("Imported Fuel Tickets"), "res_model": "fleetone.fuel.ticket", "view_mode": "list,form", "domain": [("import_batch_id", "=", self.id)]}


class FleetOneFuelImportLine(models.Model):
    _name = "fleetone.fuel.import.line"
    _description = "FleetOne Fuel Pump Import Line"
    _order = "batch_id, row_number, id"

    batch_id = fields.Many2one("fleetone.fuel.import.batch", required=True, ondelete="cascade", readonly=True, index=True)
    company_id = fields.Many2one("res.company", related="batch_id.company_id", store=True, readonly=True, index=True)
    row_number = fields.Integer(required=True, readonly=True)
    status = fields.Selection([("success", "Success"), ("error", "Error")], required=True, readonly=True, index=True)
    external_reference = fields.Char(readonly=True, index=True)
    pump_code = fields.Char(readonly=True)
    unit_code = fields.Char(readonly=True)
    raw_transaction_date = fields.Char(readonly=True)
    raw_quantity = fields.Char(readonly=True)
    raw_meter = fields.Char(readonly=True)
    raw_unit_cost = fields.Char(readonly=True)
    ticket_id = fields.Many2one("fleetone.fuel.ticket", readonly=True, ondelete="set null")
    message = fields.Text(readonly=True)

    _row_batch_unique = models.Constraint("UNIQUE(batch_id, row_number)", "Pump Import row number must be unique within its batch.")

    @api.model_create_multi
    def create(self, vals_list):
        if self.env.context.get("_fleetone_fuel_import_token") is not _FUEL_IMPORT_TOKEN:
            raise AccessError(_("Fuel Pump Import lines can only be created by the controlled Import wizard."))
        return super().create(vals_list)

    def write(self, vals):
        raise AccessError(_("Fuel Pump Import lines are immutable evidence."))

    def unlink(self):
        raise AccessError(_("Fuel Pump Import lines cannot be deleted."))

    def action_open_ticket(self):
        self.ensure_one()
        return {"type": "ir.actions.act_window", "res_model": "fleetone.fuel.ticket", "res_id": self.ticket_id.id, "view_mode": "form"} if self.ticket_id else False
