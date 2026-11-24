# -*- coding: utf-8 -*-
"""Backend authorization guards for FleetOne Security.

UI visibility is convenience only. Every security-sensitive mutation in this
file is protected again on the server side so RPC/API calls cannot bypass the
intended role matrix.
"""

from odoo import api, models, _
from odoo.exceptions import AccessError


class FleetOneSecurityRoleLineGuard(models.Model):
    _inherit = "fleetone.security.role.line"

    @api.model_create_multi
    def create(self, vals_list):
        self.env.user._fleetone_require_security_manager()
        return super().create(vals_list)

    def write(self, vals):
        self.env.user._fleetone_require_security_manager()
        return super().write(vals)

    def unlink(self):
        self.env.user._fleetone_require_security_admin()
        return super().unlink()


class FleetOneSecurityAccessReviewLineGuard(models.Model):
    _inherit = "fleetone.security.access.review.line"

    @api.model_create_multi
    def create(self, vals_list):
        # Internal snapshot generation deliberately uses sudo(). Ordinary direct
        # creation still requires FleetOne Security Manager.
        if not self.env.is_superuser():
            self.env.user._fleetone_require_security_manager()
        return super().create(vals_list)

    def write(self, vals):
        if not self.env.is_superuser():
            self.env.user._fleetone_require_security_manager()
        return super().write(vals)

    def unlink(self):
        self.env.user._fleetone_require_security_admin()
        return super().unlink()


class FleetOneSecurityAuditLogGuard(models.Model):
    _inherit = "fleetone.security.audit.log"

    @api.model_create_multi
    def create(self, vals_list):
        if not self.env.is_superuser():
            raise AccessError(
                _("Security audit logs can only be created through the FleetOne audit service.")
            )
        return super().create(vals_list)

    def write(self, vals):
        if not (self.env.is_superuser() and self.env.context.get("fleetone_security_audit_maintenance")):
            raise AccessError(_("FleetOne security audit logs are immutable."))
        return super().write(vals)

    def unlink(self):
        if not (self.env.is_superuser() and self.env.context.get("fleetone_security_audit_maintenance")):
            raise AccessError(_("FleetOne security audit logs are immutable."))
        return super().unlink()


class ResUsersFleetOneSecurityGuard(models.Model):
    _inherit = "res.users"

    def write(self, vals):
        sensitive = {
            "group_ids",
            "fleetone_security_level",
            "fleetone_enforce_2fa",
            "fleetone_force_password_reset",
            "fleetone_last_access_review_date",
            "fleetone_last_access_review_state",
            "fleetone_is_locked",
            "fleetone_lock_reason",
            "fleetone_lock_until",
            "fleetone_login_failure_count",
            "fleetone_last_login_failure",
        }
        if sensitive.intersection(vals) and not self.env.is_superuser():
            self.env.user._fleetone_require_security_manager()
        return super().write(vals)

    def action_fleetone_lock_account(self, reason=None, lock_until=None):
        self.env.user._fleetone_require_security_manager()
        return super().action_fleetone_lock_account(reason=reason, lock_until=lock_until)

    def action_fleetone_unlock_account(self):
        self.env.user._fleetone_require_security_manager()
        return super().action_fleetone_unlock_account()

    def action_mark_access_review_ok(self):
        self.env.user._fleetone_require_security_manager()
        return super().action_mark_access_review_ok()


class ResCompanyFleetOneSecurityGuard(models.Model):
    _inherit = "res.company"

    def write(self, vals):
        # Cost/vehicle configuration has its own owner roles; this guard owns
        # only fields declared by the Security extension.
        from .res_company_inherit import ResCompany
        security_fields = {name for name in vars(ResCompany) if name.startswith("fleetone_")}
        sensitive = security_fields.intersection(vals)
        if sensitive and not self.env.is_superuser():
            self.env.user._fleetone_require_security_admin()
        return super().write(vals)

    def action_fleetone_enable_lockdown(self, reason=None, until=None):
        self.env.user._fleetone_require_security_admin()
        return super().action_fleetone_enable_lockdown(reason=reason, until=until)

    def action_fleetone_disable_lockdown(self):
        self.env.user._fleetone_require_security_admin()
        return super().action_fleetone_disable_lockdown()

    def action_fleetone_mark_policy_reviewed(self, next_review_date=False):
        self.env.user._fleetone_require_security_admin()
        return super().action_fleetone_mark_policy_reviewed(next_review_date=next_review_date)


class ResPartnerFleetOneSecurityGuard(models.Model):
    _inherit = "res.partner"

    def write(self, vals):
        sensitive = {name for name in vals if name.startswith("fleetone_")}
        if sensitive and not self.env.is_superuser():
            self.env.user._fleetone_require_security_manager()
        return super().write(vals)

    def _fleetone_guard_partner_action(self):
        self.env.user._fleetone_require_security_manager()
        return True

    def action_fleetone_mark_kyc_not_required(self):
        self._fleetone_guard_partner_action()
        return super().action_fleetone_mark_kyc_not_required()

    def action_fleetone_mark_kyc_pending(self):
        self._fleetone_guard_partner_action()
        return super().action_fleetone_mark_kyc_pending()

    def action_fleetone_mark_kyc_verified(self, next_review_date=False):
        self._fleetone_guard_partner_action()
        return super().action_fleetone_mark_kyc_verified(next_review_date=next_review_date)

    def action_fleetone_mark_kyc_rejected(self):
        self._fleetone_guard_partner_action()
        return super().action_fleetone_mark_kyc_rejected()

    def action_fleetone_allow_portal(self):
        self._fleetone_guard_partner_action()
        return super().action_fleetone_allow_portal()

    def action_fleetone_disallow_portal(self):
        self._fleetone_guard_partner_action()
        return super().action_fleetone_disallow_portal()

    def action_fleetone_require_portal(self):
        self._fleetone_guard_partner_action()
        return super().action_fleetone_require_portal()

    def action_fleetone_unrequire_portal(self):
        self._fleetone_guard_partner_action()
        return super().action_fleetone_unrequire_portal()


class FleetVehicleFleetOneSecurityGuard(models.Model):
    _inherit = "fleet.vehicle"

    def write(self, vals):
        sensitive = {
            "fleetone_security_zone",
            "fleetone_sensitive_asset",
            "fleetone_requires_clearance",
            "fleetone_allowed_role_ids",
            "fleetone_allowed_group_ids",
            "fleetone_security_notes",
        }
        if sensitive.intersection(vals) and not self.env.is_superuser():
            self.env.user._fleetone_require_security_manager()
        return super().write(vals)

