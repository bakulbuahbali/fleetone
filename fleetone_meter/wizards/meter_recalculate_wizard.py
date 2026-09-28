# -*- coding: utf-8 -*-
"""Re-evaluate meter validation/deltas after back-dated operational evidence."""

from odoo import fields, models, _
from odoo.exceptions import AccessError, ValidationError


class FleetOneMeterRecalculateWizard(models.TransientModel):
    _name = "fleetone.meter.recalculate.wizard"
    _description = "FleetOne Recalculate Meter Chain"

    meter_id = fields.Many2one("fleetone.vehicle.meter", required=True)
    date_from = fields.Datetime()
    date_to = fields.Datetime()
    dry_run = fields.Boolean(default=True)
    result_text = fields.Text(readonly=True)

    def action_recalculate(self):
        self.ensure_one()
        if not self.env.user.has_group("fleetone_meter.group_fleetone_meter_manager"):
            raise AccessError(_("FleetOne Meter Manager access is required to recalculate a Meter chain."))
        if self.date_from and self.date_to and self.date_to < self.date_from:
            raise ValidationError(_("End Date cannot precede Start Date."))

        domain = [("meter_id", "=", self.meter_id.id), ("state", "=", "posted")]
        if self.date_from:
            domain.append(("date", ">=", self.date_from))
        if self.date_to:
            domain.append(("date", "<=", self.date_to))
        readings = self.env["fleetone.vehicle.meter.line"].search(domain, order="date, id")

        valid = warning = error = 0
        for reading in readings:
            state, note = reading._evaluate_for_post()
            if state == "error":
                error += 1
            elif state == "warning":
                warning += 1
            else:
                valid += 1
            if not self.dry_run:
                reading._internal_write({
                    "validation_state": state,
                    "validation_note": note,
                })

        text = _(
            "Reviewed %(total)s Posted readings: %(valid)s valid, %(warning)s warning, %(error)s error. "
            "Business readings were not rewritten."
        ) % {
            "total": len(readings),
            "valid": valid,
            "warning": warning,
            "error": error,
        }
        self.result_text = text
        return {
            "type": "ir.actions.act_window",
            "name": _("Recalculate Meter Chain"),
            "res_model": self._name,
            "view_mode": "form",
            "res_id": self.id,
            "target": "new",
        }

