# -*- coding: utf-8 -*-
"""Install hooks for FleetOne Maintenance History.

The module may be installed into a database that already contains Repair Orders.
A bounded ID-ordered backfill ensures History is usable immediately after install
without transferring transactional ownership away from ``fleetone_repair``.
"""


def post_init_hook(env):
    """Backfill existing Repair Orders in bounded batches after installation."""
    Repair = env["fleetone.repair.order"].sudo()
    History = env["fleetone.maintenance.history"].sudo()

    last_id = 0
    batch_size = 250
    while True:
        orders = Repair.search(
            [("id", ">", last_id)],
            order="id",
            limit=batch_size,
        )
        if not orders:
            break
        History.sync_from_repair_orders(orders)
        last_id = orders[-1].id

