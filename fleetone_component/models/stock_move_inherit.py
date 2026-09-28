
# -*- coding: utf-8 -*-
# Part of FleetOne. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class StockMove(models.Model):
    _inherit = "stock.move"

    # -------------------------------------------------------------------------
    # FleetOne Component bridge
    # -------------------------------------------------------------------------
    fleetone_component_registry_id = fields.Many2one(
        "fleetone.component.registry",
        string="Component Registry",
        index=True,
        ondelete="set null",
        tracking=True,
        help="Opsional: jika stock move ini memindahkan unit komponen tertentu (serial/registry).",
    )

    fleetone_component_template_id = fields.Many2one(
        "fleetone.component.template",
        string="Component Template",
        index=True,
        ondelete="set null",
        tracking=True,
        help="Opsional: jika stock move ini terkait template komponen (tanpa serial).",
    )

    fleetone_component_event_id = fields.Many2one(
        "fleetone.component.event",
        string="Component Event",
        index=True,
        ondelete="set null",
        tracking=False,
        help="Opsional: event FleetOne yang dibuat/dikaitkan saat stock move selesai.",
    )

    fleetone_component_flow = fields.Selection(
        [
            ("none", "None"),
            ("receive", "Receive to Stock"),
            ("issue", "Issue / Consume"),
            ("transfer", "Internal Transfer"),
            ("return", "Return"),
        ],
        string="Component Flow",
        default="none",
        index=True,
        tracking=True,
        help="Klasifikasi flow komponen untuk memudahkan otomatisasi event registry.",
    )

    fleetone_vehicle_id = fields.Many2one(
        "fleet.vehicle",
        string="Related Vehicle",
        index=True,
        tracking=True,
        ondelete="set null",
        help="Opsional: jika komponen ditransfer/di-issue untuk kendaraan tertentu.",
    )

    fleetone_component_note = fields.Char(
        string="Component Note",
        help="Catatan singkat terkait komponen pada move ini (opsional).",
    )

    # -------------------------------------------------------------------------
    # Constraints / Validations
    # -------------------------------------------------------------------------
    @api.constrains("fleetone_component_registry_id", "fleetone_component_template_id")
    def _check_component_link_consistency(self):
        """
        Jika registry dipilih, template harus sesuai (atau auto-derive).
        """
        for move in self:
            if move.fleetone_component_registry_id and move.fleetone_component_template_id:
                if move.fleetone_component_registry_id.template_id.id != move.fleetone_component_template_id.id:
                    raise ValidationError(
                        _("Component Template pada move harus sama dengan template dari Component Registry.")
                    )

    @api.onchange("fleetone_component_registry_id")
    def _onchange_component_registry(self):
        for move in self:
            if move.fleetone_component_registry_id:
                move.fleetone_component_template_id = move.fleetone_component_registry_id.template_id
                # Default vehicle mengikuti registry jika installed
                if move.fleetone_component_registry_id.vehicle_id:
                    move.fleetone_vehicle_id = move.fleetone_component_registry_id.vehicle_id

    # -------------------------------------------------------------------------
    # Stock completion hook
    # -------------------------------------------------------------------------
    def _action_done(self, cancel_backorder=False):
        """
        Hook setelah stock move selesai.
        Kita buat event komponen secara opsional dan aman.
        """
        res = super()._action_done(cancel_backorder=cancel_backorder)

        # Buat event hanya jika ada link ke komponen dan flow != none
        # Note: _action_done dipanggil pada recordset; lakukan per move
        for move in self:
            move._fleetone_component_after_done()
        return res

    def _fleetone_component_after_done(self):
        """
        Dipanggil setelah move DONE.
        Membuat/menautkan fleetone.component.event secara minimal berdasarkan flow.
        """
        self.ensure_one()

        if self.fleetone_component_flow in (False, None, "none"):
            return

        # Must have either registry or template
        if not self.fleetone_component_registry_id and not self.fleetone_component_template_id:
            return

        # Determine template/registry
        registry = self.fleetone_component_registry_id
        template = self.fleetone_component_template_id or (registry.template_id if registry else False)

        if not template:
            return

        # Determine event type based on flow
        flow_to_event = {
            "receive": "receive",
            "issue": "remove",      # issue/consume generally means component leaves stock / installed later by wizard
            "transfer": "transfer",
            "return": "receive",
        }
        event_type = flow_to_event.get(self.fleetone_component_flow, "note")

        # Build event values (minimal)
        event_vals = {
            "company_id": self.company_id.id if self.company_id else self.env.company.id,
            "registry_id": registry.id if registry else False,
            "template_id": template.id,
            "vehicle_id": self.fleetone_vehicle_id.id if self.fleetone_vehicle_id else False,
            "event_type": event_type,
            "event_date": fields.Datetime.now(),
            "description": _("Stock Move: %s") % (self.reference or self.picking_id.name or self.name or ""),
            "external_reference": self.reference or (self.picking_id.name if self.picking_id else "") or "",
            "linked_document_ref": f"stock.picking,{self.picking_id.id}" if self.picking_id else False,
        }

        Event = self.env["fleetone.component.event"]
        ev = Event.create(event_vals)
        self.fleetone_component_event_id = ev.id

        # Minimal registry sync:
        # - receive: set in_stock (if not installed)
        # - scrap is not handled here; scrap should be explicit action
        if registry:
            if self.fleetone_component_flow in ("receive", "return") and registry.state in ("draft", "removed"):
                registry.write({"state": "in_stock", "vehicle_id": False})
            # internal transfer could be used as stock relocation; registry stays in_stock unless installed by wizard
            if self.fleetone_component_flow == "transfer" and registry.state == "draft":
                registry.write({"state": "in_stock"})

    # -------------------------------------------------------------------------
    # Action helpers
    # -------------------------------------------------------------------------
    def action_open_component_registry(self):
        self.ensure_one()
        if not self.fleetone_component_registry_id:
            return False
        return {
            "type": "ir.actions.act_window",
            "name": _("Component Registry"),
            "res_model": "fleetone.component.registry",
            "res_id": self.fleetone_component_registry_id.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_open_component_event(self):
        self.ensure_one()
        if not self.fleetone_component_event_id:
            return False
        return {
            "type": "ir.actions.act_window",
            "name": _("Component Event"),
            "res_model": "fleetone.component.event",
            "res_id": self.fleetone_component_event_id.id,
            "view_mode": "form",
            "target": "current",
        }

