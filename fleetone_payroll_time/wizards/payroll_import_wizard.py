# -*- coding: utf-8 -*-
"""Controlled CSV/XLSX import into a Draft Payroll Period."""
import base64
import csv
from io import BytesIO, StringIO

from odoo import fields, models, _
from odoo.exceptions import UserError, ValidationError

from ..models.common import require_payroll_user


class FleetOnePayrollImportWizard(models.TransientModel):
    _name = "fleetone.payroll.import.wizard"
    _description = "FleetOne Payroll Time Import Wizard"

    period_id = fields.Many2one("fleetone.payroll.period", required=True, ondelete="cascade")
    file_data = fields.Binary(required=True, attachment=False)
    file_name = fields.Char(required=True)
    default_cost_rate = fields.Monetary(currency_field="currency_id", default=0.0)
    currency_id = fields.Many2one(related="period_id.currency_id", readonly=True)

    def _rows_from_csv(self, raw):
        text = raw.decode("utf-8-sig")
        return list(csv.DictReader(StringIO(text)))

    def _rows_from_xlsx(self, raw):
        try:
            from openpyxl import load_workbook
        except ImportError as exc:
            raise UserError(_("XLSX import requires openpyxl in the Odoo Python environment. Use CSV or install openpyxl.")) from exc
        workbook = load_workbook(BytesIO(raw), read_only=True, data_only=True)
        sheet = workbook.active
        rows = list(sheet.iter_rows(values_only=True))
        if not rows:
            return []
        headers = [str(value or "").strip() for value in rows[0]]
        return [dict(zip(headers, values)) for values in rows[1:] if any(value not in (None, "") for value in values)]

    @staticmethod
    def _normalize_row(row):
        normalized = {}
        for key, value in row.items():
            clean = str(key or "").strip().lower().replace(" ", "_").replace("-", "_")
            normalized[clean] = value
        return normalized

    @staticmethod
    def _float(value, label, row_number):
        if value in (None, ""):
            return 0.0
        try:
            return float(value)
        except (TypeError, ValueError) as exc:
            raise ValidationError(_("Row %(row)s: %(label)s must be numeric.") % {"row": row_number, "label": label}) from exc

    def action_import(self):
        self.ensure_one()
        require_payroll_user(self.env)
        if self.period_id.state != "draft":
            raise UserError(_("Payroll Time can only be imported into a Draft Payroll Period."))
        raw = base64.b64decode(self.file_data or b"")
        suffix = (self.file_name or "").lower().rsplit(".", 1)[-1]
        if suffix == "csv":
            rows = self._rows_from_csv(raw)
        elif suffix == "xlsx":
            rows = self._rows_from_xlsx(raw)
        else:
            raise UserError(_("Supported import formats are .csv and .xlsx."))
        if not rows:
            raise UserError(_("The import file contains no data rows."))

        Driver = self.env["fleetone.driver"].with_context(active_test=False)
        Vehicle = self.env["fleet.vehicle"].with_context(active_test=False)
        Line = self.env["fleetone.payroll.time.line"]
        created = Line
        for index, raw_row in enumerate(rows, start=2):
            row = self._normalize_row(raw_row)
            driver_code = str(row.get("driver_code") or "").strip()
            if not driver_code:
                raise ValidationError(_("Row %s: driver_code is required.") % index)
            driver = Driver.search([("company_id", "=", self.period_id.company_id.id), ("code", "=", driver_code)], limit=1)
            if not driver:
                raise ValidationError(_("Row %(row)s: FleetOne Driver code '%(code)s' was not found in company %(company)s.") % {"row": index, "code": driver_code, "company": self.period_id.company_id.display_name})
            work_date = fields.Date.to_date(row.get("date") or row.get("work_date"))
            if not work_date:
                raise ValidationError(_("Row %s: date is required (YYYY-MM-DD recommended).") % index)
            regular = self._float(row.get("regular_hours"), "regular_hours", index)
            overtime = self._float(row.get("overtime_hours"), "overtime_hours", index)
            multiplier = self._float(row.get("overtime_multiplier") or 1.5, "overtime_multiplier", index)
            rate = self._float(row.get("cost_rate") if row.get("cost_rate") not in (None, "") else self.default_cost_rate, "cost_rate", index)
            vehicle = Vehicle
            unit_id = str(row.get("unit_id") or row.get("vehicle_unit_id") or "").strip()
            if unit_id:
                vehicle = Vehicle.search([("fleetone_unit_id", "=", unit_id)], limit=1)
                if not vehicle:
                    raise ValidationError(_("Row %(row)s: Unit ID '%(unit)s' was not found.") % {"row": index, "unit": unit_id})
            source_reference = str(row.get("source_reference") or row.get("reference") or "").strip() or False
            created |= Line.create({
                "period_id": self.period_id.id,
                "work_date": work_date,
                "driver_id": driver.id,
                "regular_hours": regular,
                "overtime_hours": overtime,
                "overtime_multiplier": multiplier,
                "cost_rate": rate,
                "source": "import",
                "source_reference": source_reference,
                "vehicle_id": vehicle.id if vehicle else False,
                "note": str(row.get("note") or row.get("notes") or "").strip() or False,
            })
        self.period_id._log_event("import", _("Payroll Time imported."), _("Imported rows: %s") % len(created))
        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {"title": _("Payroll Time Import"), "message": _("%(count)s payroll rows imported successfully.") % {"count": len(created)}, "type": "success", "sticky": False},
        }

