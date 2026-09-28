# -*- coding: utf-8 -*-
"""Enterprise authorization layered over the preserved Permit Type contract."""

from odoo import _, api, models
from odoo.exceptions import UserError


class FleetonePermitTypeEnterprise(models.Model):
    _inherit = "fleetone.permit.type"

    def _require_vehicle_license_manager(self):
        if not (
            self.env.is_superuser()
            or self.env.user.has_group("fleetone_license.group_vehicle_license_manager")
        ):
            from odoo.exceptions import AccessError
            raise AccessError(_("Only a FleetOne Vehicle License Manager may maintain Permit Types."))
        return True

    @api.model_create_multi
    def create(self, vals_list):
        self._require_vehicle_license_manager()
        return super().create(vals_list)

    def write(self, vals):
        self._require_vehicle_license_manager()
        return super().write(vals)

    def unlink(self):
        self._require_vehicle_license_manager()
        if any(record.total_document_count for record in self):
            raise UserError(
                _("Permit Types already used by operational records cannot be deleted. Archive them instead.")
            )
        return super().unlink()

