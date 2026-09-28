
# -*- coding: utf-8 -*-
"""Shared FleetOne Purchase authorization and internal capability tokens."""

from odoo import models, _
from odoo.exceptions import AccessError


_PURCHASE_INTERNAL_WRITE_TOKEN = object()
_PURCHASE_RECEIPT_TOKEN = object()
_PURCHASE_MOVE_EVIDENCE_TOKEN = object()
_PURCHASE_SHORT_CLOSE_TOKEN = object()


def require_purchase_viewer(env):
    if not env.user.has_group("fleetone_purchase.group_fleetone_purchase_viewer"):
        raise AccessError(_("FleetOne Purchase Viewer access is required."))


def require_purchase_user(env):
    if not env.user.has_group("fleetone_purchase.group_fleetone_purchase_user"):
        raise AccessError(_("FleetOne Purchase User access is required."))


def require_purchase_manager(env):
    if not env.user.has_group("fleetone_purchase.group_fleetone_purchase_manager"):
        raise AccessError(_("FleetOne Purchase Manager access is required."))


def require_company_access(env, company):
    if company and company not in env.user.company_ids:
        raise AccessError(_("The document company is not one of your allowed companies."))
    return True


class FleetOnePurchaseAccessMixin(models.AbstractModel):
    _name = "fleetone.purchase.access.mixin"
    _description = "FleetOne Purchase Access Mixin"

    def _require_fleetone_purchase_viewer(self):
        require_purchase_viewer(self.env)

    def _require_fleetone_purchase_user(self):
        require_purchase_user(self.env)

    def _require_fleetone_purchase_manager(self):
        require_purchase_manager(self.env)

    def _require_record_company_access(self, company):
        return require_company_access(self.env, company)

