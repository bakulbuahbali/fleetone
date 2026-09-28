# -*- coding: utf-8 -*-
"""Refresh history when Workshop execution evidence changes.

Workshop summary metrics are computed from assignments, approved time entries,
and QA checks. Those child records can change without writing the Workshop
Order itself, so this bridge keeps the Maintenance History read model current
without moving ownership of Workshop data into this addon.

Odoo 19 registry note:
Shared bridge behavior is implemented as module-level functions rather than a
plain Python mixin base. Odoo dynamically rebuilds ORM model bases while loading
the registry, and non-ORM Python bases can cause a CPython object-layout
mismatch during that process.
"""

from odoo import api, models


def _maintenance_history_repair_orders(records):
    """Return Repair Orders affected by Workshop child records."""
    workshops = records.mapped("workshop_order_id")
    return workshops.mapped("repair_order_id")


def _sync_maintenance_history(records, repair_orders):
    """Refresh only the affected Repair Order history snapshots."""
    if repair_orders:
        records.env["fleetone.maintenance.history"].sync_from_repair_orders(
            repair_orders
        )


class FleetOneWorkshopAssignmentMaintenanceHistory(models.Model):
    _inherit = "fleetone.workshop.assignment"

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        _sync_maintenance_history(
            records,
            _maintenance_history_repair_orders(records),
        )
        return records

    def write(self, vals):
        old_orders = _maintenance_history_repair_orders(self)
        result = super().write(vals)
        _sync_maintenance_history(
            self,
            old_orders | _maintenance_history_repair_orders(self),
        )
        return result

    def unlink(self):
        orders = _maintenance_history_repair_orders(self)
        result = super().unlink()
        _sync_maintenance_history(self, orders)
        return result


class FleetOneWorkshopTimeEntryMaintenanceHistory(models.Model):
    _inherit = "fleetone.workshop.time.entry"

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        _sync_maintenance_history(
            records,
            _maintenance_history_repair_orders(records),
        )
        return records

    def write(self, vals):
        old_orders = _maintenance_history_repair_orders(self)
        result = super().write(vals)
        _sync_maintenance_history(
            self,
            old_orders | _maintenance_history_repair_orders(self),
        )
        return result

    def unlink(self):
        orders = _maintenance_history_repair_orders(self)
        result = super().unlink()
        _sync_maintenance_history(self, orders)
        return result


class FleetOneWorkshopQACheckMaintenanceHistory(models.Model):
    _inherit = "fleetone.workshop.qa.check"

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        _sync_maintenance_history(
            records,
            _maintenance_history_repair_orders(records),
        )
        return records

    def write(self, vals):
        old_orders = _maintenance_history_repair_orders(self)
        result = super().write(vals)
        _sync_maintenance_history(
            self,
            old_orders | _maintenance_history_repair_orders(self),
        )
        return result

    def unlink(self):
        orders = _maintenance_history_repair_orders(self)
        result = super().unlink()
        _sync_maintenance_history(self, orders)
        return result

