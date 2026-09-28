

# -*- coding: utf-8 -*-
"""Deterministic reconciliation of historical FleetOne Demo navigation."""
from odoo import api, models


class FleetOneDemoNavigationReconciler(models.AbstractModel):
    _name = "fleetone.demo.navigation.reconciler"
    _description = "FleetOne Demo Deterministic Navigation Reconciliation"

    CANONICAL = {
        "fleetone_demo.menu_fleetone_demo": {
            "parent": "fleetone_base.menu_fleetone_domain_admin",
            "action": "fleetone_demo.action_demo_datasets",
            "sequence": 50,
        },
        "fleetone_demo.menu_fleetone_demo_datasets": {
            "parent": "fleetone_demo.menu_fleetone_demo",
            "action": "fleetone_demo.action_demo_datasets",
            "sequence": 10,
        },
        "fleetone_demo.menu_fleetone_demo_control_center": {
            "parent": "fleetone_demo.menu_fleetone_demo",
            "action": "fleetone_demo.action_demo_datasets",
            "sequence": 20,
        },
        "fleetone_demo.menu_fleetone_demo_journeys": {
            "parent": "fleetone_demo.menu_fleetone_demo",
            "action": "fleetone_demo.action_demo_journeys",
            "sequence": 25,
        },
        "fleetone_demo.menu_fleetone_demo_source_compatibility": {
            "parent": "fleetone_demo.menu_fleetone_demo",
            "action": "fleetone_demo.action_demo_datasets",
            "sequence": 30,
        },
        "fleetone_demo.menu_fleetone_demo_generation": {
            "parent": "fleetone_demo.menu_fleetone_demo",
            "action": "fleetone_demo.action_demo_datasets",
            "sequence": 40,
        },
        "fleetone_demo.menu_fleetone_demo_validation": {
            "parent": "fleetone_demo.menu_fleetone_demo",
            "action": "fleetone_demo.action_demo_validation",
            "sequence": 50,
        },
        "fleetone_demo.menu_fleetone_demo_reset_preview": {
            "parent": "fleetone_demo.menu_fleetone_demo",
            "action": "fleetone_demo.action_demo_datasets",
            "sequence": 60,
        },
        "fleetone_demo.menu_fleetone_demo_reset_rebuild": {
            "parent": "fleetone_demo.menu_fleetone_demo",
            "action": "fleetone_demo.action_demo_datasets",
            "sequence": 70,
        },
        "fleetone_demo.menu_fleetone_demo_readiness": {
            "parent": "fleetone_demo.menu_fleetone_demo",
            "action": "fleetone_demo.action_demo_validation",
            "sequence": 80,
        },
    }

    LEGACY = (
        "fleetone_demo.menu_fleet_demo_entry",
        "fleetone_demo.menu_fleet_demo_datasets",
    )

    @api.model
    def _ref(self, xmlid):
        return self.env.ref(xmlid, raise_if_not_found=False)

    @api.model
    def reconcile(self):
        """Reassert only stable XMLID navigation; never search by name/sequence."""
        for xmlid, spec in self.CANONICAL.items():
            menu = self._ref(xmlid)
            if not menu:
                raise RuntimeError("Missing canonical FleetOne Demo menu: %s" % xmlid)
            parent = self._ref(spec["parent"])
            if not parent:
                raise RuntimeError("Missing canonical menu parent for %s" % xmlid)
            action = self._ref(spec["action"]) if spec.get("action") else False
            if spec.get("action") and not action:
                raise RuntimeError("Missing canonical menu action for %s" % xmlid)
            # Odoo 19 ``ir.ui.menu.action`` is a fields.Reference.  Its ORM
            # contract accepts an action record (or a ``model,id`` reference),
            # never a bare integer database id.  Passing ``action.id`` raises
            # ``ValueError: Wrong value for ir.ui.menu.action`` at module load.
            menu.sudo().write({
                "active": True,
                "parent_id": parent.id,
                "action": action if action else False,
                "sequence": spec["sequence"],
            })

        retired = 0
        for xmlid in self.LEGACY:
            menu = self._ref(xmlid)
            if menu and menu.active:
                menu.sudo().write({"active": False, "parent_id": False, "action": False})
                retired += 1
        return {
            "canonical_menus": len(self.CANONICAL),
            "legacy_menus_retired": retired,
            "reconciliation": "deterministic",
        }


