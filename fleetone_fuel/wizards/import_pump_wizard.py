


# -*- coding: utf-8 -*-
"""Safe CSV Pump Interface import. Import creates Draft Fuel Tickets only."""

import base64
import csv
import hashlib
import io
import math

from odoo import fields, models, _
from odoo.exceptions import AccessError, ValidationError

from odoo.addons.fleetone_fuel.models.common import _FUEL_IMPORT_TOKEN, _FUEL_LIFECYCLE_TOKEN


class FleetOneFuelImportPumpWizard(models.TransientModel):
    _name = "fleetone.fuel.import.pump.wizard"
    _description = "Fuel Pump Interface Import"

    company_id = fields.Many2one("res.company", required=True, default=lambda self: self.env.company)
    upload = fields.Binary(required=True, attachment=False)
    filename = fields.Char(required=True)
    delimiter = fields.Selection([(",", "Comma"), (";", "Semicolon"), ("\t", "Tab")], required=True, default=lambda self: self.env.company.fleetone_fuel_import_delimiter or ",")

    def _parse_datetime(self, value):
        try:
            return fields.Datetime.to_datetime(value)
        except Exception as exc:
            raise ValidationError(_("Invalid transaction_datetime '%s'. Use an Odoo-compatible date/time value.") % value) from exc

    def action_import(self):
        self.ensure_one()
        if not self.env.user.has_group("fleetone_fuel.group_fleetone_fuel_integration"):
            raise AccessError(_("FleetOne Fuel Integration Operator access is required."))
        if not self.company_id.fleetone_enable_fuel_pump_interface:
            raise ValidationError(_("Enable Fuel Pump Interface in FleetOne company settings first."))
        raw = base64.b64decode(self.upload or b"")
        if not raw:
            raise ValidationError(_("The uploaded pump file is empty."))
        digest = hashlib.sha256(raw).hexdigest()
        try:
            text = raw.decode("utf-8-sig")
        except UnicodeDecodeError as exc:
            raise ValidationError(_("Pump Interface file must be UTF-8 text.")) from exc
        delimiter = "\t" if self.delimiter == "\t" else self.delimiter
        reader = csv.DictReader(io.StringIO(text), delimiter=delimiter)
        required = {"external_reference", "transaction_datetime", "pump_code", "unit_id", "quantity", "meter_reading", "unit_cost"}
        if not reader.fieldnames or not required.issubset({(x or "").strip() for x in reader.fieldnames}):
            raise ValidationError(_("Pump CSV requires headers: %s") % ", ".join(sorted(required)))
        if self.env["fleetone.fuel.import.batch"].search_count([("company_id", "=", self.company_id.id), ("file_hash", "=", digest)]):
            raise ValidationError(_("This Fuel Pump file has already been imported for the selected company."))
        Batch = self.env["fleetone.fuel.import.batch"].with_context(_fleetone_fuel_import_token=_FUEL_IMPORT_TOKEN)
        Line = self.env["fleetone.fuel.import.line"].with_context(_fleetone_fuel_import_token=_FUEL_IMPORT_TOKEN)
        batch = Batch.create({"company_id": self.company_id.id, "filename": self.filename, "file_hash": digest, "delimiter": self.delimiter, "imported_by_id": self.env.user.id})
        success = errors = rows = 0
        for row_number, row in enumerate(reader, start=2):
            rows += 1
            clean = {str(k).strip(): (v or "").strip() for k, v in row.items() if k is not None}
            line_vals = {
                "batch_id": batch.id, "row_number": row_number, "external_reference": clean.get("external_reference"),
                "pump_code": clean.get("pump_code"), "unit_code": clean.get("unit_id"),
                "raw_transaction_date": clean.get("transaction_datetime"), "raw_quantity": clean.get("quantity"),
                "raw_meter": clean.get("meter_reading"), "raw_unit_cost": clean.get("unit_cost"),
            }
            try:
                pump_code = (clean.get("pump_code") or "").upper()
                pump = self.env["fleetone.fuel.pump"].search([
                    ("company_id", "=", self.company_id.id), ("state", "=", "active"),
                    "|", ("code", "=", pump_code), ("external_pump_code", "=", pump_code),
                ], limit=1)
                if not pump:
                    raise ValidationError(_("Unknown or inactive Fuel Pump '%s'.") % pump_code)
                unit_code = (clean.get("unit_id") or "").upper()
                vehicle = self.env["fleet.vehicle"].search([("company_id", "=", self.company_id.id), ("fleetone_unit_id", "=", unit_code)], limit=1)
                if not vehicle:
                    raise ValidationError(_("Unknown FleetOne Unit '%s'.") % unit_code)
                quantity = float(clean.get("quantity") or 0.0)
                meter = float(clean.get("meter_reading") or 0.0)
                unit_cost = float(clean.get("unit_cost") or 0.0)
                if not all(math.isfinite(value) for value in (quantity, meter, unit_cost)):
                    raise ValidationError(_("Quantity, meter reading and unit cost must be finite numbers."))
                if quantity <= 0 or meter < 0 or unit_cost < 0:
                    raise ValidationError(_("Quantity must be positive; meter and unit cost cannot be negative."))
                ticket = self.env["fleetone.fuel.ticket"].with_context(_fleetone_fuel_lifecycle_token=_FUEL_LIFECYCLE_TOKEN).create({
                    "company_id": self.company_id.id, "source_kind": "pump_import", "import_batch_id": batch.id,
                    "external_reference": clean.get("external_reference"), "transaction_date": self._parse_datetime(clean.get("transaction_datetime")),
                    "vehicle_id": vehicle.id, "fuel_type_id": pump.fuel_type_id.id, "tank_id": pump.tank_id.id, "pump_id": pump.id,
                    "uom_id": pump.fuel_type_id.uom_id.id, "quantity": quantity, "meter_reading_value": meter,
                    "external_unit_cost": unit_cost,
                })
                pump.apply_import_snapshot(token=_FUEL_IMPORT_TOKEN)
                line_vals.update({"status": "success", "ticket_id": ticket.id, "message": _("Draft Fuel Ticket created.")})
                success += 1
            except (ValidationError, ValueError, TypeError) as exc:
                line_vals.update({"status": "error", "message": str(exc)})
                errors += 1
            Line.create(line_vals)
        state = "failed" if not success else ("partial" if errors else "imported")
        Batch.with_context(_fleetone_fuel_import_token=_FUEL_IMPORT_TOKEN).browse(batch.id).write({
            "state": state, "row_count": rows, "success_count": success, "error_count": errors,
            "notes": _("Pump import creates Draft Fuel Tickets only; normal validation/posting remains mandatory."),
        })
        return {"type": "ir.actions.act_window", "res_model": "fleetone.fuel.import.batch", "res_id": batch.id, "view_mode": "form", "target": "current"}
