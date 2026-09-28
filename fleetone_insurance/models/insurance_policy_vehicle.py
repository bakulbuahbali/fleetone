# -*- coding: utf-8 -*-
"""Time-bounded Unit coverage rows for an Insurance Policy."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError

from .common import internal_context, is_internal_insurance_operation, require_insurance_manager, require_insurance_user


class FleetOneInsurancePolicyVehicle(models.Model):
    _name = "fleetone.insurance.policy.vehicle"
    _description = "FleetOne Insurance Policy Unit"
    _order = "is_primary desc, date_start desc, id desc"

    policy_id = fields.Many2one(
        "fleetone.insurance.policy", required=True, ondelete="cascade", index=True
    )
    company_id = fields.Many2one(
        "res.company", related="policy_id.company_id", store=True, readonly=True, index=True
    )
    vehicle_id = fields.Many2one(
        "fleet.vehicle",
        string="Unit",
        required=True,
        ondelete="restrict",
        index=True,
        domain="[('company_id', '=', company_id), ('fleetone_unit_id', '!=', False)]",
    )
    currency_id = fields.Many2one(
        "res.currency", related="policy_id.currency_id", store=True, readonly=True
    )
    insured_value = fields.Monetary(currency_field="currency_id", required=True)
    date_start = fields.Date(required=True)
    date_end = fields.Date(required=True)
    is_primary = fields.Boolean(
        string="Primary Policy for Unit",
        default=False,
        help="The primary active row drives the Unit insurance summary fields.",
    )
    active = fields.Boolean(default=True)
    notes = fields.Text()

    _uniq_policy_vehicle_start = models.Constraint(
        "UNIQUE(policy_id, vehicle_id, date_start)",
        "A Unit may only have one coverage row with the same Policy and Start Date.",
    )

    @api.constrains("date_start", "date_end")
    def _check_dates(self):
        for row in self:
            if row.date_end < row.date_start:
                raise ValidationError(_("Unit Coverage End Date cannot precede Start Date."))

    @api.constrains("insured_value")
    def _check_value(self):
        for row in self:
            if row.insured_value < 0:
                raise ValidationError(_("Unit Insured Value cannot be negative."))

    @api.constrains("company_id", "vehicle_id")
    def _check_company(self):
        for row in self:
            if row.vehicle_id.company_id != row.company_id:
                raise ValidationError(_("Unit and Insurance Policy must belong to the same company."))

    @api.constrains("vehicle_id", "date_start", "date_end", "active", "is_primary")
    def _check_primary_overlap(self):
        for row in self.filtered(lambda item: item.active and item.is_primary):
            overlap = self.search(
                [
                    ("id", "!=", row.id),
                    ("vehicle_id", "=", row.vehicle_id.id),
                    ("active", "=", True),
                    ("is_primary", "=", True),
                    ("date_start", "<=", row.date_end),
                    ("date_end", ">=", row.date_start),
                ],
                limit=1,
            )
            if overlap:
                raise ValidationError(
                    _(
                        "Unit %(unit)s already has overlapping Primary Insurance coverage on Policy %(policy)s.",
                        unit=row.vehicle_id.display_name,
                        policy=overlap.policy_id.display_name,
                    )
                )

    @api.model_create_multi
    def create(self, vals_list):
        require_insurance_user(self.env)
        internal = is_internal_insurance_operation(self.env)
        prepared = []
        for incoming in vals_list:
            vals = dict(incoming)
            policy = self.env["fleetone.insurance.policy"].browse(vals.get("policy_id"))
            if policy:
                if not internal and policy.state != "draft":
                    raise AccessError(_("Add Units to an active Policy through a controlled Endorsement."))
                vals.setdefault("date_start", policy.date_start)
                vals.setdefault("date_end", policy.date_end)
                vals.setdefault("insured_value", policy.insured_value)
            prepared.append(vals)
        rows = super().create(prepared)
        rows._check_company()
        rows._sync_vehicle_summary()
        return rows

    def write(self, vals):
        internal = is_internal_insurance_operation(self.env)
        if not internal:
            require_insurance_user(self.env)
            if any(row.policy_id.state != "draft" for row in self):
                raise AccessError(_("Modify active Unit Coverage through Make Primary, Close Coverage, or a controlled Endorsement."))
        result = super().write(vals)
        self._check_company()
        self._sync_vehicle_summary()
        return result

    def unlink(self):
        require_insurance_manager(self.env)
        vehicles = self.mapped("vehicle_id")
        for row in self:
            if row.policy_id.state != "draft":
                raise AccessError(_("Unit Coverage can only be deleted while the Policy is Draft. Use an Endorsement afterward."))
        result = super().unlink()
        vehicles._compute_fleetone_insurance_stats()
        for vehicle in vehicles:
            vehicle._fleetone_sync_insurance_summary()
        return result

    def _sync_vehicle_summary(self):
        vehicles = self.mapped("vehicle_id")
        if vehicles:
            vehicles._compute_fleetone_insurance_stats()
            for vehicle in vehicles:
                vehicle._fleetone_sync_insurance_summary()
        return True

    def action_make_primary(self):
        require_insurance_manager(self.env)
        today = fields.Date.context_today(self)
        for row in self:
            if not row.active or not (row.date_start <= today <= row.date_end):
                raise UserError(_("Only currently effective Unit Coverage can become Primary."))
            competing = self.search(
                [
                    ("id", "!=", row.id),
                    ("vehicle_id", "=", row.vehicle_id.id),
                    ("is_primary", "=", True),
                    ("active", "=", True),
                ]
            )
            competing.with_context(**internal_context()).write({"is_primary": False})
            row.with_context(**internal_context()).write({"is_primary": True})
            row.policy_id._create_event(
                "unit_primary_changed",
                _("Unit %s set to this Policy as Primary coverage.") % row.vehicle_id.display_name,
                vehicle=row.vehicle_id,
            )
        self._sync_vehicle_summary()
        return True

    def action_close_coverage(self):
        require_insurance_manager(self.env)
        today = fields.Date.context_today(self)
        for row in self:
            if not row.active:
                continue
            values = {"active": False, "is_primary": False}
            if row.date_end > today:
                values["date_end"] = today
            row.with_context(**internal_context()).write(values)
            row.policy_id._create_event(
                "unit_removed",
                _("Unit coverage closed for %s.") % row.vehicle_id.display_name,
                vehicle=row.vehicle_id,
            )
        self._sync_vehicle_summary()
        return True

    def action_open_vehicle(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("FleetOne Unit"),
            "res_model": "fleet.vehicle",
            "res_id": self.vehicle_id.id,
            "view_mode": "form",
            "target": "current",
        }

