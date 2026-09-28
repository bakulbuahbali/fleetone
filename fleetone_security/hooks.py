
# -*- coding: utf-8 -*-
"""Installation compatibility hooks for FleetOne Security."""


def post_init_hook(env):
    """Preserve two historical category XML IDs without creating duplicate roots.

    The original FleetOne Security addon owned its own FleetOne root/security
    categories. FleetOne Base now owns the canonical categories. On a fresh
    install we keep the historical external IDs as aliases to the Base-owned
    records, so downstream code can still resolve the old XML IDs while the UI
    remains free of duplicate FleetOne category roots.
    """
    aliases = {
        "fleetone_security.module_category_fleetone_root": env.ref(
            "fleetone_base.module_category_fleetone"
        ),
        "fleetone_security.module_category_fleetone_security": env.ref(
            "fleetone_base.module_category_fleetone_security"
        ),
    }
    env["ir.model.data"].sudo()._update_xmlids(
        [
            {"xml_id": xml_id, "record": record, "noupdate": True}
            for xml_id, record in aliases.items()
        ],
        update=False,
    )

