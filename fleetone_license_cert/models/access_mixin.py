# -*- coding: utf-8 -*-
"""Backend authorization helpers for License & Certification workflows.

The private object token is intentionally not serializable through RPC.  Business
state changes must pass through real model actions instead of trusting a boolean
context flag supplied by a client.
"""

from odoo import _, models
from odoo.exceptions import AccessError


_LIFECYCLE_CONTEXT_KEY = "_fleetone_license_cert_lifecycle_token"
_LIFECYCLE_TOKEN = object()


class FleetOneLicenseCertAccessMixin(models.AbstractModel):
    _name = "fleetone.license.cert.access.mixin"
    _description = "FleetOne License / Certification Access Helper"

    def _lc_is_officer(self):
        return self.env.user.has_group("fleetone_license_cert.group_license_cert_officer")

    def _lc_is_manager(self):
        return self.env.user.has_group("fleetone_license_cert.group_license_cert_manager")

    def _lc_require_officer(self):
        if not (self._lc_is_officer() or self._lc_is_manager() or self.env.is_superuser()):
            raise AccessError(_("Only a FleetOne License/Certification Officer or Manager may perform this operation."))
        return True

    def _lc_require_manager(self):
        if not (self._lc_is_manager() or self.env.is_superuser()):
            raise AccessError(_("Only a FleetOne License/Certification Manager may perform this operation."))
        return True

    def _lc_has_internal_lifecycle_token(self):
        return self.env.context.get(_LIFECYCLE_CONTEXT_KEY) is _LIFECYCLE_TOKEN

    def _lc_internal(self):
        """Return this recordset with the module-private lifecycle capability."""
        return self.with_context(**{_LIFECYCLE_CONTEXT_KEY: _LIFECYCLE_TOKEN})

