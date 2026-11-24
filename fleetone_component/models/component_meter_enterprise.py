# -*- coding: utf-8 -*-
"""Security and audit controls for component-specific readings."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError


class FleetOneComponentMeterEnterprise(models.Model):
    _inherit = "fleetone.component.meter"

    # Snapshot the Unit at reading time. The original stored-related field would
    # otherwise lose historical Unit association after the component is removed.
    vehicle_id = fields.Many2one(
        "fleet.vehicle",
        string="Vehicle at Reading",
        index=True,
        readonly=True,
        ondelete="set null",
        help="Unit snapshot when this component reading was recorded.",
    )

    @api.model
    def _selection_linked_document_ref(self):
        return [
            ("fleet.vehicle", "FleetOne Unit"),
            ("maintenance.request", "Maintenance Request"),
            ("stock.picking", "Stock Picking"),
            ("stock.move", "Stock Move"),
        ]

    @api.model_create_multi
    def create(self, vals_list):
        if not self.env.user.has_group("fleetone_component.group_fleetone_component_installer"):
            raise AccessError(_("Only a Component Installer or Manager may record component readings."))
        prepared = []
        for incoming in vals_list:
            vals = dict(incoming)
            if vals.get("registry_id") and not vals.get("vehicle_id"):
                registry = self.env["fleetone.component.registry"].browse(vals["registry_id"])
                if registry.exists() and registry.vehicle_id:
                    vals["vehicle_id"] = registry.vehicle_id.id
            prepared.append(vals)
        return super().create(prepared)

    def write(self, vals):
        immutable = {"registry_id", "meter_type", "meter_label", "reading_date", "value", "is_reset", "source"}
        if immutable.intersection(vals) and not self.env.context.get("_fleetone_component_meter_correction"):
            raise AccessError(_("Recorded component readings are immutable. Add a new reading or use the manager correction workflow."))
        if self.env.context.get("_fleetone_component_meter_correction") and not self.env.user.has_group(
            "fleetone_component.group_fleetone_component_manager"
        ):
            raise AccessError(_("Only a Component Manager may correct a recorded reading."))
        return super().write(vals)

    def unlink(self):
        raise AccessError(_("Component reading history cannot be deleted. Archive/correct through controlled administration."))

    @api.model
    def _cron_meter_validation_reminder(self):
        """Flag impossible negative deltas that may exist in migrated legacy data."""
        activity_type = self.env.ref("fleetone_component.mail_activity_type_component_meter_validation", raise_if_not_found=False)
        if not activity_type:
            return 0
        suspicious = self.search([("active", "=", True), ("delta_value", "<", 0)], limit=500)
        created = 0
        for reading in suspicious:
            registry = reading.registry_id
            summary = _("Review component meter sequence")
            existing = registry.activity_ids.filtered(lambda a: a.activity_type_id == activity_type and a.summary == summary)
            if not existing:
                registry.activity_schedule(
                    "fleetone_component.mail_activity_type_component_meter_validation",
                    summary=summary,
                    note=_("A migrated component reading has a negative delta. Review reading %s.") % reading.display_name,
                )
                created += 1
        return created

    def action_open_reading(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Component Reading"),
            "res_model": "fleetone.component.meter",
            "res_id": self.id,
            "view_mode": "form",
            "target": "current",
        }




