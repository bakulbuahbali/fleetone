# -*- coding: utf-8 -*-
"""Immutable signed point ledger for Driver violation history."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError

from .common import internal_context, is_internal_violation_operation, require_violation_viewer


class FleetOneViolationPointLedger(models.Model):
    _name = "fleetone.violation.point.ledger"
    _description = "FleetOne Violation Point Ledger"
    _order = "entry_date desc, id desc"
    _rec_name = "source_key"
    _check_company_auto = True

    name = fields.Char(required=True, readonly=True)
    source_key = fields.Char(required=True, readonly=True, index=True, copy=False)
    company_id = fields.Many2one("res.company", required=True, readonly=True, index=True)
    driver_id = fields.Many2one("fleetone.driver", required=True, readonly=True, index=True, ondelete="restrict")
    violation_id = fields.Many2one("fleetone.driver.violation", required=True, readonly=True, index=True, ondelete="cascade")
    line_id = fields.Many2one("fleetone.driver.violation.line", readonly=True, index=True, ondelete="set null")
    entry_date = fields.Date(required=True, readonly=True, default=fields.Date.context_today, index=True)
    signed_points = fields.Float(required=True, readonly=True)
    entry_type = fields.Selection(
        [
            ("assessment", "Assessment"),
            ("reversal", "Reversal"),
            ("appeal_adjustment", "Appeal Adjustment"),
            ("manual_adjustment", "Controlled Adjustment"),
        ],
        required=True,
        readonly=True,
        index=True,
    )
    reversed_entry_id = fields.Many2one("fleetone.violation.point.ledger", readonly=True, ondelete="restrict")
    reversal_entry_id = fields.Many2one("fleetone.violation.point.ledger", readonly=True, ondelete="restrict")
    user_id = fields.Many2one("res.users", required=True, readonly=True, default=lambda self:self.env.user, ondelete="restrict")
    note = fields.Text(readonly=True)

    _uniq_violation_point_source_key = models.Constraint(
        "UNIQUE(source_key)", "Violation Point Ledger source key must be unique."
    )

    @api.constrains("company_id","driver_id","violation_id","line_id")
    def _check_scope(self):
        for entry in self:
            if entry.driver_id.company_id != entry.company_id or entry.violation_id.company_id != entry.company_id:
                raise ValidationError(_("Point Ledger Driver, Violation, and Company must match."))
            if entry.line_id and entry.line_id.violation_id != entry.violation_id:
                raise ValidationError(_("Point Ledger Detail must belong to the same Violation."))

    @api.model_create_multi
    def create(self, vals_list):
        if not is_internal_violation_operation(self.env):
            raise AccessError(_("Violation Point Ledger entries are created only by controlled Violation workflows."))
        return super().create(vals_list)

    def write(self, vals):
        if not is_internal_violation_operation(self.env):
            raise AccessError(_("Violation Point Ledger is immutable."))
        if set(vals)-{"reversal_entry_id"}:
            raise AccessError(_("Only the internal reversal link may be completed after Point Ledger creation."))
        return super().write(vals)

    def unlink(self):
        raise AccessError(_("Violation Point Ledger is immutable."))

    def action_open_violation(self):
        self.ensure_one(); require_violation_viewer(self.env)
        return {"type":"ir.actions.act_window","name":_("Violation"),"res_model":"fleetone.driver.violation","res_id":self.violation_id.id,"view_mode":"form","target":"current"}

    def action_open_driver(self):
        self.ensure_one(); require_violation_viewer(self.env)
        return {"type":"ir.actions.act_window","name":_("Driver"),"res_model":"fleetone.driver","res_id":self.driver_id.id,"view_mode":"form","target":"current"}
