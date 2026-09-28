# -*- coding: utf-8 -*-
"""Controlled manager-only reassignment of a document to a new business owner."""

from odoo import _, api, fields, models
from odoo.exceptions import AccessError, ValidationError


class FleetoneDocumentReassignWizard(models.TransientModel):
    _name = "fleetone.document.reassign.wizard"
    _description = "FleetOne Document Reassign Wizard"

    document_id = fields.Many2one(
        "fleetone.document",
        required=True,
        readonly=True,
    )
    target_kind = fields.Selection(
        [
            ("global", "Global"),
            ("vehicle", "Vehicle"),
            ("driver", "Driver"),
            ("component", "Component"),
            ("driver_license", "Driver License"),
            ("driver_certification", "Driver Certification"),
            ("driver_medical", "Driver Medical / Screening"),
            ("driver_training", "Driver Training"),
            ("unit_license", "Unit License / Permit"),
            ("vehicle_license", "Vehicle License"),
            ("permit", "Permit"),
            ("stock_picking", "Stock Picking"),
            ("partner", "Partner / Vendor"),
        ],
        required=True,
        default="global",
    )
    vehicle_id = fields.Many2one("fleet.vehicle")
    driver_profile_id = fields.Many2one("fleetone.driver")
    component_id = fields.Many2one("fleetone.component.registry")
    driver_license_id = fields.Many2one("fleetone.driver.license")
    driver_certification_id = fields.Many2one("fleetone.driver.certification")
    driver_medical_id = fields.Many2one("fleetone.driver.medical")
    driver_training_id = fields.Many2one("fleetone.driver.training")
    unit_license_id = fields.Many2one("fleetone.unit.license")
    vehicle_license_id = fields.Many2one("fleetone.vehicle.license")
    permit_id = fields.Many2one("fleetone.permit")
    stock_picking_id = fields.Many2one("stock.picking")
    partner_id = fields.Many2one("res.partner")
    reason = fields.Text(required=True)

    def _require_manager(self):
        if not (
            self.env.su
            or self.env.user.has_group("fleetone_documents.group_document_manager")
        ):
            raise AccessError(_("FleetOne Document Manager access is required to reassign documents."))

    def _target_values(self):
        self.ensure_one()
        target_map = {
            "vehicle": ("vehicle_id", self.vehicle_id),
            "driver": ("driver_profile_id", self.driver_profile_id),
            "component": ("component_id", self.component_id),
            "driver_license": ("driver_license_id", self.driver_license_id),
            "driver_certification": ("driver_certification_id", self.driver_certification_id),
            "driver_medical": ("driver_medical_id", self.driver_medical_id),
            "driver_training": ("driver_training_id", self.driver_training_id),
            "unit_license": ("unit_license_id", self.unit_license_id),
            "vehicle_license": ("vehicle_license_id", self.vehicle_license_id),
            "permit": ("permit_id", self.permit_id),
            "stock_picking": ("stock_picking_id", self.stock_picking_id),
            "partner": ("partner_id", self.partner_id),
        }
        if self.target_kind == "global":
            return {}
        field_name, record = target_map[self.target_kind]
        if not record:
            raise ValidationError(_("Please select the target record."))
        return {field_name: record.id}

    def action_reassign(self):
        self.ensure_one()
        self._require_manager()

        clear_fields = {
            "vehicle_id": False,
            "driver_profile_id": False,
            "driver_id": False,
            "component_id": False,
            "driver_license_id": False,
            "driver_certification_id": False,
            "driver_medical_id": False,
            "driver_training_id": False,
            "unit_license_id": False,
            "vehicle_license_id": False,
            "permit_id": False,
            "stock_picking_id": False,
            "partner_id": False,
        }
        target = self._target_values()
        values = dict(clear_fields)
        values.update(target)

        scope_map = {
            "global": "global",
            "vehicle": "vehicle",
            "driver": "driver",
            "component": "component",
            "driver_license": "license",
            "driver_certification": "license",
            "driver_medical": "license",
            "driver_training": "license",
            "unit_license": "license",
            "vehicle_license": "license",
            "permit": "license",
            "stock_picking": "inventory",
            "partner": "vendor",
        }
        values["document_scope"] = scope_map[self.target_kind]

        old_target = self.document_id.target_display_name
        self.document_id.write(values)
        self.document_id.message_post(
            body=_(
                "Document reassigned from <b>%s</b> to <b>%s</b>.<br/>Reason: %s"
            )
            % (
                old_target or _("Unassigned"),
                self.document_id.target_display_name or _("Unassigned"),
                self.reason,
            )
        )
        return {
            "type": "ir.actions.act_window",
            "name": _("Document"),
            "res_model": "fleetone.document",
            "res_id": self.document_id.id,
            "view_mode": "form",
            "target": "current",
        }

