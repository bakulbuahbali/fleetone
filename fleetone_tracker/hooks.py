# -*- coding: utf-8 -*-
# Part of FleetOne (Odoo 19 CE). See LICENSE file for copyright and licensing details.


def post_init_hook(env):
    """Create Tracker Master rows for FleetOne-managed units that predate addon #11."""
    env["fleetone.tracker.unit"].sudo().action_sync_missing_from_vehicle_master()

