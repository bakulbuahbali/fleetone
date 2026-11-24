# -*- coding: utf-8 -*-
from odoo import api, SUPERUSER_ID

def migrate(cr, version):
    cr.execute("UPDATE fleetone_maintenance_history SET legacy_elapsed_hours=downtime_hours WHERE legacy_elapsed_hours IS NULL OR legacy_elapsed_hours=0")
    env = api.Environment(cr, SUPERUSER_ID, {})
    histories = env["fleetone.maintenance.history"].search([])
    for history in histories:
        env["fleetone.maintenance.history"].sync_from_repair_orders(history.repair_order_id)
