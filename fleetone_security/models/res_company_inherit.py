
# -*- coding: utf-8 -*-
# Copyright (C) FleetOne
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl-3.0.en.html)

from odoo import api, fields, models, _
from odoo.exceptions import UserError
import json
import logging

_logger = logging.getLogger(__name__)


class ResCompany(models.Model):
    """
    Extension res.company untuk konfigurasi Security FleetOne.

    Tujuan:
    - Menyimpan kebijakan security per company (2FA, password, session, IP, lockdown).
    - Menyimpan default role untuk user internal & portal.
    - Memberi entry point untuk audit & access review.

    Catatan:
    - Tidak menyentuh mekanisme login/otentikasi inti Odoo.
    - Tidak mereferensi model spesifik dari 39 addon FleetOne lainnya.
      Integrasi dengan modul lain cukup membaca field di sini.
    """

    _inherit = "res.company"

    # ---------------------------------------------------------
    # MASTER TOGGLE
    # ---------------------------------------------------------
    fleetone_security_policy_enabled = fields.Boolean(
        string="Enable FleetOne Security Policy",
        help=(
            "Jika aktif, company ini menggunakan konfigurasi kebijakan keamanan FleetOne. "
            "Modul-modul FleetOne dapat membaca flag ini untuk menyesuaikan behaviour mereka."
        ),
        default=True,
    )

    # ---------------------------------------------------------
    # PASSWORD & AUTH POLICY
    # ---------------------------------------------------------
    fleetone_password_min_length = fields.Integer(
        string="Password Min Length",
        default=10,
        help="Panjang minimum password yang direkomendasikan/persyaratan untuk user FleetOne.",
    )

    fleetone_password_require_mixed_case = fields.Boolean(
        string="Require Mixed Case",
        help="Jika aktif, password sebaiknya mengandung huruf besar dan huruf kecil.",
        default=True,
    )

    fleetone_password_require_number = fields.Boolean(
        string="Require Number",
        help="Jika aktif, password sebaiknya mengandung angka.",
        default=True,
    )

    fleetone_password_require_special = fields.Boolean(
        string="Require Special Character",
        help="Jika aktif, password sebaiknya mengandung karakter spesial (misalnya !@#$%).",
        default=False,
    )

    fleetone_password_expiration_days = fields.Integer(
        string="Password Expiration (days)",
        help="Opsional. Berapa hari sebelum password dianggap kadaluarsa (hanya rekomendasi / kebijakan).",
        default=0,
    )

    fleetone_enforce_2fa_globally = fields.Boolean(
        string="Enforce 2FA Globally",
        help=(
            "Jika aktif, seluruh user internal di company ini diharapkan mengaktifkan Two-Factor Authentication. "
            "Field per-user fleetone_enforce_2fa dapat digunakan untuk pengecualian/penajaman lebih lanjut."
        ),
        default=False,
    )

    # ---------------------------------------------------------
    # SESSION & LOGIN POLICY
    # ---------------------------------------------------------
    fleetone_session_timeout_minutes = fields.Integer(
        string="Session Timeout (minutes)",
        default=60,
        help=(
            "Durasi (dalam menit) yang direkomendasikan untuk session timeout. "
            "Nilai ini tidak langsung mengubah konfigurasi server Odoo, tetapi "
            "dapat dibaca oleh modul/customization lain."
        ),
    )

    fleetone_login_throttle_enabled = fields.Boolean(
        string="Enable Login Throttling",
        default=True,
        help="Jika aktif, kebijakan throttling login akan dipertimbangkan oleh modul/custom logic FleetOne.",
    )

    fleetone_login_throttle_threshold = fields.Integer(
        string="Login Failure Threshold",
        default=5,
        help="Batas jumlah percobaan login gagal sebelum tindakan throttling/lock diusulkan.",
    )

    fleetone_login_throttle_window_minutes = fields.Integer(
        string="Throttle Window (minutes)",
        default=15,
        help="Jangka waktu (menit) untuk menghitung threshold percobaan login gagal.",
    )

    fleetone_login_throttle_lock_minutes = fields.Integer(
        string="Suggested Lock Duration (minutes)",
        default=30,
        help="Durasi (menit) lock yang direkomendasikan setelah melewati threshold percobaan login gagal.",
    )

    # ---------------------------------------------------------
    # NETWORK / IP POLICY
    # ---------------------------------------------------------
    fleetone_allowed_ip_ranges = fields.Text(
        string="Allowed IP Ranges",
        help=(
            "Daftar IP/range yang diperbolehkan (format bebas, satu entri per baris). "
            "Hanya sebagai metadata/pedoman; enforcement memerlukan custom code tambahan."
        ),
    )

    fleetone_blocked_ip_ranges = fields.Text(
        string="Blocked IP Ranges",
        help="Daftar IP/range yang sebaiknya diblokir, satu entri per baris.",
    )

    # ---------------------------------------------------------
    # LOCKDOWN MODE
    # ---------------------------------------------------------
    fleetone_lockdown_mode = fields.Boolean(
        string="Lockdown Mode Enabled",
        help="Jika aktif, company ini sedang dalam mode lockdown (akses sangat dibatasi).",
        default=False,
    )

    fleetone_lockdown_reason = fields.Char(
        string="Lockdown Reason",
        help="Alasan singkat diaktifkannya Lockdown Mode.",
    )

    fleetone_lockdown_until = fields.Datetime(
        string="Lockdown Until",
        help="Opsional: waktu sampai kapan lockdown berlaku.",
    )

    # ---------------------------------------------------------
    # DEFAULT ROLES & CONTACT
    # ---------------------------------------------------------
    fleetone_default_internal_role_id = fields.Many2one(
        "fleetone.security.role",
        string="Default Internal Role",
        help=(
            "Role default yang disarankan untuk user internal baru di company ini. "
            "Tidak otomatis diterapkan, tetapi dapat digunakan oleh modul provisioning."
        ),
        ondelete="set null",
    )

    fleetone_default_portal_role_id = fields.Many2one(
        "fleetone.security.role",
        string="Default Portal Role",
        help=(
            "Role default yang disarankan untuk user portal baru di company ini. "
            "Tidak otomatis diterapkan, tetapi dapat digunakan oleh modul provisioning."
        ),
        ondelete="set null",
    )

    fleetone_security_contact_user_id = fields.Many2one(
        "res.users",
        string="Security Contact",
        help="User yang menjadi contact utama untuk incident security di company ini.",
        ondelete="set null",
    )

    fleetone_security_alert_email = fields.Char(
        string="Security Alert Email",
        help="Alamat email yang digunakan untuk menerima notifikasi terkait event security penting.",
    )

    # ---------------------------------------------------------
    # POLICY REVIEW & META
    # ---------------------------------------------------------
    fleetone_policy_last_review = fields.Date(
        string="Last Policy Review",
        help="Tanggal terakhir kebijakan security company ini direview.",
    )

    fleetone_policy_next_review = fields.Date(
        string="Next Policy Review",
        help="Tanggal review kebijakan security berikutnya (perencanaan).",
    )

    fleetone_policy_review_frequency = fields.Selection(
        [
            ("monthly", "Monthly"),
            ("quarterly", "Quarterly"),
            ("semi_annual", "Semi Annual"),
            ("annual", "Annual"),
            ("other", "Other"),
        ],
        string="Policy Review Frequency",
        default="annual",
    )

    fleetone_security_modules_scope = fields.Text(
        string="Security Modules Scope (JSON)",
        help=(
            "Opsional: daftar modul/area FleetOne yang masuk ruang lingkup kebijakan security, "
            "dalam bentuk JSON (misalnya list nama modul). Tidak ada dependensi langsung."
        ),
    )

    # ---------------------------------------------------------
    # AUDIT LOG HELPER
    # ---------------------------------------------------------
    def _log_security_policy_change(self, name, severity="info", summary=None, details=None, extra_data=None):
        """
        Helper internal untuk mencatat perubahan kebijakan security per company
        ke fleetone.security.audit.log. Tidak akan raise error fatal.
        """
        try:
            AuditLog = self.env["fleetone.security.audit.log"]
        except Exception:
            _logger.error("fleetone.security.audit.log model not available for company policy logging.")
            return

        for company in self:
            try:
                AuditLog.create_log(
                    name=name,
                    event_type="config_change",
                    severity=severity,
                    actor=self.env.user,
                    target=company,
                    summary=summary,
                    details=details,
                    extra_data=extra_data or {},
                    company=company,
                )
            except Exception as e:
                _logger.error("Failed to write FleetOne company policy log for company %s: %s", company.id, e)

    # ---------------------------------------------------------
    # WRITE OVERRIDE: AUDIT PERUBAHAN PENTING
    # ---------------------------------------------------------
    def write(self, vals):
        """
        Extend write() untuk mengaudit perubahan field-field kebijakan security.

        Tidak mengubah behaviour inti res.company, hanya menambah logging.
        """
        fields_of_interest = {
            "fleetone_security_policy_enabled",
            "fleetone_password_min_length",
            "fleetone_password_require_mixed_case",
            "fleetone_password_require_number",
            "fleetone_password_require_special",
            "fleetone_password_expiration_days",
            "fleetone_enforce_2fa_globally",
            "fleetone_session_timeout_minutes",
            "fleetone_login_throttle_enabled",
            "fleetone_login_throttle_threshold",
            "fleetone_login_throttle_window_minutes",
            "fleetone_login_throttle_lock_minutes",
            "fleetone_allowed_ip_ranges",
            "fleetone_blocked_ip_ranges",
            "fleetone_lockdown_mode",
            "fleetone_lockdown_reason",
            "fleetone_lockdown_until",
            "fleetone_default_internal_role_id",
            "fleetone_default_portal_role_id",
            "fleetone_security_contact_user_id",
            "fleetone_security_alert_email",
            "fleetone_policy_last_review",
            "fleetone_policy_next_review",
            "fleetone_policy_review_frequency",
            "fleetone_security_modules_scope",
        }

        need_audit = any(f in vals for f in fields_of_interest)
        old_state = {}

        if need_audit:
            for company in self:
                old_state[company.id] = {
                    "fleetone_security_policy_enabled": company.fleetone_security_policy_enabled,
                    "fleetone_password_min_length": company.fleetone_password_min_length,
                    "fleetone_password_require_mixed_case": company.fleetone_password_require_mixed_case,
                    "fleetone_password_require_number": company.fleetone_password_require_number,
                    "fleetone_password_require_special": company.fleetone_password_require_special,
                    "fleetone_password_expiration_days": company.fleetone_password_expiration_days,
                    "fleetone_enforce_2fa_globally": company.fleetone_enforce_2fa_globally,
                    "fleetone_session_timeout_minutes": company.fleetone_session_timeout_minutes,
                    "fleetone_login_throttle_enabled": company.fleetone_login_throttle_enabled,
                    "fleetone_login_throttle_threshold": company.fleetone_login_throttle_threshold,
                    "fleetone_login_throttle_window_minutes": company.fleetone_login_throttle_window_minutes,
                    "fleetone_login_throttle_lock_minutes": company.fleetone_login_throttle_lock_minutes,
                    "fleetone_allowed_ip_ranges": company.fleetone_allowed_ip_ranges,
                    "fleetone_blocked_ip_ranges": company.fleetone_blocked_ip_ranges,
                    "fleetone_lockdown_mode": company.fleetone_lockdown_mode,
                    "fleetone_lockdown_reason": company.fleetone_lockdown_reason,
                    "fleetone_lockdown_until": str(company.fleetone_lockdown_until)
                    if company.fleetone_lockdown_until
                    else False,
                    "fleetone_default_internal_role_id": company.fleetone_default_internal_role_id.id or False,
                    "fleetone_default_portal_role_id": company.fleetone_default_portal_role_id.id or False,
                    "fleetone_security_contact_user_id": company.fleetone_security_contact_user_id.id or False,
                    "fleetone_security_alert_email": company.fleetone_security_alert_email,
                    "fleetone_policy_last_review": str(company.fleetone_policy_last_review)
                    if company.fleetone_policy_last_review
                    else False,
                    "fleetone_policy_next_review": str(company.fleetone_policy_next_review)
                    if company.fleetone_policy_next_review
                    else False,
                    "fleetone_policy_review_frequency": company.fleetone_policy_review_frequency,
                    "fleetone_security_modules_scope": company.fleetone_security_modules_scope,
                }

        res = super(ResCompany, self).write(vals)

        if need_audit:
            for company in self:
                old_vals = old_state.get(company.id, {})
                new_vals = {
                    "fleetone_security_policy_enabled": company.fleetone_security_policy_enabled,
                    "fleetone_password_min_length": company.fleetone_password_min_length,
                    "fleetone_password_require_mixed_case": company.fleetone_password_require_mixed_case,
                    "fleetone_password_require_number": company.fleetone_password_require_number,
                    "fleetone_password_require_special": company.fleetone_password_require_special,
                    "fleetone_password_expiration_days": company.fleetone_password_expiration_days,
                    "fleetone_enforce_2fa_globally": company.fleetone_enforce_2fa_globally,
                    "fleetone_session_timeout_minutes": company.fleetone_session_timeout_minutes,
                    "fleetone_login_throttle_enabled": company.fleetone_login_throttle_enabled,
                    "fleetone_login_throttle_threshold": company.fleetone_login_throttle_threshold,
                    "fleetone_login_throttle_window_minutes": company.fleetone_login_throttle_window_minutes,
                    "fleetone_login_throttle_lock_minutes": company.fleetone_login_throttle_lock_minutes,
                    "fleetone_allowed_ip_ranges": company.fleetone_allowed_ip_ranges,
                    "fleetone_blocked_ip_ranges": company.fleetone_blocked_ip_ranges,
                    "fleetone_lockdown_mode": company.fleetone_lockdown_mode,
                    "fleetone_lockdown_reason": company.fleetone_lockdown_reason,
                    "fleetone_lockdown_until": str(company.fleetone_lockdown_until)
                    if company.fleetone_lockdown_until
                    else False,
                    "fleetone_default_internal_role_id": company.fleetone_default_internal_role_id.id or False,
                    "fleetone_default_portal_role_id": company.fleetone_default_portal_role_id.id or False,
                    "fleetone_security_contact_user_id": company.fleetone_security_contact_user_id.id or False,
                    "fleetone_security_alert_email": company.fleetone_security_alert_email,
                    "fleetone_policy_last_review": str(company.fleetone_policy_last_review)
                    if company.fleetone_policy_last_review
                    else False,
                    "fleetone_policy_next_review": str(company.fleetone_policy_next_review)
                    if company.fleetone_policy_next_review
                    else False,
                    "fleetone_policy_review_frequency": company.fleetone_policy_review_frequency,
                    "fleetone_security_modules_scope": company.fleetone_security_modules_scope,
                }

                changed = [k for k in old_vals if old_vals.get(k) != new_vals.get(k)]
                if not changed:
                    continue

                severity = "high" if "fleetone_lockdown_mode" in changed else "medium"
                summary = _("Company security policy fields changed: %s") % ", ".join(changed)
                details = json.dumps(
                    {"before": old_vals, "after": new_vals, "changed_fields": changed},
                    ensure_ascii=False,
                    default=str,
                )

                company._log_security_policy_change(
                    name=_("Company security policy updated"),
                    severity=severity,
                    summary=summary,
                    details=details,
                    extra_data={"changed_fields": changed},
                )

        return res

    # ---------------------------------------------------------
    # ACTIONS: LOCKDOWN TOGGLES
    # ---------------------------------------------------------
    def action_fleetone_enable_lockdown(self, reason=None, until=None):
        """
        Aktifkan Lockdown Mode untuk company ini.

        Digunakan pada situasi darurat (incident security besar).
        Tidak memaksa behaviour modul lain, tetapi modul FleetOne lain
        bisa membaca flag ini dan menyesuaikan akses.
        """
        for company in self:
            vals = {
                "fleetone_lockdown_mode": True,
                "fleetone_lockdown_reason": reason or _("Lockdown enabled by administrator."),
                "fleetone_lockdown_until": until or False,
            }
            company.write(vals)

            company._log_security_policy_change(
                name=_("Lockdown mode enabled"),
                severity="critical",
                summary=_("Lockdown mode enabled for company %s.") % company.display_name,
                details=json.dumps(
                    {
                        "reason": vals["fleetone_lockdown_reason"],
                        "lockdown_until": str(vals["fleetone_lockdown_until"])
                        if vals["fleetone_lockdown_until"]
                        else False,
                    },
                    ensure_ascii=False,
                    default=str,
                ),
            )

        return True

    def action_fleetone_disable_lockdown(self):
        """
        Matikan Lockdown Mode untuk company ini.
        """
        for company in self:
            if not company.fleetone_lockdown_mode and not company.fleetone_lockdown_reason and not company.fleetone_lockdown_until:
                continue

            old_vals = {
                "fleetone_lockdown_mode": company.fleetone_lockdown_mode,
                "fleetone_lockdown_reason": company.fleetone_lockdown_reason,
                "fleetone_lockdown_until": str(company.fleetone_lockdown_until)
                if company.fleetone_lockdown_until
                else False,
            }

            company.write(
                {
                    "fleetone_lockdown_mode": False,
                    "fleetone_lockdown_reason": False,
                    "fleetone_lockdown_until": False,
                }
            )

            company._log_security_policy_change(
                name=_("Lockdown mode disabled"),
                severity="high",
                summary=_("Lockdown mode disabled for company %s.") % company.display_name,
                details=json.dumps(
                    {"before": old_vals, "after": {"fleetone_lockdown_mode": False}},
                    ensure_ascii=False,
                    default=str,
                ),
            )

        return True

    # ---------------------------------------------------------
    # ACTION: MARK POLICY REVIEWED
    # ---------------------------------------------------------
    def action_fleetone_mark_policy_reviewed(self, next_review_date=False):
        """
        Tandai bahwa kebijakan security company ini sudah direview hari ini.
        Opsional: set tanggal review berikutnya.
        """
        today = fields.Date.context_today(self)
        for company in self:
            vals = {
                "fleetone_policy_last_review": today,
            }
            if next_review_date:
                vals["fleetone_policy_next_review"] = next_review_date

            company.write(vals)
            company._log_security_policy_change(
                name=_("Security policy reviewed"),
                severity="info",
                summary=_("Security policy reviewed for company %s.") % company.display_name,
                details=json.dumps(
                    {
                        "last_review": str(today),
                        "next_review": str(next_review_date) if next_review_date else False,
                    },
                    ensure_ascii=False,
                    default=str,
                ),
            )
        return True

    # ---------------------------------------------------------
    # UTIL: EFFECTIVE SESSION TIMEOUT
    # ---------------------------------------------------------
    def get_fleetone_effective_session_timeout(self):
        """
        Utility yang bisa dipanggil modul lain untuk mengetahui timeout sesi
        yang “direkomendasikan” oleh kebijakan FleetOne (per company).

        Mengembalikan dict {company_id: minutes}.
        """
        result = {}
        for company in self:
            result[company.id] = company.fleetone_session_timeout_minutes or 0
        return result

