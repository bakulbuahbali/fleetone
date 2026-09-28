# -*- coding: utf-8 -*-
"""FleetOne Cost enrichment for native Odoo 19 Fleet service and contract logs."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError


def _fleetone_cost_user_has_any_group(recordset, xmlids):
    """Return True when the current user belongs to any approved Cost group."""
    user = recordset.env.user
    return any(user.has_group(xmlid) for xmlid in xmlids)


def _fleetone_cost_require_user_access(recordset):
    """Backend authorization helper; deliberately not an ORM class base."""
    if not _fleetone_cost_user_has_any_group(
        recordset,
        (
            "fleetone_cost.group_fleetone_cost_user",
            "fleetone_cost.group_fleetone_cost_manager",
            "fleetone_cost.group_fleetone_cost_admin",
        ),
    ):
        raise AccessError(_("FleetOne Cost User access is required."))


def _fleetone_cost_require_manager_access(recordset):
    """Backend authorization helper for management-only Cost actions."""
    if not _fleetone_cost_user_has_any_group(
        recordset,
        (
            "fleetone_cost.group_fleetone_cost_manager",
            "fleetone_cost.group_fleetone_cost_admin",
        ),
    ):
        raise AccessError(_("FleetOne Cost Manager access is required."))


class FleetVehicleLogServices(models.Model):
    _inherit = "fleet.vehicle.log.services"

    def _fleetone_cost_require_user(self):
        """Preserve the original backend authorization method contract."""
        _fleetone_cost_require_user_access(self)
        return True

    def _fleetone_cost_require_manager(self):
        """Preserve the original manager authorization method contract."""
        _fleetone_cost_require_manager_access(self)
        return True

    cost_code_id = fields.Many2one(
        "fleetone.cost.code", string="Cost Code", ondelete="restrict",
        index=True, tracking=True,
        domain="[('company_id', 'in', [False, company_id])]",
    )
    department_id = fields.Many2one(
        "fleetone.cost.dimension", string="Department", ondelete="restrict",
        index=True, tracking=True,
        domain="[('dimension_type','=','department'),('company_id','in',[False,company_id])]",
    )
    location_id = fields.Many2one(
        "fleetone.cost.dimension", string="Location", ondelete="restrict",
        index=True, tracking=True,
        domain="[('dimension_type','=','location'),('company_id','in',[False,company_id])]",
    )
    internal_reference = fields.Char(string="Internal Reference", index=True, tracking=True)
    note_internal = fields.Text(string="Internal Note")
    is_large_cost = fields.Boolean(compute="_compute_is_large_cost", store=True)
    large_cost_threshold = fields.Monetary(
        compute="_compute_large_cost_threshold", currency_field="currency_id"
    )
    approval_required = fields.Boolean(
        string="Review Required", compute="_compute_approval_required", store=True
    )

    # Original method contract retained. company_id/currency_id themselves stay
    # native Odoo 19 fields and are intentionally not redefined.
    @api.depends("vehicle_id")
    def _compute_company_id(self):
        for record in self:
            if record.vehicle_id and record.vehicle_id.company_id:
                record.company_id = record.vehicle_id.company_id

    def _get_large_cost_threshold_value(self, company):
        return float(company.fleetone_cost_large_cost_threshold or 0.0)

    @api.depends("company_id", "company_id.fleetone_cost_large_cost_threshold")
    def _compute_large_cost_threshold(self):
        for record in self:
            record.large_cost_threshold = record._get_large_cost_threshold_value(
                record.company_id or self.env.company
            )

    @api.depends("amount", "company_id", "company_id.fleetone_cost_large_cost_threshold")
    def _compute_is_large_cost(self):
        for record in self:
            threshold = record._get_large_cost_threshold_value(record.company_id or self.env.company)
            record.is_large_cost = bool(threshold and (record.amount or 0.0) >= threshold)

    @api.depends(
        "amount", "cost_code_id", "cost_code_id.requires_approval",
        "cost_code_id.approval_amount_threshold",
    )
    def _compute_approval_required(self):
        for record in self:
            code = record.cost_code_id
            threshold_hit = bool(
                code and code.approval_amount_threshold
                and (record.amount or 0.0) >= code.approval_amount_threshold
            )
            record.approval_required = bool(code and (code.requires_approval or threshold_hit))

    @api.onchange("vehicle_id")
    def _onchange_vehicle_id_set_dimensions(self):
        for record in self:
            if record.vehicle_id and record.vehicle_id.company_id:
                record.company_id = record.vehicle_id.company_id
            if (
                not record.cost_code_id
                and record.company_id
                and record.company_id.fleetone_cost_default_cost_code_id
            ):
                record.cost_code_id = record.company_id.fleetone_cost_default_cost_code_id

    @api.constrains("cost_code_id", "company_id")
    def _check_cost_code_company(self):
        for record in self:
            if (
                record.cost_code_id.company_id and record.company_id
                and record.cost_code_id.company_id != record.company_id
            ):
                raise ValidationError(_("The selected Cost Code belongs to another company."))

    @api.constrains("department_id", "location_id", "company_id")
    def _check_cost_dimension_company(self):
        for record in self:
            for dimension in (record.department_id, record.location_id):
                if (
                    dimension.company_id and record.company_id
                    and dimension.company_id != record.company_id
                ):
                    raise ValidationError(_("The selected Cost Dimension belongs to another company."))

    def action_generate_internal_reference(self):
        self._fleetone_cost_require_user()
        for record in self:
            if not record.internal_reference:
                record.internal_reference = (
                    self.env["ir.sequence"].next_by_code("fleetone.cost.internal.ref") or "/"
                )
        return True

    def action_send_large_cost_alert(self):
        self._fleetone_cost_require_manager()
        template = self.env.ref("fleetone_cost.mail_template_fleetone_cost_large_service")
        for record in self:
            if not record.is_large_cost:
                raise UserError(_("Large Cost Alert is only available for a flagged large cost."))
            if not record.company_id.fleetone_cost_enable_large_cost_alert:
                raise UserError(_("Enable Large Cost Email Action in FleetOne Cost Settings first."))
            template.send_mail(record.id, force_send=False)
        return True

    def action_open_cost_analytics(self):
        self.ensure_one()
        action = self.env["ir.actions.actions"]._for_xml_id(
            "fleetone_cost.action_fleetone_cost_analytics"
        )
        action["domain"] = [
            ("source", "=", "service"),
            ("vehicle_id", "=", self.vehicle_id.id),
            ("cost_code_id", "=", self.cost_code_id.id if self.cost_code_id else False),
        ]
        return action


class FleetVehicleLogContract(models.Model):
    _inherit = "fleet.vehicle.log.contract"

    def _fleetone_cost_require_user(self):
        """Preserve the original backend authorization method contract."""
        _fleetone_cost_require_user_access(self)
        return True

    def _fleetone_cost_require_manager(self):
        """Preserve the original manager authorization method contract."""
        _fleetone_cost_require_manager_access(self)
        return True

    cost_code_id = fields.Many2one(
        "fleetone.cost.code", string="Cost Code", ondelete="restrict",
        index=True, tracking=True,
        domain="[('company_id', 'in', [False, company_id])]",
    )
    department_id = fields.Many2one(
        "fleetone.cost.dimension", string="Department", ondelete="restrict",
        index=True, tracking=True,
        domain="[('dimension_type','=','department'),('company_id','in',[False,company_id])]",
    )
    location_id = fields.Many2one(
        "fleetone.cost.dimension", string="Location", ondelete="restrict",
        index=True, tracking=True,
        domain="[('dimension_type','=','location'),('company_id','in',[False,company_id])]",
    )
    internal_reference = fields.Char(string="Internal Reference", index=True, tracking=True)
    note_internal = fields.Text(string="Internal Note")
    is_large_cost = fields.Boolean(compute="_compute_is_large_cost", store=True)
    large_cost_threshold = fields.Monetary(
        compute="_compute_large_cost_threshold", currency_field="currency_id"
    )
    approval_required = fields.Boolean(
        string="Review Required", compute="_compute_approval_required", store=True
    )

    @api.depends("vehicle_id")
    def _compute_company_id(self):
        for record in self:
            if record.vehicle_id and record.vehicle_id.company_id:
                record.company_id = record.vehicle_id.company_id

    def _get_large_cost_threshold_value(self, company):
        return float(company.fleetone_cost_large_cost_threshold or 0.0)

    @api.depends("company_id", "company_id.fleetone_cost_large_cost_threshold")
    def _compute_large_cost_threshold(self):
        for record in self:
            record.large_cost_threshold = record._get_large_cost_threshold_value(
                record.company_id or self.env.company
            )

    @api.depends(
        "cost_generated", "amount", "company_id",
        "company_id.fleetone_cost_large_cost_threshold",
    )
    def _compute_is_large_cost(self):
        for record in self:
            threshold = record._get_large_cost_threshold_value(record.company_id or self.env.company)
            amount = max(float(record.amount or 0.0), float(record.cost_generated or 0.0))
            record.is_large_cost = bool(threshold and amount >= threshold)

    @api.depends(
        "amount", "cost_generated", "cost_code_id",
        "cost_code_id.requires_approval", "cost_code_id.approval_amount_threshold",
    )
    def _compute_approval_required(self):
        for record in self:
            code = record.cost_code_id
            amount = max(float(record.amount or 0.0), float(record.cost_generated or 0.0))
            threshold_hit = bool(
                code and code.approval_amount_threshold
                and amount >= code.approval_amount_threshold
            )
            record.approval_required = bool(code and (code.requires_approval or threshold_hit))

    @api.onchange("vehicle_id")
    def _onchange_vehicle_id_set_dimensions(self):
        for record in self:
            if record.vehicle_id and record.vehicle_id.company_id:
                record.company_id = record.vehicle_id.company_id
            if (
                not record.cost_code_id
                and record.company_id
                and record.company_id.fleetone_cost_default_cost_code_id
            ):
                record.cost_code_id = record.company_id.fleetone_cost_default_cost_code_id

    @api.constrains("cost_code_id", "company_id")
    def _check_cost_code_company(self):
        for record in self:
            if (
                record.cost_code_id.company_id and record.company_id
                and record.cost_code_id.company_id != record.company_id
            ):
                raise ValidationError(_("The selected Cost Code belongs to another company."))

    @api.constrains("department_id", "location_id", "company_id")
    def _check_cost_dimension_company(self):
        for record in self:
            for dimension in (record.department_id, record.location_id):
                if (
                    dimension.company_id and record.company_id
                    and dimension.company_id != record.company_id
                ):
                    raise ValidationError(_("The selected Cost Dimension belongs to another company."))

    def action_generate_internal_reference(self):
        self._fleetone_cost_require_user()
        for record in self:
            if not record.internal_reference:
                record.internal_reference = (
                    self.env["ir.sequence"].next_by_code("fleetone.cost.internal.ref") or "/"
                )
        return True

    def action_send_large_cost_alert(self):
        self._fleetone_cost_require_manager()
        template = self.env.ref("fleetone_cost.mail_template_fleetone_cost_large_contract")
        for record in self:
            if not record.is_large_cost:
                raise UserError(_("Large Cost Alert is only available for a flagged large cost."))
            if not record.company_id.fleetone_cost_enable_large_cost_alert:
                raise UserError(_("Enable Large Cost Email Action in FleetOne Cost Settings first."))
            template.send_mail(record.id, force_send=False)
        return True

    def action_open_cost_analytics(self):
        self.ensure_one()
        action = self.env["ir.actions.actions"]._for_xml_id(
            "fleetone_cost.action_fleetone_cost_analytics"
        )
        action["domain"] = [
            ("source", "=", "contract"),
            ("vehicle_id", "=", self.vehicle_id.id),
            ("cost_code_id", "=", self.cost_code_id.id if self.cost_code_id else False),
        ]
        return action

