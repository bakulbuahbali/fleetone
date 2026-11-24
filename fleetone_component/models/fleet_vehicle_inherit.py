# -*- coding: utf-8 -*-
# Part of FleetOne. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class FleetVehicle(models.Model):
    _inherit = "fleet.vehicle"

    # -------------------------------------------------------------------------
    # Components (Installed / History)
    # -------------------------------------------------------------------------
    component_registry_ids = fields.One2many(
        "fleetone.component.registry",
        "vehicle_id",
        string="Installed Components",
        help="Daftar unit komponen yang sedang terpasang pada kendaraan ini "
             "(registry dengan status installed akan mengisi vehicle_id).",
    )

    component_installed_count = fields.Integer(
        string='Installed Component Count',
        compute="_compute_component_counts",
        help="Jumlah komponen yang sedang terpasang (status installed).",
    )

    component_total_count = fields.Integer(
        string="All Components",
        compute="_compute_component_counts",
        help="Jumlah total komponen yang pernah terkait kendaraan ini (installed + removed historis).",
    )

    # Event history (install/remove/replace/repair/inspect/etc.)
    component_event_ids = fields.One2many(
        "fleetone.component.event",
        "vehicle_id",
        string="Component Events",
        help="Riwayat event komponen pada kendaraan ini (install/remove/replace/repair/inspect/dll.).",
    )

    component_event_count = fields.Integer(
        string='Component Event Count',
        compute="_compute_component_counts",
        help="Jumlah event komponen terkait kendaraan ini.",
    )

    # Meter readings for components currently/previously on this vehicle (via registry relation)
    component_meter_ids = fields.One2many(
        "fleetone.component.meter",
        "vehicle_id",
        string="Component Meters",
        help="Meter readings komponen yang terkait kendaraan ini "
             "(field vehicle_id pada meter adalah related dari registry).",
    )

    component_meter_count = fields.Integer(
        string='Component Meter Count',
        compute="_compute_component_counts",
        help="Jumlah meter readings komponen terkait kendaraan ini.",
    )

    # Attachments tied to vehicle (docs/photos)
    component_attachment_ids = fields.One2many(
        "fleetone.component.attachment",
        "vehicle_id",
        string="Component Attachments",
        help="Dokumen/foto komponen yang dikaitkan ke kendaraan ini.",
    )

    component_attachment_count = fields.Integer(
        string='Component Attachment Count',
        compute="_compute_component_counts",
        help="Jumlah lampiran/dokumen komponen terkait kendaraan ini.",
    )

    # -------------------------------------------------------------------------
    # Optional: Primary/Key Components (convenience fields)
    # -------------------------------------------------------------------------
    engine_component_id = fields.Many2one(
        "fleetone.component.registry",
        string="Engine Component",
        domain="[('state','=','installed'), ('vehicle_id','=',id)]",
        help="Opsional: pilih komponen engine utama yang sedang terpasang pada kendaraan ini.",
    )

    transmission_component_id = fields.Many2one(
        "fleetone.component.registry",
        string="Transmission Component",
        domain="[('state','=','installed'), ('vehicle_id','=',id)]",
        help="Opsional: pilih komponen transmisi utama yang sedang terpasang pada kendaraan ini.",
    )

    battery_component_id = fields.Many2one(
        "fleetone.component.registry",
        string="Battery Component",
        domain="[('state','=','installed'), ('vehicle_id','=',id)]",
        help="Opsional: pilih komponen baterai utama yang sedang terpasang pada kendaraan ini.",
    )

    # -------------------------------------------------------------------------
    # Compute
    # -------------------------------------------------------------------------
    def _compute_component_counts(self):
        """
        Menghitung jumlah komponen/event/meter/attachment yang terkait kendaraan.
        Catatan:
        - component_total_count: kita hitung berdasarkan event install/remove/replace yang vehicle_id = kendaraan.
          Ini berguna untuk melihat historis, bukan hanya yang currently installed.
        """
        Registry = self.env["fleetone.component.registry"]
        Event = self.env["fleetone.component.event"]
        Meter = self.env["fleetone.component.meter"]
        Attach = self.env["fleetone.component.attachment"]

        for vehicle in self:
            vehicle.component_installed_count = Registry.search_count(
                [
                    ("vehicle_id", "=", vehicle.id),
                    ("state", "=", "installed"),
                    ("active", "=", True),
                ]
            )

            # Total: registry yang currently linked ke vehicle_id + historis via event
            # Karena registry akan set vehicle_id False saat removed, maka historis tidak terlihat dari registry.
            # Jadi kita gunakan event untuk memperkirakan total komponen yang pernah menyentuh vehicle ini.
            event_reg_ids = Event.search(
                [("vehicle_id", "=", vehicle.id), ("registry_id", "!=", False)],
            ).mapped("registry_id").ids

            current_reg_ids = Registry.search([("vehicle_id", "=", vehicle.id)]).ids
            vehicle.component_total_count = len(set(event_reg_ids + current_reg_ids))

            vehicle.component_event_count = Event.search_count([("vehicle_id", "=", vehicle.id)])
            vehicle.component_meter_count = Meter.search_count([("vehicle_id", "=", vehicle.id)])
            vehicle.component_attachment_count = Attach.search_count([("vehicle_id", "=", vehicle.id)])

    # -------------------------------------------------------------------------
    # Actions (Smart Buttons)
    # -------------------------------------------------------------------------
    def action_view_installed_components(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Installed Components"),
            "res_model": "fleetone.component.registry",
            "view_mode": "list,form",
            "domain": [
                ("vehicle_id", "=", self.id),
                ("state", "=", "installed"),
            ],
            "context": {"search_default_vehicle_id": self.id},
            "target": "current",
        }

    def action_view_component_events(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Component Events"),
            "res_model": "fleetone.component.event",
            "view_mode": "list,form",
            "domain": [("vehicle_id", "=", self.id)],
            "context": {"default_vehicle_id": self.id},
            "target": "current",
        }

    def action_view_component_meters(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Component Meters"),
            "res_model": "fleetone.component.meter",
            "view_mode": "list,form",
            "domain": [("vehicle_id", "=", self.id)],
            "context": {"search_default_vehicle_id": self.id},
            "target": "current",
        }

    def action_view_component_attachments(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Component Attachments"),
            "res_model": "fleetone.component.attachment",
            "view_mode": "list,form",
            "domain": [("vehicle_id", "=", self.id)],
            "context": {"default_vehicle_id": self.id},
            "target": "current",
        }

    def action_view_all_related_components(self):
        """
        Menampilkan semua registry yang pernah terkait (berdasarkan event),
        plus yang currently installed.
        """
        self.ensure_one()
        Event = self.env["fleetone.component.event"]
        Registry = self.env["fleetone.component.registry"]

        event_reg_ids = Event.search([("vehicle_id", "=", self.id)]).mapped("registry_id").ids
        current_reg_ids = Registry.search([("vehicle_id", "=", self.id)]).ids
        all_reg_ids = list(set(event_reg_ids + current_reg_ids))

        return {
            "type": "ir.actions.act_window",
            "name": _("All Related Components"),
            "res_model": "fleetone.component.registry",
            "view_mode": "list,form",
            "domain": [("id", "in", all_reg_ids)],
            "context": {"search_default_vehicle_id": self.id},
            "target": "current",
        }

    # -------------------------------------------------------------------------
    # Optional validation (soft)
    # -------------------------------------------------------------------------
    @api.constrains("engine_component_id", "transmission_component_id", "battery_component_id")
    def _check_primary_components_installed(self):
        """
        Pastikan primary component yang dipilih benar-benar installed pada vehicle ini.
        """
        for vehicle in self:
            for field_name, label in [
                ("engine_component_id", "Engine Component"),
                ("transmission_component_id", "Transmission Component"),
                ("battery_component_id", "Battery Component"),
            ]:
                comp = vehicle[field_name]
                if comp and (comp.state != "installed" or comp.vehicle_id.id != vehicle.id):
                    raise ValidationError(
                        _("%s harus mengacu pada component registry yang statusnya Installed pada kendaraan ini.")
                        % label
                    )




