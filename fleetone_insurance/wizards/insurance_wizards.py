# -*- coding: utf-8 -*-
"""Focused Insurance operational wizards.

These wizards prepare explicit business data and call the protected model
workflows.  They do not own lifecycle authorization themselves.
"""

from datetime import timedelta

from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError

from ..models.common import require_insurance_manager, require_insurance_user


class FleetOneInsurancePolicyRenewWizard(models.TransientModel):
    _name = "fleetone.insurance.policy.renew.wizard"
    _description = "Renew Insurance Policy"

    policy_id = fields.Many2one("fleetone.insurance.policy", required=True, readonly=True)
    new_date_start = fields.Date(required=True)
    new_date_end = fields.Date(required=True)
    copy_coverage = fields.Boolean(default=True)
    copy_units = fields.Boolean(default=True)
    copy_premium_schedule = fields.Boolean(default=False)
    new_external_policy_number = fields.Char()
    note = fields.Text()

    @api.model
    def default_get(self, fields_list):
        values = super().default_get(fields_list)
        policy = self.env["fleetone.insurance.policy"].browse(
            self.env.context.get("default_policy_id")
        )
        if policy:
            duration = max((policy.date_end - policy.date_start).days, 1)
            values.setdefault("new_date_start", policy.date_end + timedelta(days=1))
            values.setdefault("new_date_end", policy.date_end + timedelta(days=duration + 1))
        return values

    @api.constrains("new_date_start", "new_date_end")
    def _check_dates(self):
        for wizard in self:
            if wizard.new_date_end < wizard.new_date_start:
                raise ValidationError(_("Renewal End Date cannot precede Start Date."))

    def action_confirm(self):
        self.ensure_one(); require_insurance_manager(self.env)
        source = self.policy_id
        if source.state == "draft":
            raise UserError(_("A Draft Policy cannot be renewed."))

        values = {
            "name": source.name,
            "company_id": source.company_id.id,
            "insurer_id": source.insurer_id.id,
            "broker_id": source.broker_id.id if source.broker_id else False,
            "contract_id": source.contract_id.id if source.contract_id else False,
            "responsible_user_id": source.responsible_user_id.id,
            "date_start": self.new_date_start,
            "date_end": self.new_date_end,
            "renewal_notice_days": source.renewal_notice_days,
            "auto_renew": source.auto_renew,
            "currency_id": source.currency_id.id,
            "insured_value": source.insured_value,
            "external_policy_number": self.new_external_policy_number,
            "previous_policy_id": source.id,
            "terms_notes": source.terms_notes,
        }
        if self.copy_coverage:
            values["coverage_ids"] = [
                (0, 0, {
                    "coverage_id": line.coverage_id.id,
                    "coverage_limit": line.coverage_limit,
                    "deductible": line.deductible,
                    "rate_percent": line.rate_percent,
                    "effective_date": self.new_date_start,
                    "expiry_date": self.new_date_end,
                    "terms": line.terms,
                    "active": line.active,
                })
                for line in source.coverage_ids
            ]
        if self.copy_units:
            values["vehicle_ids"] = [
                (0, 0, {
                    "vehicle_id": row.vehicle_id.id,
                    "insured_value": row.insured_value,
                    "date_start": self.new_date_start,
                    "date_end": self.new_date_end,
                    "is_primary": False,
                    "active": row.active,
                    "notes": row.notes,
                })
                for row in source.vehicle_ids.filtered("active")
            ]
        if self.copy_premium_schedule:
            values["premium_ids"] = [
                (0, 0, {
                    "premium_type": line.premium_type,
                    "description": line.description,
                    "amount": line.amount,
                    "due_date": False,
                    "payment_reference": False,
                    "note": line.note,
                })
                for line in source.premium_ids
            ]

        renewed = self.env["fleetone.insurance.policy"].create(values)
        source._create_event(
            "policy_renewed",
            _("Renewal Draft created: %s") % renewed.policy_number,
            reason=self.note,
        )
        renewed._create_event(
            "policy_created",
            _("Renewal created from Policy %s") % source.policy_number,
            reason=self.note,
        )
        return {
            "type": "ir.actions.act_window",
            "name": _("Renewal Policy"),
            "res_model": "fleetone.insurance.policy",
            "res_id": renewed.id,
            "view_mode": "form",
            "target": "current",
        }


class FleetOneInsuranceClaimRegisterWizard(models.TransientModel):
    _name = "fleetone.insurance.claim.register.wizard"
    _description = "Register Insurance Claim"

    policy_id = fields.Many2one("fleetone.insurance.policy", required=True)
    vehicle_id = fields.Many2one("fleet.vehicle", required=True)
    repair_order_id = fields.Many2one("fleetone.repair.order")
    assignment_id = fields.Many2one("fleetone.assignment")
    trip_id = fields.Many2one("fleetone.trip")
    driver_id = fields.Many2one("fleetone.driver")
    incident_datetime = fields.Datetime(required=True, default=fields.Datetime.now)
    claim_type = fields.Selection(
        [
            ("collision", "Collision"),
            ("theft", "Theft"),
            ("fire", "Fire"),
            ("natural_disaster", "Natural Disaster"),
            ("third_party", "Third Party Liability"),
            ("personal_accident", "Personal Accident"),
            ("glass", "Glass"),
            ("cargo", "Cargo / Goods"),
            ("other", "Other"),
        ],
        required=True,
        default="collision",
    )
    severity = fields.Selection(
        [("minor", "Minor"), ("moderate", "Moderate"), ("major", "Major"), ("total_loss", "Total Loss")],
        required=True,
        default="minor",
    )
    estimated_loss_amount = fields.Monetary(currency_field="currency_id")
    currency_id = fields.Many2one("res.currency", related="policy_id.currency_id", readonly=True)
    incident_location_id = fields.Many2one("fleetone.location")
    incident_location_text = fields.Char()
    description = fields.Text(required=True)

    @api.onchange("vehicle_id")
    def _onchange_vehicle_id(self):
        for wizard in self:
            if not wizard.vehicle_id:
                continue
            if wizard.vehicle_id.fleetone_primary_insurance_policy_id:
                wizard.policy_id = wizard.vehicle_id.fleetone_primary_insurance_policy_id
            if "fleetone_driver_id" in wizard.vehicle_id._fields:
                wizard.driver_id = wizard.vehicle_id.fleetone_driver_id

    def action_confirm(self):
        self.ensure_one(); require_insurance_user(self.env)
        if self.policy_id.state != "active":
            raise ValidationError(_("Claims can only be registered against an Active Policy."))
        claim = self.env["fleetone.insurance.claim"].create(
            {
                "company_id": self.policy_id.company_id.id,
                "policy_id": self.policy_id.id,
                "vehicle_id": self.vehicle_id.id,
                "repair_order_id": self.repair_order_id.id if self.repair_order_id else False,
                "assignment_id": self.assignment_id.id if self.assignment_id else False,
                "trip_id": self.trip_id.id if self.trip_id else False,
                "driver_id": self.driver_id.id if self.driver_id else False,
                "incident_datetime": self.incident_datetime,
                "claim_type": self.claim_type,
                "severity": self.severity,
                "estimated_loss_amount": self.estimated_loss_amount,
                "incident_location_id": self.incident_location_id.id if self.incident_location_id else False,
                "incident_location_text": self.incident_location_text,
                "description": self.description,
            }
        )
        return {"type": "ir.actions.act_window", "name": _("Insurance Claim"), "res_model": "fleetone.insurance.claim", "res_id": claim.id, "view_mode": "form", "target": "current"}


class FleetOneInsurancePolicyEndorseWizard(models.TransientModel):
    _name = "fleetone.insurance.policy.endorse.wizard"
    _description = "Create Insurance Policy Endorsement"

    policy_id = fields.Many2one("fleetone.insurance.policy", required=True, readonly=True)
    endorsement_type = fields.Selection(
        [
            ("add_unit", "Add Unit"),
            ("remove_unit", "Remove Unit"),
            ("add_coverage", "Add Coverage"),
            ("remove_coverage", "Remove Coverage"),
            ("insured_value_change", "Change Insured Value"),
            ("period_change", "Change Policy End Date"),
            ("other", "Other / Documentary"),
        ],
        required=True,
        default="other",
    )
    effective_date = fields.Date(required=True, default=fields.Date.context_today)
    vehicle_id = fields.Many2one("fleet.vehicle")
    coverage_id = fields.Many2one("fleetone.insurance.coverage")
    currency_id = fields.Many2one("res.currency", related="policy_id.currency_id", readonly=True)
    new_insured_value = fields.Monetary(currency_field="currency_id")
    new_date_end = fields.Date()
    reason = fields.Text(required=True)
    note = fields.Text()

    def action_confirm(self):
        self.ensure_one(); require_insurance_user(self.env)
        endorsement = self.env["fleetone.insurance.endorsement"].create(
            {
                "policy_id": self.policy_id.id,
                "endorsement_type": self.endorsement_type,
                "effective_date": self.effective_date,
                "vehicle_id": self.vehicle_id.id if self.vehicle_id else False,
                "coverage_id": self.coverage_id.id if self.coverage_id else False,
                "new_insured_value": self.new_insured_value,
                "new_date_end": self.new_date_end,
                "reason": self.reason,
                "note": self.note,
            }
        )
        return {"type": "ir.actions.act_window", "name": _("Insurance Endorsement"), "res_model": "fleetone.insurance.endorsement", "res_id": endorsement.id, "view_mode": "form", "target": "current"}

