# -*- coding: utf-8 -*-
"""Canonical FleetOne Unit Permit specialization handed off by addon #8."""

import re

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


_CHILD_CREATE_CONTEXT = "_fleetone_unit_license_child_create"


class FleetonePermit(models.Model):
    _name = "fleetone.permit"
    _inherit = ["mail.thread"]
    _description = "FleetOne Vehicle / Unit Permit"
    _inherits = {"fleetone.unit.license": "unit_license_id"}
    _order = "expiry_date asc, id desc"

    unit_license_id = fields.Many2one(
        "fleetone.unit.license",
        string="Unit License Master",
        required=True,
        ondelete="cascade",
        index=True,
        copy=False,
    )

    vehicle_plate = fields.Char(
        related="vehicle_id.license_plate",
        string="Vehicle Plate",
        store=True,
        readonly=True,
    )
    vehicle_model_id = fields.Many2one(
        "fleet.vehicle.model",
        related="vehicle_id.model_id",
        string="Vehicle Model",
        store=True,
        readonly=True,
    )

    approval_user_id = fields.Many2one("res.users", string="Approved / Reviewed By", tracking=True)
    ownership_partner_id = fields.Many2one("res.partner", string="Registered Owner", tracking=True)
    region_id = fields.Many2one("res.country.state", string="Region / State", tracking=True)
    permit_number = fields.Char(string="Permit Number", index=True, tracking=True)
    permit_category = fields.Selection(
        [
            ("registration", "Registration"),
            ("operational", "Operational"),
            ("route", "Route"),
            ("tax", "Tax / Road"),
            ("safety", "Safety"),
            ("environment", "Environmental"),
            ("insurance_related", "Insurance Related"),
            ("compliance", "Compliance"),
            ("other", "Other"),
        ],
        default="operational",
        tracking=True,
    )
    permit_scope = fields.Selection(
        [
            ("unit", "Unit / Vehicle"),
            ("route", "Route / Corridor"),
            ("zone", "Zone / Area"),
            ("goods", "Goods / Cargo"),
            ("mixed", "Mixed"),
        ],
        default="unit",
        tracking=True,
    )
    origin_location = fields.Char(tracking=True)
    destination_location = fields.Char(tracking=True)
    route_description = fields.Text()
    permitted_goods = fields.Text()
    zone = fields.Char(tracking=True)
    renewable = fields.Boolean(default=True, tracking=True)
    requires_driver_presence = fields.Boolean(tracking=True)
    requires_vehicle_presence = fields.Boolean(default=True, tracking=True)
    permit_fee = fields.Monetary(currency_field="currency_id", tracking=True)
    security_deposit = fields.Monetary(currency_field="currency_id", tracking=True)
    penalty_amount = fields.Monetary(currency_field="currency_id", tracking=True)
    document_received = fields.Boolean(string="Original Document Received", tracking=True)
    document_received_date = fields.Date(tracking=True)
    last_notification_date = fields.Date(tracking=True)

    compliance_status = fields.Selection(
        [
            ("draft", "Draft"),
            ("compliant", "Compliant"),
            ("warning", "Warning"),
            ("non_compliant", "Non-Compliant"),
            ("cancelled", "Cancelled"),
        ],
        compute="_compute_compliance_status",
        store=True,
        readonly=True,
        index=True,
    )
    is_overdue_for_renewal = fields.Boolean(
        compute="_compute_compliance_status",
        store=True,
        readonly=True,
        index=True,
    )
    color = fields.Integer(compute="_compute_color", store=True)

    @api.depends("state", "active", "expiry_status", "missing_attachment", "document_received")
    def _compute_compliance_status(self):
        for record in self:
            record.is_overdue_for_renewal = bool(record.expiry_status == "expired")
            if not record.active or record.state == "cancel":
                status = "cancelled"
            elif record.state == "draft":
                status = "draft"
            elif record.expiry_status == "expired":
                status = "non_compliant"
            elif record.missing_attachment:
                status = "non_compliant"
            elif record.expiry_status == "expiring":
                status = "warning"
            else:
                status = "compliant"
            record.compliance_status = status

    @api.depends("compliance_status")
    def _compute_color(self):
        colors = {"draft": 0, "compliant": 10, "warning": 3, "non_compliant": 1, "cancelled": 0}
        for record in self:
            record.color = colors.get(record.compliance_status, 0)

    @api.constrains("permit_fee", "security_deposit", "penalty_amount")
    def _check_amounts_non_negative(self):
        for record in self:
            if record.permit_fee < 0 or record.security_deposit < 0 or record.penalty_amount < 0:
                raise ValidationError(_("Permit Fee, Security Deposit and Penalty Amount cannot be negative."))

    @api.constrains("document_received", "document_received_date")
    def _check_document_received_consistency(self):
        for record in self:
            if record.document_received_date and not record.document_received:
                raise ValidationError(_("Document Received Date requires Original Document Received."))

    @api.constrains("origin_location", "destination_location", "permit_scope")
    def _check_route_consistency(self):
        for record in self:
            if record.permit_scope == "route":
                if not record.origin_location or not record.destination_location:
                    raise ValidationError(_("Route permits require both Origin and Destination."))

    @api.constrains("vehicle_id", "company_id")
    def _check_vehicle_company_consistency(self):
        for record in self:
            if record.vehicle_id and record.vehicle_id.company_id != record.company_id:
                raise ValidationError(_("Permit company must match the linked Unit company."))

    @api.model
    def _sanitize_code(self, value):
        cleaned = re.sub(r"[^A-Za-z0-9_/-]+", "-", (value or "").strip().upper()).strip("-")
        return cleaned or False

    @api.model
    def _generate_code(self, vals):
        company = self.env.company
        if vals.get("vehicle_id"):
            vehicle = self.env["fleet.vehicle"].browse(vals["vehicle_id"])
            company = vehicle.company_id or company
        return self.env["ir.sequence"].with_company(company).next_by_code("fleetone.permit") or _("New")

    @api.model_create_multi
    def create(self, vals_list):
        prepared = []
        for vals in vals_list:
            values = dict(vals)
            values["license_type_id"] = False
            if not values.get("permit_type_id"):
                raise ValidationError(_("Permit Type is required for a Permit."))
            if values.get("permit_number") and not values.get("license_number"):
                values["license_number"] = values["permit_number"]
            if not values.get("code"):
                values["code"] = self._generate_code(values)
            permit_type = self.env["fleetone.permit.type"].browse(values["permit_type_id"])
            values.setdefault("permit_category", permit_type.permit_category)
            prepared.append(values)

        self.env["fleetone.unit.license"]._vl_require_officer()
        return super(
            FleetonePermit,
            self.with_context(**{_CHILD_CREATE_CONTEXT: True}),
        ).create(prepared)

    def write(self, vals):
        self.env["fleetone.unit.license"]._vl_require_officer()
        values = dict(vals)
        if values.get("permit_number") and "license_number" not in values:
            values["license_number"] = values["permit_number"]
        return super().write(values)

    def unlink(self):
        self.env["fleetone.unit.license"]._vl_require_manager()
        return super().unlink()

    def _get_attachment_domain(self):
        self.ensure_one()
        return self.unit_license_id._get_attachment_domain()

    def _get_default_renewal_values(self):
        self.ensure_one()
        values = self.unit_license_id._get_default_renewal_values()
        values.update({"document_received": False, "document_received_date": False})
        return values

    def action_receive_document(self):
        self.write({
            "document_received": True,
            "document_received_date": fields.Date.context_today(self),
        })
        return True

    def action_set_last_notification_today(self):
        self.write({"last_notification_date": fields.Date.context_today(self)})
        return True

    def action_open_vehicle(self):
        self.ensure_one()
        return self.unit_license_id.action_open_vehicle()

    def action_open_driver(self):
        self.ensure_one()
        if not self.driver_id:
            return False
        return {
            "type": "ir.actions.act_window",
            "name": _("Responsible Employee"),
            "res_model": "hr.employee",
            "res_id": self.driver_id.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_open_master_record(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Unit License Master"),
            "res_model": "fleetone.unit.license",
            "res_id": self.unit_license_id.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_activate_record(self):
        return self.mapped("unit_license_id").action_activate_record()

    def action_suspend_record(self):
        return self.mapped("unit_license_id").action_suspend_record()

    def action_cancel_record(self):
        return self.mapped("unit_license_id").action_cancel_record()

    def action_set_to_draft(self):
        return self.mapped("unit_license_id").action_set_to_draft()

    def action_open_renewal_wizard(self):
        self.ensure_one()
        return self.unit_license_id.action_open_renewal_wizard()

    def action_view_attachments(self):
        self.ensure_one()
        return self.unit_license_id.action_view_attachments()

    def action_schedule_expiry_activity(self):
        return self.mapped("unit_license_id").action_schedule_expiry_activity()

    @api.model
    def _cron_update_permit_status(self):
        return self.env["fleetone.unit.license"]._cron_refresh_unit_document_status()

    @api.model
    def _cron_schedule_permit_activities(self):
        return self.env["fleetone.unit.license"]._cron_schedule_expiry_activities()

    def name_get(self):
        result = []
        for record in self:
            parts = [record.code or "", record.vehicle_id.display_name or "", record.permit_number or record.license_number or ""]
            result.append((record.id, " - ".join(part for part in parts if part)))
        return result

    @api.model
    def name_search(self, name="", domain=None, operator="ilike", limit=100):
        domain = list(domain or [])
        if name:
            domain = [
                "|", "|", "|",
                ("code", operator, name),
                ("permit_number", operator, name),
                ("license_number", operator, name),
                ("vehicle_id", operator, name),
            ] + domain
        return super().name_search(name=name, domain=domain, operator=operator, limit=limit)

