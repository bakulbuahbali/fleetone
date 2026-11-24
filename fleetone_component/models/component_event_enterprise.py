# -*- coding: utf-8 -*-
"""Immutable component event evidence and bounded predecessor integrations."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError


_INTERNAL_LIFECYCLE_CONTEXT = "_fleetone_component_lifecycle_internal"
_CORRECTION_CONTEXT = "_fleetone_component_event_correction"
_LIFECYCLE_EVENT_TYPES = {"receive", "install", "remove", "replace", "scrap"}


class FleetOneComponentEventEnterprise(models.Model):
    _inherit = "fleetone.component.event"

    cost_code_id = fields.Many2one(
        "fleetone.cost.code",
        string="Cost Code",
        ondelete="restrict",
        index=True,
        help="Optional FleetOne cost classification for this component event; accounting posting remains outside this addon.",
    )

    @api.model
    def _selection_linked_document_ref(self):
        # Only models owned by installed predecessors/standard declared dependencies.
        return [
            ("fleet.vehicle", "FleetOne Unit"),
            ("maintenance.request", "Maintenance Request"),
            ("stock.picking", "Stock Picking"),
            ("stock.move", "Stock Move"),
            ("res.partner", "Partner"),
        ]

    @api.model_create_multi
    def create(self, vals_list):
        internal = self.env.context.get(_INTERNAL_LIFECYCLE_CONTEXT)
        if not internal and any(vals.get("event_type") in _LIFECYCLE_EVENT_TYPES for vals in vals_list):
            raise AccessError(_("Receive/install/remove/replace/scrap events are created only by controlled component lifecycle operations."))
        return super().create(vals_list)

    def write(self, vals):
        if not self.env.context.get(_CORRECTION_CONTEXT):
            raise AccessError(_("Component event history is immutable. Record a new correction/note event instead of editing historical evidence."))
        if not self.env.user.has_group("fleetone_component.group_fleetone_component_manager"):
            raise AccessError(_("Only a Component Manager may perform an explicitly authorized event correction."))
        return super().write(vals)

    def unlink(self):
        raise AccessError(_("Component lifecycle/event history cannot be deleted. It is audit evidence."))

    def _apply_event_to_registry(self):
        # Compatibility method retained from the original source. Registry state is now
        # mutated only by component_registry_enterprise controlled lifecycle methods.
        return True

    def action_view_registry(self):
        self.ensure_one()
        return super().action_view_registry()

    def action_open_event(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Component Event"),
            "res_model": "fleetone.component.event",
            "res_id": self.id,
            "view_mode": "form",
            "target": "current",
        }




