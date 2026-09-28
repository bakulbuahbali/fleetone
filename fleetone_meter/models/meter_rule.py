# -*- coding: utf-8 -*-
"""Configurable meter progression policy without later-addon coupling."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError


class FleetOneMeterRule(models.Model):
    _name = "fleetone.meter.rule"
    _description = "FleetOne Meter Validation Rule"
    _order = "sequence, id"

    _meter_rule_code_company_uniq = models.Constraint(
        "UNIQUE (company_id, code)",
        "Meter Rule Code must be unique per company.",
    )
    _meter_rule_nonnegative = models.Constraint(
        "CHECK (max_jump >= 0 AND max_backdate_days >= 0)",
        "Meter Rule thresholds cannot be negative.",
    )

    active = fields.Boolean(default=True)
    sequence = fields.Integer(default=10)
    company_id = fields.Many2one(
        "res.company", required=True, default=lambda self: self.env.company, index=True,
    )
    code = fields.Char(required=True, index=True)
    name = fields.Char(required=True)
    scope = fields.Selection(
        [
            ("company", "Company Default"),
            ("class", "Unit Class"),
            ("vehicle", "Specific Unit"),
        ],
        default="company",
        required=True,
        index=True,
    )
    vehicle_class_id = fields.Many2one(
        "fleetone.class.code", string="Unit Class", ondelete="restrict",
        domain="['|', ('company_id', '=', False), ('company_id', '=', company_id)]",
    )
    vehicle_id = fields.Many2one(
        "fleet.vehicle", string="Unit", ondelete="cascade",
        domain="[('company_id', '=', company_id), ('fleetone_unit_id', '!=', False)]",
    )
    meter_type = fields.Selection(
        [
            ("all", "All Meter Types"),
            ("odometer", "Odometer"),
            ("hours", "Hour Meter"),
            ("cycles", "Cycle Meter"),
            ("other", "Other Meter"),
        ],
        default="all",
        required=True,
        index=True,
    )
    enforce_increase = fields.Boolean(default=True)
    max_jump = fields.Float(digits=(16, 4), default=1500.0)
    jump_is_warning = fields.Boolean(
        default=True,
        help="If enabled, a jump over the threshold is posted with a warning instead of blocked.",
    )
    allow_backdated = fields.Boolean(default=True)
    max_backdate_days = fields.Integer(default=365)
    note = fields.Text()

    @api.constrains("scope", "vehicle_class_id", "vehicle_id", "company_id")
    def _check_scope(self):
        for rule in self:
            if rule.scope == "company" and (rule.vehicle_class_id or rule.vehicle_id):
                raise ValidationError(_("A Company Default Meter Rule cannot target a class or Unit."))
            if rule.scope == "class" and not rule.vehicle_class_id:
                raise ValidationError(_("A Unit Class Meter Rule requires a Unit Class."))
            if rule.scope == "class" and rule.vehicle_id:
                raise ValidationError(_("A Unit Class Meter Rule cannot also target a Unit."))
            if rule.scope == "vehicle" and not rule.vehicle_id:
                raise ValidationError(_("A Specific Unit Meter Rule requires a Unit."))
            if rule.vehicle_id and rule.vehicle_id.company_id != rule.company_id:
                raise ValidationError(_("Meter Rule and Unit must belong to the same company."))

    @api.constrains("code")
    def _check_code(self):
        for rule in self:
            if not (rule.code or "").strip():
                raise ValidationError(_("Meter Rule Code is required."))

    @api.model_create_multi
    def create(self, vals_list):
        if not self.env.user.has_group("fleetone_meter.group_fleetone_meter_manager"):
            raise AccessError(_("FleetOne Meter Manager access is required."))
        clean = []
        for source_vals in vals_list:
            vals = dict(source_vals)
            if vals.get("code"):
                vals["code"] = vals["code"].strip().upper()
            clean.append(vals)
        return super().create(clean)

    def write(self, vals):
        if not self.env.user.has_group("fleetone_meter.group_fleetone_meter_manager"):
            raise AccessError(_("FleetOne Meter Manager access is required."))
        vals = dict(vals)
        if vals.get("code"):
            vals["code"] = vals["code"].strip().upper()
        return super().write(vals)

    def unlink(self):
        if not self.env.user.has_group("fleetone_meter.group_fleetone_meter_manager"):
            raise AccessError(_("FleetOne Meter Manager access is required."))
        return super().unlink()

    @api.model
    def _get_rule_for_meter(self, meter):
        """Resolve the most specific rule: Unit > Class > Company."""
        domain_common = [
            ("active", "=", True),
            ("company_id", "=", meter.company_id.id),
            ("meter_type", "in", ["all", meter.meter_type]),
        ]
        vehicle_rule = self.search(
            domain_common + [("scope", "=", "vehicle"), ("vehicle_id", "=", meter.vehicle_id.id)],
            order="sequence, id", limit=1,
        )
        if vehicle_rule:
            return vehicle_rule

        class_id = meter.vehicle_id.fleetone_class_id.id if meter.vehicle_id.fleetone_class_id else False
        if class_id:
            class_rule = self.search(
                domain_common + [("scope", "=", "class"), ("vehicle_class_id", "=", class_id)],
                order="sequence, id", limit=1,
            )
            if class_rule:
                return class_rule

        return self.search(
            domain_common + [("scope", "=", "company")],
            order="sequence, id", limit=1,
        )

