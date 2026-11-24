# -*- coding: utf-8 -*-
"""Bounded bridges to standard Odoo stock and maintenance.

The bridge records component evidence only. It does not recreate inventory,
repair/workshop, vehicle-meter, or PM engines owned elsewhere.
"""

from odoo import fields, models, _
from odoo.exceptions import AccessError


class StockMoveComponentEnterprise(models.Model):
    _inherit = "stock.move"

    def _fleetone_component_after_done(self):
        self.ensure_one()
        if self.fleetone_component_flow in (False, "none"):
            return True
        enabled = self.env["ir.config_parameter"].sudo().get_param(
            "fleetone_component.enable_stock_integration", "False"
        )
        if str(enabled).lower() not in {"1", "true", "yes"}:
            return True
        registry = self.fleetone_component_registry_id
        if not registry:
            # A template-only stock move is valid stock evidence, but an individual
            # component event requires a serialized Registry by design.
            return True
        if not self.env.user.has_group("fleetone_component.group_fleetone_component_installer"):
            raise AccessError(_("Component-linked stock flows require the Component Installer role."))

        if self.fleetone_component_flow in {"receive", "return"}:
            if registry.state in {"draft", "removed"}:
                registry.action_set_in_stock()
                self.fleetone_component_event_id = registry.last_lifecycle_event_id.id
            return True

        event_type = "transfer" if self.fleetone_component_flow in {"transfer", "issue"} else "note"
        event = self.env["fleetone.component.event"].create({
            "company_id": registry.company_id.id,
            "registry_id": registry.id,
            "template_id": registry.template_id.id,
            "vehicle_id": self.fleetone_vehicle_id.id if self.fleetone_vehicle_id else registry.vehicle_id.id,
            "event_type": event_type,
            "event_date": fields.Datetime.now(),
            "description": _("Stock Move: %s") % (self.reference or self.picking_id.name or self.name or ""),
            "external_reference": self.reference or (self.picking_id.name if self.picking_id else "") or "",
            "linked_document_ref": (
                f"stock.picking,{self.picking_id.id}" if self.picking_id else f"stock.move,{self.id}"
            ),
        })
        self.fleetone_component_event_id = event.id
        return True


class MaintenanceRequestComponentEnterprise(models.Model):
    _inherit = "maintenance.request"

    def _fleetone_component_require_installer(self):
        if not self.env.user.has_group("fleetone_component.group_fleetone_component_installer"):
            raise AccessError(_("Component-linked maintenance evidence requires the Component Installer role."))

    def _fleetone_component_post_create(self):
        enabled = self.env["ir.config_parameter"].sudo().get_param(
            "fleetone_component.enable_maintenance_integration", "False"
        )
        if str(enabled).lower() not in {"1", "true", "yes"}:
            return True
        for request in self:
            if request.fleetone_component_issue_type in (False, "none"):
                continue
            registry = request.fleetone_component_registry_id
            if not registry:
                # No physical component => no serialized component history record.
                continue
            request._fleetone_component_require_installer()
            event_type = {
                "inspect": "inspect",
                "repair": "repair",
                "overhaul": "overhaul",
                "failure": "failure",
            }.get(request.fleetone_component_issue_type, "note")
            event = request.env["fleetone.component.event"].create({
                "company_id": registry.company_id.id,
                "template_id": registry.template_id.id,
                "registry_id": registry.id,
                "vehicle_id": request.fleetone_vehicle_id.id or registry.vehicle_id.id,
                "event_type": event_type,
                "event_date": fields.Datetime.now(),
                "description": _("Maintenance Request Created: %s") % (request.name or ""),
                "external_reference": request.name or "",
                "linked_document_ref": f"maintenance.request,{request.id}",
            })
            request.fleetone_component_event_id = event.id
            if request.fleetone_component_meter_value:
                meter = request.env["fleetone.component.meter"].create(
                    request._fleetone_prepare_meter_vals(registry, fields.Datetime.now(), source="workshop")
                )
                request.fleetone_component_meter_id = meter.id
        return True

    def _fleetone_component_post_close(self):
        enabled = self.env["ir.config_parameter"].sudo().get_param(
            "fleetone_component.enable_maintenance_integration", "False"
        )
        if str(enabled).lower() not in {"1", "true", "yes"}:
            return True
        for request in self:
            registry = request.fleetone_component_registry_id
            if not registry:
                continue
            request._fleetone_component_require_installer()
            close_event_type = {
                "repair": "repair",
                "overhaul": "overhaul",
                "failure": "repair",
            }.get(request.fleetone_component_issue_type, "note")
            event = request.env["fleetone.component.event"].create({
                "company_id": registry.company_id.id,
                "template_id": registry.template_id.id,
                "registry_id": registry.id,
                "vehicle_id": request.fleetone_vehicle_id.id or registry.vehicle_id.id,
                "event_type": close_event_type,
                "event_date": fields.Datetime.now(),
                "description": _("Maintenance Request Closed: %s") % (request.name or ""),
                "external_reference": request.name or "",
                "linked_document_ref": f"maintenance.request,{request.id}",
            })
            request.fleetone_component_event_id = event.id
            if request.fleetone_component_meter_value:
                meter = request.env["fleetone.component.meter"].create(
                    request._fleetone_prepare_meter_vals(registry, fields.Datetime.now(), source="workshop")
                )
                request.fleetone_component_meter_id = meter.id
        return True




