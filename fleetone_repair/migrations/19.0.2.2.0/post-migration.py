

# -*- coding: utf-8 -*-
"""Freeze historical Repair Part warranty terms during 19.0.2.2.0 upgrade."""

from odoo import SUPERUSER_ID, api, fields
from odoo.addons.fleetone_repair.models.common import _REPAIR_INTERNAL_TOKEN


def migrate(cr, version):
    env = api.Environment(cr, SUPERUSER_ID, {})
    lines = env["fleetone.repair.part"].with_context(active_test=False).search([
        ("warranty_snapshot_version", "=", False),
    ])
    for line in lines:
        order = line.repair_order_id
        install_dt = order.close_date or order.open_date
        values = {
            "warranty_snapshot_version": "legacy-v1",
            "warranty_days_snapshot": line.part_id.warranty_days or 0,
            "warranty_distance_snapshot": line.part_id.warranty_distance or 0.0,
            "warranty_hours_snapshot": line.part_id.warranty_hours or 0.0,
            "warranty_guidance_snapshot": line.part_id.warranty_note or False,
            "warranty_install_date": fields.Date.to_date(install_dt) if install_dt else False,
            "warranty_install_odometer": order.odometer_snapshot or 0.0,
            "warranty_install_hours": order.hour_snapshot or 0.0,
        }
        line.with_context(_fleetone_repair_internal_token=_REPAIR_INTERNAL_TOKEN).write(values)


