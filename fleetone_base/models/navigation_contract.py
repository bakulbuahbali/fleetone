# -*- coding: utf-8 -*-
"""Deterministic whole-stack FleetOne navigation reconciliation.

The reconciler is intentionally idempotent and cycle-safe.

Important invariant:
- the nine canonical domain roots are the actual top-level Odoo Home Menu applications.
- the former menu_fleetone_root is legacy/technical only and is inactive.
- domain-owned menus are reparented directly to their canonical Home Menu root.
- canonical roots and legacy containers are NEVER treated as movable domain rows.
"""

import logging

from odoo import api, models


_logger = logging.getLogger(__name__)


DOMAIN_ORDER = (
    ("master", "FleetOne Master"),
    ("maintenance", "Repair & Maintenance"),
    ("fluid", "Tire & Fluid"),
    ("operations", "Fleet Operations"),
    ("cost", "Cost & Expense"),
    ("compliance", "Compliance & Insurance"),
    ("tools", "Tools & Inventory"),
    ("analytics", "Fleet Analytics"),
    ("admin", "Administration & Integration"),
)

MODULE_DOMAIN = {
    "fleetone_base": "master",
    "fleetone_security": "master",
    "fleetone_vendor": "master",
    "fleetone_cost": "cost",
    "fleetone_vehicle": "master",
    "fleetone_component": "master",
    "fleetone_driver": "master",
    "fleetone_license_cert": "compliance",
    "fleetone_license": "compliance",
    "fleetone_documents": "master",
    "fleetone_tracker": "master",
    "fleetone_meter": "master",
    "fleetone_inventory": "tools",
    "fleetone_fluid": "fluid",
    "fleetone_fuel": "fluid",
    "fleetone_transfer": "tools",
    "fleetone_supplies": "tools",
    "fleetone_purchase": "cost",
    "fleetone_tire": "fluid",
    "fleetone_pm": "maintenance",
    "fleetone_tickler": "maintenance",
    "fleetone_repair": "maintenance",
    "fleetone_workshop": "maintenance",
    "fleetone_maintenance_history": "maintenance",
    "fleetone_recall": "maintenance",
    "fleetone_assignment": "operations",
    "fleetone_trip": "operations",
    "fleetone_payroll_time": "cost",
    "fleetone_violation": "compliance",
    "fleetone_tool_inventory": "tools",
    "fleetone_tool": "tools",
    "fleetone_contract": "compliance",
    "fleetone_insurance": "compliance",
    "fleetone_compliance": "compliance",
    "fleetone_alerts": "analytics",
    "fleetone_reporting": "analytics",
    "fleetone_dashboard": "analytics",
    "fleetone_integration": "admin",
    "fleetone_mobile": "admin",
    "fleetone_ai_predictive": "analytics",
}


# `fleetone_base` owns a few cross-cutting technical menus whose business
# domain is not identical to the addon/module ownership. These explicit
# XMLID overrides prevent the base addon from incorrectly placing all of
# its menus under FleetOne Master.
MENU_DOMAIN_OVERRIDES = {
    "fleetone_base.menu_fleetone_tools": "tools",
    "fleetone_base.fleetone_menu_global_wizard": "admin",
    "fleetone_base.menu_fleetone_audit_log": "admin",
    "fleetone_base.menu_fleetone_settings": "admin",
}


class FleetOneNavigationContract(models.AbstractModel):
    _name = "fleetone.navigation.contract"
    _description = "FleetOne Whole-Stack Navigation Contract"

    @api.model
    def reconcile(self):
        imd = self.env["ir.model.data"].sudo()
        menus = self.env["ir.ui.menu"].sudo()

        # ------------------------------------------------------------------
        # 1. Resolve the nine canonical Home Menu application roots.
        #
        # IMPORTANT: FleetOne is NOT a single Home Menu application. The
        # nine business domains themselves are the Home Menu applications.
        # This is the enterprise navigation contract used by FleetOne and
        # mirrors the ClinicOne pattern: the Odoo app launcher exposes the
        # business domains, not one technical FleetOne wrapper.
        # ------------------------------------------------------------------
        roots = {}
        for key, _label in DOMAIN_ORDER:
            xmlid = "fleetone_base.menu_fleetone_domain_%s" % key
            menu = self.env.ref(xmlid, raise_if_not_found=False)
            if not menu:
                raise RuntimeError(
                    "Missing canonical FleetOne Home Menu root: %s" % xmlid
                )
            roots[key] = menu

        root_ids = {menu.id for menu in roots.values()}

        # ------------------------------------------------------------------
        # 2. Resolve the former single FleetOne wrapper. It is retained only
        #    as a backward-compatible XMLID so old addon menu records can be
        #    discovered and moved. It MUST NOT remain an active Home Menu.
        # ------------------------------------------------------------------
        legacy_root = self.env.ref(
            "fleetone_base.menu_fleetone_root",
            raise_if_not_found=False,
        )
        legacy_root_id = legacy_root.id if legacy_root else False

        # ------------------------------------------------------------------
        # 3. Legacy containers must not participate in generic reparenting.
        # ------------------------------------------------------------------
        legacy_ids = set()
        for xmlid in (
            "fleetone_base.menu_fleetone_configuration",
            "fleetone_base.menu_fleetone_master_data",
        ):
            menu = self.env.ref(xmlid, raise_if_not_found=False)
            if menu:
                legacy_ids.add(menu.id)

        protected_ids = root_ids | legacy_ids
        if legacy_root_id:
            protected_ids.add(legacy_root_id)

        # ------------------------------------------------------------------
        # 4. Reparent all already-installed FleetOne addon menus directly to
        #    their deterministic Home Menu domain. This is the key point:
        #    only fleetone_base needs to be upgraded to reconcile menus that
        #    already exist in the database; individual addon upgrades are not
        #    required merely to obtain the new navigation hierarchy.
        # ------------------------------------------------------------------
        rows = imd.search([
            ("model", "=", "ir.ui.menu"),
            ("module", "in", list(MODULE_DOMAIN)),
        ])

        touched = 0
        for row in rows:
            menu = menus.browse(row.res_id).exists()
            if not menu or menu.id in protected_ids:
                continue

            fqxmlid = "%s.%s" % (row.module, row.name)
            domain_key = MENU_DOMAIN_OVERRIDES.get(
                fqxmlid, MODULE_DOMAIN[row.module]
            )
            target = roots[domain_key]

            # Defensive cycle guard. Canonical roots are top-level, so any
            # existing descendant relationship must be broken before target
            # assignment. This also repairs menus left below the old root.
            ancestor = target
            cycle = False
            while ancestor:
                if ancestor == menu:
                    cycle = True
                    break
                ancestor = ancestor.parent_id

            if cycle:
                menu.parent_id = False

            if menu.parent_id != target:
                menu.parent_id = target.id
                touched += 1

        # ------------------------------------------------------------------
        # 5. The former FleetOne wrapper and old Configuration/Master Data
        #    containers are obsolete navigation structures. Deactivate and
        #    detach them after their real addon children have been moved.
        # ------------------------------------------------------------------
        legacy_deactivated = 0
        obsolete_ids = set(legacy_ids)
        if legacy_root_id:
            obsolete_ids.add(legacy_root_id)

        for menu_id in obsolete_ids:
            menu = menus.browse(menu_id).exists()
            if not menu:
                continue
            if menu.active or menu.parent_id:
                menu.write({
                    "active": False,
                    "parent_id": False,
                })
                legacy_deactivated += 1

        # ------------------------------------------------------------------
        # 6. Final whole-stack navigation invariant.
        # ------------------------------------------------------------------
        if legacy_root and (legacy_root.active or legacy_root.parent_id):
            raise RuntimeError(
                "Navigation contract violation: legacy FleetOne wrapper "
                "must be inactive and top-level detached"
            )

        for key, menu in roots.items():
            if menu.parent_id:
                raise RuntimeError(
                    "Navigation contract violation: canonical Home Menu "
                    "root %s must be top-level" % key
                )
            if not menu.active:
                raise RuntimeError(
                    "Navigation contract violation: canonical Home Menu "
                    "root %s must be active" % key
                )

        result = {
            "home_menu_roots": len(roots),
            "menus_reparented": touched,
            "legacy_containers_deactivated": legacy_deactivated,
        }
        _logger.info(
            "FleetOne Home Menu runtime reconciliation completed: %s",
            result,
        )
        return result
