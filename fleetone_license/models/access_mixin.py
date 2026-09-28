# -*- coding: utf-8 -*-
"""Backend authorization helpers for FleetOne Unit License & Permit."""

from odoo import _, models
from odoo.exceptions import AccessError


_IDENTITY_CONTEXT_KEY = "_fleetone_vehicle_license_identity_token"
_IDENTITY_TOKEN = object()


class FleetOneVehicleLicenseAccessMixin(models.AbstractModel):
    _name = "fleetone.vehicle.license.access.mixin"
    _description = "FleetOne Vehicle License / Permit Access Helper"

    def _vl_is_officer(self):
        user = self.env.user
        return (
            user.has_group("fleetone_license.group_vehicle_license_officer")
            or user.has_group("fleetone_license.group_vehicle_license_manager")
        )

    def _vl_is_manager(self):
        return self.env.user.has_group("fleetone_license.group_vehicle_license_manager")

    def _vl_require_officer(self):
        if not (self.env.is_superuser() or self._vl_is_officer()):
            raise AccessError(
                _("Only a FleetOne Vehicle License Officer or Manager may perform this operation.")
            )
        return True

    def _vl_require_manager(self):
        if not (self.env.is_superuser() or self._vl_is_manager()):
            raise AccessError(
                _("Only a FleetOne Vehicle License Manager may perform this operation.")
            )
        return True

    def _vl_has_identity_token(self):
        return self.env.context.get(_IDENTITY_CONTEXT_KEY) is _IDENTITY_TOKEN

    def _vl_identity_internal(self):
        """Return this recordset with the module-private identity capability."""
        return self.with_context(**{_IDENTITY_CONTEXT_KEY: _IDENTITY_TOKEN})

