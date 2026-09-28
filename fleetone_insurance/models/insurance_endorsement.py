# -*- coding: utf-8 -*-
"""Controlled Policy Endorsement evidence and application rules."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError

from .common import internal_context, is_internal_insurance_operation, require_insurance_manager, require_insurance_user, require_insurance_viewer


class FleetOneInsuranceEndorsement(models.Model):
    _name = "fleetone.insurance.endorsement"
    _description = "FleetOne Insurance Endorsement"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "effective_date desc, id desc"
    _rec_name = "endorsement_number"

    endorsement_number = fields.Char(
        required=True,
        default="New",
        copy=False,
        readonly=True,
        index=True,
        tracking=True,
    )
    policy_id = fields.Many2one(
        "fleetone.insurance.policy", required=True, ondelete="restrict", index=True, tracking=True
    )
    company_id = fields.Many2one(
        "res.company", related="policy_id.company_id", store=True, readonly=True, index=True
    )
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
        index=True,
        tracking=True,
    )
    effective_date = fields.Date(required=True, default=fields.Date.context_today, tracking=True, index=True)
    vehicle_id = fields.Many2one("fleet.vehicle", string="Unit", ondelete="restrict", index=True)
    coverage_id = fields.Many2one("fleetone.insurance.coverage", ondelete="restrict", index=True)
    new_insured_value = fields.Monetary(currency_field="currency_id")
    new_date_end = fields.Date()
    currency_id = fields.Many2one("res.currency", related="policy_id.currency_id", store=True, readonly=True)
    reason = fields.Text(required=True, tracking=True)
    note = fields.Text()
    state = fields.Selection(
        [("draft", "Draft"), ("approved", "Approved"), ("applied", "Applied"), ("cancelled", "Cancelled")],
        required=True,
        default="draft",
        readonly=True,
        copy=False,
        tracking=True,
        index=True,
    )
    approved_by_id = fields.Many2one("res.users", readonly=True, copy=False)
    approved_at = fields.Datetime(readonly=True, copy=False)
    applied_by_id = fields.Many2one("res.users", readonly=True, copy=False)
    applied_at = fields.Datetime(readonly=True, copy=False)

    _uniq_endorsement_number_company = models.Constraint(
        "UNIQUE(endorsement_number, company_id)",
        "Endorsement Number must be unique per company.",
    )

    @api.constrains("policy_id", "vehicle_id", "new_insured_value", "new_date_end")
    def _check_payload(self):
        for endorsement in self:
            if endorsement.vehicle_id and endorsement.vehicle_id.company_id != endorsement.company_id:
                raise ValidationError(_("Endorsement Unit and Policy must belong to the same company."))
            if endorsement.new_insured_value < 0:
                raise ValidationError(_("New Insured Value cannot be negative."))
            if endorsement.endorsement_type in ("add_unit", "remove_unit") and not endorsement.vehicle_id:
                raise ValidationError(_("This Endorsement Type requires a Unit."))
            if endorsement.endorsement_type in ("add_coverage", "remove_coverage") and not endorsement.coverage_id:
                raise ValidationError(_("This Endorsement Type requires a Coverage."))
            if endorsement.endorsement_type == "insured_value_change" and not endorsement.new_insured_value:
                raise ValidationError(_("Set the New Insured Value for this Endorsement."))
            if endorsement.endorsement_type == "period_change" and not endorsement.new_date_end:
                raise ValidationError(_("Set the New Policy End Date for this Endorsement."))
            if endorsement.new_date_end and endorsement.new_date_end < endorsement.policy_id.date_start:
                raise ValidationError(_("New Policy End Date cannot precede the Policy Start Date."))

    @api.model_create_multi
    def create(self, vals_list):
        require_insurance_user(self.env)
        prepared = []
        for incoming in vals_list:
            vals = dict(incoming)
            if vals.get("state", "draft") != "draft":
                raise AccessError(_("Insurance Endorsements must be created in Draft."))
            if vals.get("endorsement_number", "New") in ("New", "/", False):
                vals["endorsement_number"] = self.env["ir.sequence"].next_by_code("fleetone.insurance.endorsement") or "New"
            prepared.append(vals)
        records = super().create(prepared)
        for endorsement in records:
            if endorsement.policy_id.state not in ("active", "suspended"):
                raise ValidationError(_("Endorsements require an Active or Suspended Policy."))
            endorsement.policy_id._create_event(
                "endorsement_created",
                _("Endorsement %s created.") % endorsement.endorsement_number,
                vehicle=endorsement.vehicle_id,
                reason=endorsement.reason,
            )
        return records

    def write(self, vals):
        internal = is_internal_insurance_operation(self.env)
        if not internal:
            require_insurance_user(self.env)
            if {"state", "approved_by_id", "approved_at", "applied_by_id", "applied_at", "endorsement_number"}.intersection(vals):
                raise AccessError(_("Endorsement lifecycle fields can only be changed through named actions."))
            if any(record.state != "draft" for record in self):
                allowed = {"note"}
                if set(vals) - allowed:
                    raise AccessError(_("Only Notes remain editable after an Endorsement leaves Draft."))
        return super().write(vals)

    def unlink(self):
        require_insurance_manager(self.env)
        for record in self:
            if record.state != "draft":
                raise AccessError(_("Only Draft Endorsements may be deleted."))
        return super().unlink()

    def action_approve(self):
        require_insurance_manager(self.env)
        now = fields.Datetime.now()
        for endorsement in self:
            if endorsement.state != "draft":
                raise UserError(_("Only Draft Endorsements can be approved."))
            endorsement._check_payload()
            endorsement.with_context(**internal_context()).write(
                {"state": "approved", "approved_by_id": self.env.user.id, "approved_at": now}
            )
        return True

    def action_apply(self):
        require_insurance_manager(self.env)
        for endorsement in self:
            if endorsement.state != "approved":
                raise UserError(_("Only Approved Endorsements can be applied."))
            endorsement._check_payload()
            policy = endorsement.policy_id
            if policy.state not in ("active", "suspended"):
                raise UserError(_("The Policy must still be Active or Suspended to apply an Endorsement."))

            if endorsement.endorsement_type == "add_unit":
                existing = policy.vehicle_ids.filtered(lambda row: row.active and row.vehicle_id == endorsement.vehicle_id)
                if existing:
                    raise UserError(_("The Unit is already actively covered by this Policy."))
                self.env["fleetone.insurance.policy.vehicle"].with_context(**internal_context()).create(
                    {
                        "policy_id": policy.id,
                        "vehicle_id": endorsement.vehicle_id.id,
                        "date_start": max(endorsement.effective_date, policy.date_start),
                        "date_end": policy.date_end,
                        "insured_value": endorsement.new_insured_value or policy.insured_value,
                    }
                )
                policy._create_event("unit_added", _("Unit added by Endorsement."), vehicle=endorsement.vehicle_id, reason=endorsement.reason)

            elif endorsement.endorsement_type == "remove_unit":
                rows = policy.vehicle_ids.filtered(lambda row: row.active and row.vehicle_id == endorsement.vehicle_id)
                if not rows:
                    raise UserError(_("No active Unit Coverage exists to remove."))
                rows.with_context(**internal_context()).write(
                    {"active": False, "is_primary": False, "date_end": min(endorsement.effective_date, policy.date_end)}
                )
                rows._sync_vehicle_summary()
                policy._create_event("unit_removed", _("Unit removed by Endorsement."), vehicle=endorsement.vehicle_id, reason=endorsement.reason)

            elif endorsement.endorsement_type == "add_coverage":
                if policy.coverage_ids.filtered(lambda line: line.active and line.coverage_id == endorsement.coverage_id):
                    raise UserError(_("The Coverage is already active on this Policy."))
                self.env["fleetone.insurance.policy.coverage"].with_context(**internal_context()).create(
                    {
                        "policy_id": policy.id,
                        "coverage_id": endorsement.coverage_id.id,
                        "coverage_limit": endorsement.coverage_id.default_limit,
                        "deductible": endorsement.coverage_id.default_deductible,
                        "effective_date": endorsement.effective_date,
                        "expiry_date": policy.date_end,
                    }
                )

            elif endorsement.endorsement_type == "remove_coverage":
                lines = policy.coverage_ids.filtered(lambda line: line.active and line.coverage_id == endorsement.coverage_id)
                if not lines:
                    raise UserError(_("No active matching Coverage exists to remove."))
                lines.with_context(**internal_context()).write({"active": False, "expiry_date": endorsement.effective_date})

            elif endorsement.endorsement_type == "insured_value_change":
                policy._internal_write({"insured_value": endorsement.new_insured_value})
                policy.vehicle_ids.filtered("active").with_context(**internal_context()).write(
                    {"insured_value": endorsement.new_insured_value}
                )

            elif endorsement.endorsement_type == "period_change":
                policy._internal_write({"date_end": endorsement.new_date_end})
                policy.vehicle_ids.filtered("active").with_context(**internal_context()).write(
                    {"date_end": endorsement.new_date_end}
                )

            now = fields.Datetime.now()
            endorsement.with_context(**internal_context()).write(
                {"state": "applied", "applied_by_id": self.env.user.id, "applied_at": now}
            )
            policy._create_event(
                "endorsement_applied",
                _("Endorsement %s applied.") % endorsement.endorsement_number,
                vehicle=endorsement.vehicle_id,
                reason=endorsement.reason,
            )
            policy.vehicle_ids._sync_vehicle_summary()
        return True

    def action_cancel(self):
        require_insurance_manager(self.env)
        for endorsement in self:
            if endorsement.state == "applied":
                raise UserError(_("Applied Endorsements are evidence and cannot be cancelled; create a reversing Endorsement."))
            if endorsement.state == "cancelled":
                continue
            endorsement.with_context(**internal_context()).write({"state": "cancelled"})
        return True

    def action_open_policy(self):
        self.ensure_one(); require_insurance_viewer(self.env)
        return {"type": "ir.actions.act_window", "name": _("Insurance Policy"), "res_model": "fleetone.insurance.policy", "res_id": self.policy_id.id, "view_mode": "form", "target": "current"}

