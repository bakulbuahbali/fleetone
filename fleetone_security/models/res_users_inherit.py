
# -*- coding: utf-8 -*-
# Copyright (C) FleetOne
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl-3.0.en.html)

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError
import json
import logging

_logger = logging.getLogger(__name__)


class ResUsers(models.Model):
    """
    Extension untuk res.users khusus fitur security FleetOne.

    Fitur utama:
    - Flag enforcement 2FA & force password reset.
    - Informasi lock account (manual / oleh admin).
    - Info last access review.
    - Audit log perubahan sensitif (groups, active, company, flag security).

    Tidak mengubah mekanisme login Odoo, sehingga aman.
    """

    _inherit = "res.users"

    # ---------------------------------------------------------
    # FIELDS: SECURITY FLAGS
    # ---------------------------------------------------------
    fleetone_security_level = fields.Selection(
        [
            ("system", "System / Technical"),
            ("admin", "Administrator"),
            ("manager", "Manager"),
            ("user", "Internal User"),
            ("portal", "Portal User"),
        ],
        string="FleetOne Security Level",
        default="user",
        help=(
            "Klasifikasi umum level security user ini di konteks FleetOne.\n"
            "Tidak mempengaruhi akses secara langsung, tapi berguna untuk review & reporting."
        ),
    )

    fleetone_enforce_2fa = fields.Boolean(
        string="Enforce 2FA (Policy)",
        help=(
            "Jika aktif, user ini diwajibkan untuk mengaktifkan two-factor authentication "
            "sesuai kebijakan perusahaan (jika 2FA tersedia/diaktifkan pada instance)."
        ),
    )

    fleetone_force_password_reset = fields.Boolean(
        string="Force Password Reset (Policy)",
        help=(
            "Jika aktif, user ini diharapkan mengganti password pada login berikutnya. "
            "Implementasi detil dapat diintegrasikan kemudian via custom auth logic."
        ),
    )

    fleetone_last_access_review_date = fields.Date(
        string="Last Access Review Date",
        help="Tanggal terakhir akses user ini direview secara formal.",
    )

    fleetone_last_access_review_state = fields.Selection(
        [
            ("ok", "Reviewed - OK"),
            ("pending", "Pending Review"),
            ("expired", "Review Expired"),
        ],
        string="Last Access Review Status",
        default="pending",
        help="Status hasil review akses terakhir untuk user ini.",
    )

    # ---------------------------------------------------------
    # FIELDS: ACCOUNT LOCK & LOGIN FAILURE INFO
    # ---------------------------------------------------------
    fleetone_is_locked = fields.Boolean(
        string="Administrative Lock Flag",
        help="Jika aktif, akun ini ditandai terkunci oleh admin atau sistem FleetOne.",
    )

    fleetone_lock_reason = fields.Char(
        string="Lock Reason",
        help="Alasan singkat kenapa akun ini dikunci.",
    )

    fleetone_lock_until = fields.Datetime(
        string="Lock Until",
        help=(
            "Opsional: waktu sampai kapan akun ini dikunci. "
            "Tidak ada enforcement otomatis di sini; enforcement dapat ditambahkan "
            "melalui custom auth logic jika diperlukan."
        ),
    )

    fleetone_login_failure_count = fields.Integer(
        string="Login Failure Count",
        default=0,
        help=(
            "Jumlah percobaan login gagal yang tercatat (untuk tujuan monitoring). "
            "Tidak ada enforcement otomatis di sini."
        ),
    )

    fleetone_last_login_failure = fields.Datetime(
        string="Last Login Failure",
        help="Timestamp percobaan login gagal terakhir (jika dicatat).",
    )


    # FleetOne role assignment is stored on the same relation table as
    # fleetone.security.role.user_ids. This reverse field makes the mapping
    # visible on the standard Odoo user form without duplicating data.
    fleetone_security_role_ids = fields.Many2many(
        "fleetone.security.role",
        "fleetone_role_user_rel",
        "user_id",
        "role_id",
        string="FleetOne Security Roles",
        readonly=True,
    )
    fleetone_security_role_count = fields.Integer(
        string="FleetOne Roles",
        compute="_compute_fleetone_security_role_count",
    )

    @api.depends("fleetone_security_role_ids")
    def _compute_fleetone_security_role_count(self):
        for user in self:
            user.fleetone_security_role_count = len(user.fleetone_security_role_ids)

    def _fleetone_is_security_manager(self):
        """Return True when the current environment user may manage FleetOne security."""
        self.ensure_one()
        return bool(
            self.env.is_superuser()
            or self.has_group("base.group_system")
            or self.has_group("fleetone_security.group_fleetone_security_admin")
            or self.has_group("fleetone_security.group_fleetone_security_manager")
        )

    def _fleetone_is_security_admin(self):
        """Security Admin is stronger than Manager but does not imply Odoo Settings Admin."""
        self.ensure_one()
        return bool(
            self.env.is_superuser()
            or self.has_group("base.group_system")
            or self.has_group("fleetone_security.group_fleetone_security_admin")
        )

    def _fleetone_require_security_manager(self):
        self.ensure_one()
        if not self._fleetone_is_security_manager():
            raise AccessError(_("FleetOne Security Manager access is required for this operation."))
        return True

    def _fleetone_require_security_admin(self):
        self.ensure_one()
        if not self._fleetone_is_security_admin():
            raise AccessError(_("FleetOne Security Administrator access is required for this operation."))
        return True

    def action_view_fleetone_security_roles(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("FleetOne Security Roles"),
            "res_model": "fleetone.security.role",
            "view_mode": "list,form",
            "domain": [("user_ids", "in", self.id)],
            "context": {"create": False},
        }

    # ---------------------------------------------------------
    # HELPER: SECURITY AUDIT LOGGER
    # ---------------------------------------------------------
    def _log_security_change(self, name, event_type="config_change", severity="info",
                             summary=None, details=None, old_values=None, new_values=None, extra_data=None):
        """
        Helper internal untuk mengirim log ke fleetone.security.audit.log.
        Tidak raise error fatal jika model log gagal, supaya perubahan user tetap berjalan.
        """
        try:
            AuditLog = self.env["fleetone.security.audit.log"]
        except Exception:
            _logger.error("fleetone.security.audit.log model not available for logging.")
            return

        for user in self:
            try:
                AuditLog.create_log(
                    name=name,
                    event_type=event_type,
                    severity=severity,
                    actor=self.env.user,
                    target=user,
                    summary=summary,
                    details=details,
                    old_values=old_values,
                    new_values=new_values,
                    extra_data=extra_data,
                    company=user.company_id,
                )
            except Exception as e:
                _logger.error("Failed to write FleetOne security log for user %s: %s", user.id, e)

    # ---------------------------------------------------------
    # OVERRIDE WRITE: AUDIT PERUBAHAN SENSITIF
    # ---------------------------------------------------------
    def write(self, vals):
        """
        Extend write() untuk mencatat perubahan sensitif:

        - group_ids
        - active
        - company_id / company_ids
        - share (internal vs portal)
        - fleetone_* security flags

        Tidak mengubah behaviour core, hanya menambahkan audit logging.
        """
        # Tentukan apakah perlu audit
        fields_of_interest = {
            "group_ids",
            "active",
            "company_id",
            "company_ids",
            "share",
            "fleetone_security_level",
            "fleetone_enforce_2fa",
            "fleetone_force_password_reset",
            "fleetone_is_locked",
            "fleetone_lock_reason",
            "fleetone_lock_until",
        }

        need_audit = any(f in vals for f in fields_of_interest)
        old_state = {}

        if need_audit:
            # Kumpulkan snapshot lama per user
            for user in self:
                old_state[user.id] = {
                    "active": user.active,
                    "company_id": user.company_id.id if user.company_id else False,
                    "company_ids": user.company_ids.ids,
                    "share": user.share,
                    "groups": user.group_ids.ids,
                    "fleetone_security_level": user.fleetone_security_level,
                    "fleetone_enforce_2fa": user.fleetone_enforce_2fa,
                    "fleetone_force_password_reset": user.fleetone_force_password_reset,
                    "fleetone_is_locked": user.fleetone_is_locked,
                    "fleetone_lock_reason": user.fleetone_lock_reason,
                    "fleetone_lock_until": str(user.fleetone_lock_until) if user.fleetone_lock_until else False,
                }

        res = super(ResUsers, self).write(vals)

        if need_audit:
            # Setelah write, bandingkan dengan nilai baru
            for user in self:
                old_vals = old_state.get(user.id, {})
                new_vals = {
                    "active": user.active,
                    "company_id": user.company_id.id if user.company_id else False,
                    "company_ids": user.company_ids.ids,
                    "share": user.share,
                    "groups": user.group_ids.ids,
                    "fleetone_security_level": user.fleetone_security_level,
                    "fleetone_enforce_2fa": user.fleetone_enforce_2fa,
                    "fleetone_force_password_reset": user.fleetone_force_password_reset,
                    "fleetone_is_locked": user.fleetone_is_locked,
                    "fleetone_lock_reason": user.fleetone_lock_reason,
                    "fleetone_lock_until": str(user.fleetone_lock_until) if user.fleetone_lock_until else False,
                }

                # Tentukan ringkasan perubahan
                changed_keys = [k for k in old_vals if old_vals.get(k) != new_vals.get(k)]
                if not changed_keys:
                    continue

                # Beda severity bila yang berubah adalah groups atau lock
                if "groups" in changed_keys or "fleetone_is_locked" in changed_keys:
                    severity = "high"
                    event_type = "access_assignment"
                else:
                    severity = "medium"
                    event_type = "config_change"

                summary = _("Security-relevant fields changed: %s") % ", ".join(changed_keys)
                details = json.dumps(
                    {"before": old_vals, "after": new_vals},
                    ensure_ascii=False,
                    default=str,
                )

                self._log_security_change(
                    name=_("User security fields updated"),
                    event_type=event_type,
                    severity=severity,
                    summary=summary,
                    details=details,
                    old_values=old_vals,
                    new_values=new_vals,
                    extra_data={"changed_fields": changed_keys},
                )

        return res

    # ---------------------------------------------------------
    # ACTIONS: LOCK / UNLOCK
    # ---------------------------------------------------------
    def action_fleetone_lock_account(self, reason=None, lock_until=None):
        """
        Lock akun user secara manual (untuk admin/security officer FleetOne).

        - Hanya bisa mem-lock user lain, kecuali admin super.
        - Tidak mengubah mekanisme login secara otomatis, namun informasi
          ini dapat dipakai oleh custom auth / proses review.
        """
        current_user = self.env.user
        for user in self:
            if user == current_user and not current_user._is_superuser():
                raise UserError(_("You cannot lock your own account."))

            vals = {
                "fleetone_is_locked": True,
                "fleetone_lock_reason": reason or _("Locked by administrator."),
                "fleetone_lock_until": lock_until or False,
            }
            user.write(vals)

            self._log_security_change(
                name=_("User account locked"),
                event_type="access_assignment",
                severity="high",
                summary=_("Account for user %s has been locked.") % user.display_name,
                details=json.dumps(
                    {
                        "reason": vals["fleetone_lock_reason"],
                        "lock_until": str(vals["fleetone_lock_until"])
                        if vals["fleetone_lock_until"]
                        else False,
                    },
                    ensure_ascii=False,
                    default=str,
                ),
                new_values=vals,
            )
        return True

    def action_fleetone_unlock_account(self):
        """
        Unlock akun user yang sebelumnya dikunci.

        Menghapus flag lock dan reason, namun tidak menyentuh field lain.
        """
        for user in self:
            if not user.fleetone_is_locked and not user.fleetone_lock_reason and not user.fleetone_lock_until:
                continue

            old_vals = {
                "fleetone_is_locked": user.fleetone_is_locked,
                "fleetone_lock_reason": user.fleetone_lock_reason,
                "fleetone_lock_until": str(user.fleetone_lock_until)
                if user.fleetone_lock_until
                else False,
            }

            user.write(
                {
                    "fleetone_is_locked": False,
                    "fleetone_lock_reason": False,
                    "fleetone_lock_until": False,
                }
            )

            self._log_security_change(
                name=_("User account unlocked"),
                event_type="access_assignment",
                severity="medium",
                summary=_("Account for user %s has been unlocked.") % user.display_name,
                old_values=old_vals,
                new_values={
                    "fleetone_is_locked": False,
                    "fleetone_lock_reason": False,
                    "fleetone_lock_until": False,
                },
            )
        return True

    # ---------------------------------------------------------
    # UTILS: ACCESS REVIEW
    # ---------------------------------------------------------
    def action_mark_access_review_ok(self):
        """
        Helper sederhana untuk menandai bahwa akses user ini sudah direview
        dan dianggap OK (misalnya dipanggil dari tombol di form user).
        """
        today = fields.Date.context_today(self)
        for user in self:
            user.write(
                {
                    "fleetone_last_access_review_date": today,
                    "fleetone_last_access_review_state": "ok",
                }
            )

            self._log_security_change(
                name=_("User access review marked as OK"),
                event_type="config_change",
                severity="info",
                summary=_("Access review marked OK for user %s.") % user.display_name,
                new_values={
                    "fleetone_last_access_review_date": str(today),
                    "fleetone_last_access_review_state": "ok",
                },
            )
        return True

