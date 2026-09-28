# -*- coding: utf-8 -*-
# Part of FleetOne (Odoo 19 CE). See LICENSE file for copyright and licensing details.


def post_init_hook(env):
    """Provision a primary Meter Master for FleetOne Units that predate addon #12.

    The hook preserves existing Odoo odometer/hour/other summary values as opening
    evidence. It does not overwrite existing FleetOne Meter Masters.
    """
    env["fleetone.vehicle.meter"].sudo().action_sync_missing_from_vehicle_master()

