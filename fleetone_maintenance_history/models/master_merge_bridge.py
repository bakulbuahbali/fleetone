# -*- coding: utf-8 -*-
"""Preserve FleetWise Replace & Delete master-code workflows.

FleetOne Base performs authorized master replacement through normal ORM writes.
Maintenance History snapshots are otherwise immutable, so affected snapshot
references are moved under this addon's private owner token *before* the
canonical master merge runs. If the canonical merge fails, the whole
transaction rolls back.

Odoo 19 registry note:
Do not mix a plain Python helper class into an ORM model's Python bases. Odoo 19
rebuilds model class bases during registry setup; non-ORM helper bases can make
CPython reject that base reassignment with an object-layout mismatch. Shared
logic therefore lives in the module-level helper below.
"""

from odoo import models

from .common import _MH_INTERNAL_TOKEN


def _replace_snapshot_reference(record, replacement, model_name, field_name):
    """Move one protected snapshot reference before the canonical master merge."""
    record.ensure_one()
    target = record.env[model_name].sudo().with_context(
        _fleetone_mh_internal_token=_MH_INTERNAL_TOKEN,
        active_test=False,
    )
    records = target.search([(field_name, "=", record.id)])
    if records:
        records.write({field_name: replacement.id})


class FleetOneMaintenanceHistoryDepartment(models.Model):
    _inherit = "fleetone.department"

    def action_merge_master_code(self, replacement):
        _replace_snapshot_reference(
            self,
            replacement,
            "fleetone.maintenance.history",
            "department_id",
        )
        return super().action_merge_master_code(replacement)


class FleetOneMaintenanceHistoryLocation(models.Model):
    _inherit = "fleetone.location"

    def action_merge_master_code(self, replacement):
        _replace_snapshot_reference(
            self,
            replacement,
            "fleetone.maintenance.history",
            "location_id",
        )
        return super().action_merge_master_code(replacement)


class FleetOneMaintenanceHistoryCostCode(models.Model):
    _inherit = "fleetone.cost.code"

    def action_merge_master_code(self, replacement):
        _replace_snapshot_reference(
            self,
            replacement,
            "fleetone.maintenance.history.job",
            "cost_code_id",
        )
        return super().action_merge_master_code(replacement)


class FleetOneMaintenanceHistoryPMRepairCode(models.Model):
    _inherit = "fleetone.pm.repair.code"

    def action_merge_master_code(self, replacement):
        _replace_snapshot_reference(
            self,
            replacement,
            "fleetone.maintenance.history.job",
            "repair_code_id",
        )
        return super().action_merge_master_code(replacement)

