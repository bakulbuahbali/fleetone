# -*- coding: utf-8 -*-
"""Odoo Product bridge for FleetOne Part profiles.

``product.product`` stays the canonical stock product.  The guard below only
protects identity attributes that FleetOne has already committed to inventory
history; normal product description/barcode/commercial maintenance remains
owned by Odoo Product.
"""

from odoo import fields, models, _
from odoo.exceptions import AccessError


class ProductProduct(models.Model):
    _inherit = "product.product"

    fleetone_part_profile_ids = fields.One2many(
        "fleetone.part", "product_id", string="FleetOne Part Profiles"
    )
    fleetone_part_profile_count = fields.Integer(
        compute="_compute_fleetone_part_profile_count"
    )

    def _compute_fleetone_part_profile_count(self):
        for rec in self:
            rec.fleetone_part_profile_count = len(rec.fleetone_part_profile_ids)

    def write(self, vals):
        """Prevent an Odoo Product edit from bypassing FleetOne Part identity.

        A related ``fleetone.part.code`` writes through to ``default_code``.
        Once a Part is activated or has inventory evidence, allowing Product to
        change that identity would bypass the Part model's lifecycle guard.
        """
        protected_identity = {"default_code", "company_id", "is_storable"}
        archives_product = vals.get("active") is False
        if protected_identity.intersection(vals) or archives_product:
            Transaction = self.env["fleetone.inventory.transaction"]
            for product in self:
                profiles = product.fleetone_part_profile_ids
                if not profiles:
                    continue
                if archives_product:
                    non_obsolete = profiles.filtered(lambda part: part.state != "obsolete")
                    has_stock = any(
                        abs(profile.quantity_on_hand) > 0.000001
                        for part in profiles
                        for profile in part.inventory_master_ids
                    )
                    if non_obsolete or has_stock:
                        raise AccessError(
                            _(
                                "An Odoo Product used by FleetOne Inventory cannot be archived until all "
                                "FleetOne Part profiles are Obsolete and location stock is zero."
                            )
                        )
                for part in profiles:
                    has_evidence = bool(
                        part.state != "draft"
                        or part.inventory_master_ids
                        or Transaction.search_count([("part_id", "=", part.id)], limit=1)
                    )
                    if has_evidence and protected_identity.intersection(vals):
                        raise AccessError(
                            _(
                                "Product Internal Reference, Company and Track Inventory are locked "
                                "after the FleetOne Part is activated or inventory evidence exists."
                            )
                        )
        return super().write(vals)

    def action_view_fleetone_part_profiles(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("FleetOne Part Profiles"),
            "res_model": "fleetone.part",
            "view_mode": "list,form",
            "domain": [("product_id", "=", self.id)],
            "context": {"default_product_id": self.id},
        }

