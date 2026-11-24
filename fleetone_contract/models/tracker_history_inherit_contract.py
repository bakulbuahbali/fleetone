
# -*- coding: utf-8 -*-
# Part of FleetOne (Odoo 19 CE). See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class FleetoneTrackerHistory(models.Model):
    _inherit = "fleetone.tracker.history"

    contract_bridge_enabled = fields.Boolean(
        string="Contract Bridge Enabled",
        default=True,
        help="Enable safe preparation for contract-owned pricing and revenue comparison.",
    )
    contract_bridge_state = fields.Selection(
        selection=[
            ("pending", "Pending"),
            ("prepared", "Prepared"),
            ("matched", "Matched"),
            ("variance", "Variance"),
            ("error", "Error"),
        ],
        string="Contract Bridge State",
        default="pending",
        copy=False,
        tracking=True,
    )
    contract_reference = fields.Char(
        string="Contract Reference",
        copy=False,
        help="Future contract-owned reference identifier.",
    )
    actual_revenue_amount = fields.Monetary(
        string="Actual Revenue Amount",
        currency_field="currency_id",
        copy=False,
        help="Future contract/invoice-owned actual recognized revenue amount.",
    )
    revenue_variance_amount = fields.Monetary(
        string="Revenue Variance Amount",
        currency_field="currency_id",
        compute="_compute_revenue_variance_amount",
        store=True,
        copy=False,
    )
    contract_bridge_note = fields.Text(
        string="Contract Bridge Note",
        copy=False,
    )

    contract_id = fields.Many2one(
        "fleetone.contract",
        string="FleetOne Contract",
        ondelete="set null",
        index=True,
        copy=False,
        help="Formal Contract matched to this immutable Tracker commercial evidence.",
    )
    contract_line_id = fields.Many2one(
        "fleetone.contract.line",
        string="Contract Rate / SLA Line",
        ondelete="set null",
        copy=False,
    )

    @api.depends("should_have_earned", "actual_revenue_amount")
    def _compute_revenue_variance_amount(self):
        for record in self:
            record.revenue_variance_amount = (record.actual_revenue_amount or 0.0) - (record.should_have_earned or 0.0)

    def _prepare_contract_bridge_payload(self):
        self.ensure_one()
        return {
            "history_id": self.id,
            "history_code": self.code,
            "company_id": self.company_id.id,
            "tracker_unit_id": self.tracker_unit_id.id,
            "location_id": self.location_id.id,
            "location_code": self.location_code,
            "location_name": self.location_name,
            "location_partner_id": self.location_partner_id.id or False,
            "tracker_rate_id": self.tracker_rate_id.id or False,
            "tracker_rate_code": self.tracker_rate_code,
            "tracker_rate_name": self.tracker_rate_name,
            "should_have_earned": self.should_have_earned,
            "actual_revenue_amount": self.actual_revenue_amount,
            "revenue_variance_amount": self.revenue_variance_amount,
            "earnings_computation_state": self.earnings_computation_state,
        }

    def action_prepare_contract_bridge(self):
        for record in self:
            if not record.contract_bridge_enabled:
                record.contract_bridge_state = "pending"
                record.contract_bridge_note = _("Contract bridge is disabled.")
                continue

            if not record.tracker_rate_id:
                record.contract_bridge_state = "error"
                record.contract_bridge_note = _("Tracker rate is required before contract bridge preparation.")
                continue

            if record.actual_revenue_amount and record.actual_revenue_amount != record.should_have_earned:
                record.contract_bridge_state = "variance"
                record.contract_bridge_note = _(
                    "Expected and actual revenue differ. Review contract or invoice variance."
                )
                continue

            if record.actual_revenue_amount:
                record.contract_bridge_state = "matched"
                record.contract_bridge_note = _("Expected and actual revenue are aligned.")
                continue

            record.contract_bridge_state = "prepared"
            record.contract_bridge_note = _(
                "Contract bridge prepared. Waiting for contract-owned revenue linkage."
            )
        return True

    @api.constrains("actual_revenue_amount")
    def _check_actual_revenue_amount(self):
        for record in self:
            if record.actual_revenue_amount < 0:
                raise ValidationError(_("Actual Revenue Amount cannot be negative."))

    # FUTURE INTEGRATION HOOKS
    # TODO[FleetOne]:
    # Target addon: fleetone_contract
    # Suggested future file: models/contract_line_inherit_tracker_history.py
    # Candidate logic:
    # - bind tracker history to contract line / SLA line
    # - populate actual_revenue_amount from invoice/revenue recognition
    # - use contract_reference as formal commercial link
    # Warning:
    # - commercial document ownership must remain in fleetone_contract.



    def action_open_contract(self):
        self.ensure_one()
        if not self.contract_id:
            return False
        return {
            "type": "ir.actions.act_window",
            "name": _("FleetOne Contract"),
            "res_model": "fleetone.contract",
            "res_id": self.contract_id.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_match_contract(self):
        """Match Tracker evidence to the Unit's effective Primary Contract.

        The legacy bridge preparation remains unchanged. This additive action
        resolves a formal Contract only after the predecessor bridge is ready.
        """
        today = fields.Date.context_today(self)
        Coverage = self.env["fleetone.contract.vehicle"]
        for record in self:
            vehicle = record.tracker_unit_id.vehicle_id if record.tracker_unit_id else False
            if not vehicle:
                raise ValidationError(_("Tracker History must resolve to a Unit before Contract matching."))
            coverage = Coverage.search([
                ("vehicle_id", "=", vehicle.id),
                ("is_primary", "=", True),
                ("active", "=", True),
                ("date_start", "<=", today),
                "|", ("date_end", "=", False), ("date_end", ">=", today),
                ("contract_id.state", "in", ("active", "on_hold")),
            ], order="date_start desc, id desc", limit=1)
            if not coverage:
                raise ValidationError(_("No effective Primary Contract covers this Unit."))
            contract = coverage.contract_id
            contract._validate_resource(vehicle=vehicle, check_date=today, allow_hold=True)
            record.write({
                "contract_id": contract.id,
                "contract_reference": contract.contract_code,
            })
            contract._create_event(
                "bridge",
                _("Tracker History linked to Contract evidence."),
                vehicle=vehicle,
                source_model=record._name,
                source_res_id=record.id,
            )
        return True

