# -*- coding: utf-8 -*-
"""Compatibility owner for Unit Component contracts moved out of fleetone_vehicle.

FleetOne's canonical physical component master is ``fleetone.component.registry``.
These two legacy model identities are retained because the corrected Vehicle addon
explicitly transferred their ownership here.  They are compatibility façades, not a
second component engine.
"""

from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError


class FleetOneVehicleComponentType(models.Model):
    _name = "fleetone.vehicle.component.type"
    _description = "FleetOne Unit Component Type (Compatibility)"
    _order = "sequence, code, name"

    active = fields.Boolean(default=True)
    code = fields.Char(required=True, index=True)
    company_id = fields.Many2one("res.company", default=lambda self: self.env.company, index=True)
    description = fields.Text()
    name = fields.Char(required=True, index=True, string='Component Reference')
    sequence = fields.Integer(default=10)
    template_id = fields.Many2one(
        "fleetone.component.template",
        string="Canonical Component Code / Template",
        ondelete="restrict",
        help="Canonical fleetone_component template used by the compatibility Unit Component contract.",
    )

    _fleetone_vehicle_component_type_code_company_uniq = models.Constraint(
        "UNIQUE (company_id, code)",
        "Component Type code must be unique per company.",
    )

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        for record in records:
            record._ensure_canonical_template()
        return records

    def write(self, vals):
        result = super().write(vals)
        if {"code", "name", "description", "company_id", "template_id"}.intersection(vals):
            for record in self:
                record._ensure_canonical_template()
        return result

    def _ensure_canonical_template(self):
        self.ensure_one()
        if self.template_id:
            return self.template_id
        category = self.env.ref("fleetone_component.component_category_major_component")
        company_domain = [("code", "=", self.code)]
        if self.company_id:
            company_domain += ["|", ("company_id", "=", self.company_id.id), ("company_id", "=", False)]
        template = self.env["fleetone.component.template"].search(company_domain, limit=1)
        if not template:
            template = self.env["fleetone.component.template"].create({
                "name": self.name,
                "code": self.code,
                "description": self.description,
                "company_id": self.company_id.id if self.company_id else False,
                "category_id": category.id,
                "serial_required": False,
                "track_installation": True,
            })
        super(FleetOneVehicleComponentType, self).write({"template_id": template.id})
        return template


class FleetOneVehicleComponent(models.Model):
    _name = "fleetone.vehicle.component"
    _description = "FleetOne Unit Component (Compatibility)"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "id desc"

    registry_id = fields.Many2one(
        "fleetone.component.registry",
        string="Canonical Registry",
        required=True,
        ondelete="restrict",
        index=True,
        copy=False,
    )
    active = fields.Boolean(related="registry_id.active", store=True, readonly=False)
    company_id = fields.Many2one(related="registry_id.company_id", store=True, readonly=True)
    component_type_id = fields.Many2one(
        "fleetone.vehicle.component.type",
        string="Component Code",
        required=True,
        ondelete="restrict",
        index=True,
    )
    install_date = fields.Date(related="registry_id.install_date", store=True, readonly=True)
    install_meter_id = fields.Many2one("fleet.vehicle.odometer", string="Install Meter Reference", ondelete="set null")
    install_meter_value = fields.Float(related="registry_id.install_odometer_km", store=True, readonly=True)
    internal_ref = fields.Char(related="registry_id.name", store=True, readonly=True)
    manufacturer = fields.Char(compute="_compute_legacy_labels", store=True)
    model = fields.Char(compute="_compute_legacy_labels", store=True)
    name = fields.Char(related="registry_id.display_name_full", store=True, readonly=True, string='Component Reference')
    note = fields.Text()
    remove_date = fields.Date(related="registry_id.remove_date", store=True, readonly=True)
    remove_meter_id = fields.Many2one("fleet.vehicle.odometer", string="Remove Meter Reference", ondelete="set null")
    remove_meter_value = fields.Float(related="registry_id.remove_odometer_km", store=True, readonly=True)
    serial_number = fields.Char(related="registry_id.serial_no", store=True, readonly=False)
    state = fields.Selection(related="registry_id.state", store=True, readonly=True)
    vehicle_id = fields.Many2one(related="registry_id.vehicle_id", store=True, readonly=True)

    @api.depends("registry_id.brand_id.name", "registry_id.model_id.name")
    def _compute_legacy_labels(self):
        for record in self:
            record.manufacturer = record.registry_id.brand_id.name or ""
            record.model = record.registry_id.model_id.name or ""

    @api.model_create_multi
    def create(self, vals_list):
        prepared = []
        post_operations = []
        for incoming in vals_list:
            vals = dict(incoming)
            vehicle_id = vals.pop("vehicle_id", False)
            state = vals.pop("state", False)
            serial = vals.pop("serial_number", False)
            internal_ref = vals.pop("internal_ref", False)
            install_value = vals.pop("install_meter_value", 0.0)
            remove_value = vals.pop("remove_meter_value", 0.0)
            if not vals.get("registry_id"):
                component_type = self.env["fleetone.vehicle.component.type"].browse(vals.get("component_type_id"))
                if not component_type.exists():
                    raise ValidationError(_("Component Code is required for legacy Unit Component creation."))
                template = component_type._ensure_canonical_template()
                registry_vals = {
                    "template_id": template.id,
                    "company_id": (component_type.company_id or self.env.company).id,
                    "serial_no": serial or False,
                }
                if internal_ref:
                    registry_vals["name"] = internal_ref
                registry = self.env["fleetone.component.registry"].create(registry_vals)
                vals["registry_id"] = registry.id
            prepared.append(vals)
            post_operations.append((vehicle_id, state, install_value, remove_value))
        records = super().create(prepared)
        for record, operation in zip(records, post_operations):
            vehicle_id, state, install_value, remove_value = operation
            registry = record.registry_id
            if state in {"in_stock", "installed", "removed", "scrapped"} or vehicle_id:
                if registry.state == "draft":
                    registry.action_set_in_stock()
                if vehicle_id:
                    vehicle = self.env["fleet.vehicle"].browse(vehicle_id)
                    registry._action_install_component(vehicle, fields.Date.context_today(self), install_value, 0.0, record.note)
                if state == "removed" and registry.state == "installed":
                    registry._action_remove_component(fields.Date.context_today(self), remove_value, 0.0, _("Legacy compatibility operation"), record.note)
                if state == "scrapped":
                    if registry.state == "installed":
                        registry._action_remove_component(fields.Date.context_today(self), remove_value, 0.0, _("Legacy compatibility scrap"), record.note)
                    registry.action_mark_scrapped()
        return records

    @api.constrains("component_type_id", "registry_id")
    def _check_component_type_template(self):
        for record in self:
            template = record.component_type_id._ensure_canonical_template()
            if record.registry_id.template_id != template:
                raise ValidationError(_("Unit Component Code must match the canonical Registry template."))

    def action_mark_installed(self):
        for record in self:
            vehicle = self.env["fleet.vehicle"].browse(self.env.context.get("default_vehicle_id")) or record.vehicle_id
            if not vehicle:
                raise UserError(_("Provide default_vehicle_id in context or use the canonical Install Component action."))
            if record.registry_id.state == "draft":
                record.registry_id.action_set_in_stock()
            record.registry_id._action_install_component(vehicle, fields.Date.context_today(self), 0.0, 0.0, record.note)
        return True

    def action_mark_removed(self):
        for record in self:
            record.registry_id._action_remove_component(fields.Date.context_today(self), 0.0, 0.0, _("Legacy Unit Component action"), record.note)
        return True

    def action_mark_scrapped(self):
        for record in self:
            if record.registry_id.state == "installed":
                record.registry_id._action_remove_component(fields.Date.context_today(self), 0.0, 0.0, _("Legacy Unit Component scrap"), record.note)
            record.registry_id.action_mark_scrapped()
        return True

    @api.constrains("install_date", "remove_date")
    def _check_dates(self):
        for record in self:
            if record.install_date and record.remove_date and record.remove_date < record.install_date:
                raise ValidationError(_("Remove Date cannot be earlier than Install Date."))

    @api.constrains("install_meter_value", "remove_meter_value")
    def _check_meter_values(self):
        for record in self:
            if record.install_meter_value < 0 or record.remove_meter_value < 0:
                raise ValidationError(_("Meter values cannot be negative."))
            if record.install_meter_value and record.remove_meter_value and record.remove_meter_value < record.install_meter_value:
                raise ValidationError(_("Remove meter value cannot be lower than install meter value."))

    @api.onchange("state")
    def _onchange_state_set_dates(self):
        # Compatibility hook retained. Actual dates are set by controlled lifecycle methods.
        return

    def _compute_company_id(self):
        # Compatibility method name retained; company is a stored related field.
        return True




