


# -*- coding: utf-8 -*-
"""Navigation-only extension. No business records are mutated by these methods."""
from odoo import models, _
from odoo.exceptions import UserError

_RELATIONS = {'component_registry_ids': ('fleetone.component.registry',
                            'vehicle_id',
                            'Komponen Terpasang',
                            'view_access_component_registry_ids_list'),
 'component_event_ids': ('fleetone.component.event',
                         'vehicle_id',
                         'Riwayat Event Komponen',
                         'view_access_component_event_ids_list'),
 'component_meter_ids': ('fleetone.component.meter',
                         'vehicle_id',
                         'Pembacaan Meter Komponen',
                         'view_access_component_meter_ids_list'),
 'component_attachment_ids': ('fleetone.component.attachment',
                              'vehicle_id',
                              'Lampiran Komponen',
                              'view_access_component_attachment_ids_list'),
 'fleetone_document_ids': ('fleetone.document',
                           'vehicle_id',
                           'Dokumen Kendaraan',
                           'view_access_fleetone_document_ids_list'),
 'fleetone_fluid_ticket_ids': ('fleetone.fluid.ticket',
                               'vehicle_id',
                               'Riwayat Fluid',
                               'view_access_fleetone_fluid_ticket_ids_list'),
 'fleetone_fuel_ticket_ids': ('fleetone.fuel.ticket',
                              'vehicle_id',
                              'Riwayat Fuel',
                              'view_access_fleetone_fuel_ticket_ids_list'),
 'fleetone_license_ids': ('fleetone.unit.license',
                          'vehicle_id',
                          'Register Lisensi / Permit',
                          'view_access_fleetone_license_ids_list'),
 'vehicle_license_ids': ('fleetone.vehicle.license',
                         'vehicle_id',
                         'Lisensi Kendaraan',
                         'view_access_vehicle_license_ids_list'),
 'permit_ids': ('fleetone.permit', 'vehicle_id', 'Permit Kendaraan', 'view_access_permit_ids_list'),
 'fleetone_maintenance_history_ids': ('fleetone.maintenance.history',
                                      'vehicle_id',
                                      'Riwayat Maintenance',
                                      'view_access_fleetone_maintenance_history_ids_list'),
 'fleetone_meter_ids': ('fleetone.vehicle.meter',
                        'vehicle_id',
                        'Meter Kendaraan',
                        'view_access_fleetone_meter_ids_list'),
 'fleetone_recall_line_ids': ('fleetone.recall.unit.line',
                              'vehicle_id',
                              'Riwayat Recall',
                              'view_access_fleetone_recall_line_ids_list'),
 'fleetone_tickler_ids': ('fleetone.vehicle.tickler',
                          'vehicle_id',
                          'Temuan / Tickler',
                          'view_access_fleetone_tickler_ids_list'),
 'fleetone_tire_ids': ('fleetone.tire', 'vehicle_id', 'Ban Terpasang', 'view_access_fleetone_tire_ids_list'),
 'fleetone_tracker_assignment_ids': ('fleetone.vehicle.tracker.assignment',
                                     'vehicle_id',
                                     'Assignment Tracker',
                                     'view_access_fleetone_tracker_assignment_ids_list'),
 'fleetone_picture_ids': ('fleetone.vehicle.picture',
                          'vehicle_id',
                          'Foto Kendaraan',
                          'view_access_fleetone_picture_ids_list')}
_SECTIONS = {'components': ('Komponen', 'view_section_components'),
 'documents': ('Dokumen Kendaraan', 'view_section_documents'),
 'fluid': ('Fluid', 'view_section_fluid'),
 'fuel': ('Fuel', 'view_section_fuel'),
 'licenses': ('Lisensi dan Permit', 'view_section_licenses'),
 'meters': ('Meter Kendaraan', 'view_section_meters'),
 'recalls': ('Recall', 'view_section_recalls'),
 'trackers': ('Tracker', 'view_section_trackers'),
 'pictures': ('Foto Kendaraan', 'view_section_pictures'),
 'tires': ('Ban Terpasang', 'view_section_tires'),
 'maintenance': ('Riwayat Maintenance', 'view_section_maintenance'),
 'ticklers': ('Temuan / Tickler', 'view_section_ticklers')}


class FleetVehicle(models.Model):
    _inherit = "fleet.vehicle"

    def _vehicle_360_navigation_context(self):
        self.ensure_one()
        if not isinstance(self.id, int) or not self.id:
            raise UserError(_("Simpan kendaraan terlebih dahulu."))
        self.check_access("read")
        # Preserve language, timezone and allowed companies; discard unrelated defaults.
        context = {key: value for key, value in self.env.context.items()
                   if not key.startswith(("default_", "search_default_"))
                   and key not in ("group_by", "active_id", "active_ids", "active_model")}
        context.update(default_vehicle_id=self.id, default_company_id=self.company_id.id,
                       active_id=self.id, active_ids=[self.id], active_model="fleet.vehicle")
        return context

    def _vehicle_360_open_relation(self, field_name):
        context = self._vehicle_360_navigation_context()
        model, inverse, title, view_name = _RELATIONS[field_name]
        self.env[model].check_access("read")
        return {
            "type": "ir.actions.act_window", "name": title,
            "res_model": model, "view_mode": "list,form",
            "views": [(self.env.ref("fleetone_vehicle_360_access." + view_name).id, "list"),
                      (False, "form")],
            "domain": [(inverse, "=", self.id)],
            "context": context, "limit": 40, "target": "current",
        }

    def _vehicle_360_open_section(self, section):
        context = self._vehicle_360_navigation_context()
        title, view_name = _SECTIONS[section]
        return {
            "type": "ir.actions.act_window", "name": title,
            "res_model": "fleet.vehicle", "res_id": self.id,
            "view_mode": "form",
            "views": [(self.env.ref("fleetone_vehicle_360_access." + view_name).id, "form")],
            "context": context, "target": "current",
        }

    def action_360_component_registry_ids(self):
        return self._vehicle_360_open_relation('component_registry_ids')

    def action_360_component_event_ids(self):
        return self._vehicle_360_open_relation('component_event_ids')

    def action_360_component_meter_ids(self):
        return self._vehicle_360_open_relation('component_meter_ids')

    def action_360_component_attachment_ids(self):
        return self._vehicle_360_open_relation('component_attachment_ids')

    def action_360_fleetone_document_ids(self):
        return self._vehicle_360_open_relation('fleetone_document_ids')

    def action_360_fleetone_fluid_ticket_ids(self):
        return self._vehicle_360_open_relation('fleetone_fluid_ticket_ids')

    def action_360_fleetone_fuel_ticket_ids(self):
        return self._vehicle_360_open_relation('fleetone_fuel_ticket_ids')

    def action_360_fleetone_license_ids(self):
        return self._vehicle_360_open_relation('fleetone_license_ids')

    def action_360_vehicle_license_ids(self):
        return self._vehicle_360_open_relation('vehicle_license_ids')

    def action_360_permit_ids(self):
        return self._vehicle_360_open_relation('permit_ids')

    def action_360_fleetone_maintenance_history_ids(self):
        return self._vehicle_360_open_relation('fleetone_maintenance_history_ids')

    def action_360_fleetone_meter_ids(self):
        return self._vehicle_360_open_relation('fleetone_meter_ids')

    def action_360_fleetone_recall_line_ids(self):
        return self._vehicle_360_open_relation('fleetone_recall_line_ids')

    def action_360_fleetone_tickler_ids(self):
        return self._vehicle_360_open_relation('fleetone_tickler_ids')

    def action_360_fleetone_tire_ids(self):
        return self._vehicle_360_open_relation('fleetone_tire_ids')

    def action_360_fleetone_tracker_assignment_ids(self):
        return self._vehicle_360_open_relation('fleetone_tracker_assignment_ids')

    def action_360_fleetone_picture_ids(self):
        return self._vehicle_360_open_relation('fleetone_picture_ids')

    def action_360_section_components(self):
        return self._vehicle_360_open_section('components')

    def action_360_section_documents(self):
        return self._vehicle_360_open_section('documents')

    def action_360_section_fluid(self):
        return self._vehicle_360_open_section('fluid')

    def action_360_section_fuel(self):
        return self._vehicle_360_open_section('fuel')

    def action_360_section_licenses(self):
        return self._vehicle_360_open_section('licenses')

    def action_360_section_meters(self):
        return self._vehicle_360_open_section('meters')

    def action_360_section_recalls(self):
        return self._vehicle_360_open_section('recalls')

    def action_360_section_trackers(self):
        return self._vehicle_360_open_section('trackers')

    def action_360_section_pictures(self):
        return self._vehicle_360_open_section('pictures')

    def action_360_section_tires(self):
        return self._vehicle_360_open_section('tires')

    def action_360_section_maintenance(self):
        return self._vehicle_360_open_section('maintenance')

    def action_360_section_ticklers(self):
        return self._vehicle_360_open_section('ticklers')


    def action_360_open_hub(self):
        context = self._vehicle_360_navigation_context()
        return {
            "type": "ir.actions.act_window",
            "name": _("Vehicle 360"),
            "res_model": "fleet.vehicle",
            "res_id": self.id,
            "view_mode": "form",
            "views": [(self.env.ref(
                "fleetone_vehicle_360_access.view_vehicle_360_navigation_form"
            ).id, "form")],
            "context": context,
            "target": "current",
        }


