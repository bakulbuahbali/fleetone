# -*- coding: utf-8 -*-
# Copyright (C) FleetOne
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl-3.0.en.html)

from odoo import api, fields, models, _
from odoo.exceptions import UserError
import json
import logging

_logger = logging.getLogger(__name__)


class FleetOneSecurityAuditLog(models.Model):
    """
    Log audit terpusat untuk semua aktivitas security FleetOne.

    Contoh event:
    - Perubahan role/group pada user.
    - Assignment / revocation role / groups.
    - Perubahan kebijakan security (2FA, password policy, lockdown).
    - Percobaan login gagal yang signifikan (opsional, jika dicatat).
    - Aksi emergency (lockdown, force logout, dsb).

    Desain:
    - Tidak meng-asumsikan keberadaan model spesifik dari 39 addon FleetOne.
    - Menyimpan referensi target sebagai (model, res_id) generik.
    - Menyimpan detail tambahan dalam JSON (extra_data).
    """

    _name = "fleetone.security.audit.log"
    _description = "FleetOne Security Audit Log"
    _order = "id desc"
    _rec_name = "display_name"

    # ----------------------------------
    # BASIC FIELDS
    # ----------------------------------
    name = fields.Char(
        string="Title",
        required=True,
        help="Judul singkat event audit ini.",
    )

    display_name = fields.Char(
        string="Display",
        compute="_compute_display_name",
        store=False,
    )

    event_type = fields.Selection(
        [
            ("role_change", "Role Change"),
            ("group_change", "Group Change"),
            ("access_assignment", "Access Assignment / Revocation"),
            ("config_change", "Security Configuration Change"),
            ("login_failure", "Login Failure"),
            ("login_success", "Login Success"),
            ("lockdown", "Lockdown / Emergency"),
            ("2fa_event", "2FA Event"),
            ("policy_violation", "Policy Violation"),
            ("other", "Other"),
        ],
        string="Event Type",
        default="other",
        index=True,
        required=True,
        help="Jenis event security yang dicatat.",
    )

    severity = fields.Selection(
        [
            ("info", "Info"),
            ("low", "Low"),
            ("medium", "Medium"),
            ("high", "High"),
            ("critical", "Critical"),
        ],
        string="Severity",
        default="info",
        index=True,
        help="Tingkat keparahan event ini.",
    )

    # ----------------------------------
    # WHO / WHEN / WHERE
    # ----------------------------------
    actor_id = fields.Many2one(
        "res.users",
        string="Actor",
        help="User yang memicu event ini. Bisa kosong jika berasal dari sistem/background.",
        index=True,
    )

    actor_partner_id = fields.Many2one(
        "res.partner",
        string="Actor Partner",
        related="actor_id.partner_id",
        store=False,
        readonly=True,
    )

    company_id = fields.Many2one(
        "res.company",
        string="Company",
        index=True,
        help="Company yang relevan untuk event ini.",
        default=lambda self: self.env.company if self.env else False,
    )

    timestamp = fields.Datetime(
        string="Timestamp",
        required=True,
        default=fields.Datetime.now,
        index=True,
        help="Waktu event ini dicatat.",
    )

    source = fields.Selection(
        [
            ("ui", "User Interface"),
            ("portal", "Portal"),
            ("api", "API"),
            ("cron", "Scheduled Job"),
            ("server_action", "Server Action"),
            ("system", "System Internal"),
            ("other", "Other"),
        ],
        string="Source",
        default="ui",
        help="Sumber pemicu event ini.",
    )

    ip_address = fields.Char(
        string="IP Address",
        help="Alamat IP (jika diketahui) dari actor / request.",
    )

    user_agent = fields.Char(
        string="User Agent",
        help="User agent browser / client (jika diketahui).",
    )

    session_id = fields.Char(
        string="Session ID",
        help="ID sesi (jika relevan).",
    )

    # ----------------------------------
    # TARGET / OBJECT
    # ----------------------------------
    target_model_id = fields.Many2one(
        "ir.model",
        string="Target Model",
        help="Model target yang terlibat dalam event ini.",
        index=True,
    )

    target_model = fields.Char(
        string="Target Model (Technical)",
        help="Nama teknis model target (contoh: res.users, fleetone.security.role).",
    )

    target_res_id = fields.Integer(
        string="Target Record ID",
        help="ID record target (jika relevan).",
    )

    target_display_name = fields.Char(
        string="Target Display Name",
        help="Nama tampilan target pada saat event dicatat.",
    )

    # ----------------------------------
    # DETAILS
    # ----------------------------------
    summary = fields.Char(
        string="Summary",
        help="Ringkasan event (lebih detail dari Title tapi tetap singkat).",
    )

    details = fields.Text(
        string="Details",
        help="Penjelasan rinci tentang event ini.",
    )

    old_values = fields.Text(
        string="Old Values (JSON)",
        help="Representasi JSON dari nilai lama (jika relevan). Hanya untuk audit, bukan untuk rollback.",
    )

    new_values = fields.Text(
        string="New Values (JSON)",
        help="Representasi JSON dari nilai baru (jika relevan).",
    )

    extra_data = fields.Text(
        string="Extra Data (JSON)",
        help="Data tambahan dalam format JSON (opsional). Misalnya list grup yang ditambahkan/dicabut.",
    )

    is_system_generated = fields.Boolean(
        string="System Generated",
        help="Jika diaktifkan, event ini dihasilkan otomatis oleh sistem / cron / rule.",
    )

    # ----------------------------------
    # COMPUTES
    # ----------------------------------
    @api.depends("name", "event_type", "severity")
    def _compute_display_name(self):
        for rec in self:
            parts = []
            if rec.severity:
                parts.append(rec.severity.upper())
            if rec.event_type:
                parts.append(dict(self._fields["event_type"].selection).get(rec.event_type, rec.event_type))
            if rec.name:
                parts.append(rec.name)
            rec.display_name = " - ".join(parts) if parts else rec.name or _("Security Event")

    # ----------------------------------
    # HELPERS: JSON SAFE SETTERS
    # ----------------------------------
    @staticmethod
    def _json_dumps_safe(value):
        if value is None:
            return False
        try:
            return json.dumps(value, ensure_ascii=False, sort_keys=True, default=str)
        except Exception as e:
            _logger.warning("Failed to JSON-dump security audit value: %s", e)
            return False

    # ----------------------------------
    # CLASSMETHOD UTAMA UNTUK LOGGING
    # ----------------------------------
    @api.model
    def create_log(
        self,
        *,
        name,
        event_type="other",
        severity="info",
        actor=None,
        target=None,
        source=None,
        summary=None,
        details=None,
        old_values=None,
        new_values=None,
        extra_data=None,
        company=None,
        is_system_generated=False,
    ):
        """
        Utility utama untuk mencatat event audit.

        PARAMETER:
        - name (str, required): judul singkat.
        - event_type (str): salah satu dari selection event_type.
        - severity (str): salah satu dari selection severity.
        - actor: res.users record / id / None.
        - target: bisa berupa:
            * record Odoo (any model),
            * tuple (model_name, res_id, display_name),
            * None.
        - source (str): salah satu dari selection source atau None (diambil dari context).
        - summary (str), details (str): penjelasan singkat/panjang.
        - old_values, new_values, extra_data: dict/list/primitive yang akan di-dump JSON.
        - company: res.company / id / None (default env.company).
        - is_system_generated (bool): flag sistem.

        Fungsi ini tidak akan raise error fatal kecuali ada masalah serius dengan parameter wajib.
        Jika JSON gagal, field akan dikosongkan, tapi log tetap dibuat.
        """
        if not name:
            raise UserError(_("Security audit log needs a name/title."))

        # Resolve actor (res.users)
        actor_id = False
        if actor is None:
            actor_id = self.env.user.id
        elif isinstance(actor, int):
            actor_id = actor
        elif getattr(actor, "_name", None) == "res.users":
            actor_id = actor.id
        else:
            # fallback: ignore invalid actor
            actor_id = False

        # Resolve company
        company_id = False
        if company is None:
            company_id = self.env.company.id if self.env.company else False
        elif isinstance(company, int):
            company_id = company
        elif getattr(company, "_name", None) == "res.company":
            company_id = company.id

        # Resolve target
        target_model_id = False
        target_model = False
        target_res_id = False
        target_display_name = False

        if target is not None:
            if hasattr(target, "_name") and hasattr(target, "id"):
                # target adalah record Odoo
                target_model = target._name
                target_res_id = target.id
                target_display_name = target.display_name or target.name or str(target.id)
                target_model_id = self.env["ir.model"].sudo()._get_id(target_model)
            elif isinstance(target, (tuple, list)) and len(target) >= 2:
                # (model_name, res_id, display_name?)
                target_model = target[0]
                target_res_id = target[1]
                if len(target) >= 3:
                    target_display_name = target[2]
                try:
                    target_model_id = self.env["ir.model"].sudo()._get_id(target_model)
                except Exception:
                    target_model_id = False

        # Source dari context (fallback)
        ctx_source = self.env.context.get("fleetone_security_source")
        if not source and ctx_source:
            source = ctx_source
        if not source:
            source = "ui"

        # HTTP META (kalu tersedia di context ENV HTTP)
        ip_address = self.env.context.get("remote_addr") or self.env.context.get("ip_address")
        user_agent = self.env.context.get("user_agent")
        session_id = self.env.context.get("session_id")

        vals = {
            "name": name,
            "event_type": event_type,
            "severity": severity,
            "actor_id": actor_id or False,
            "company_id": company_id or False,
            "timestamp": fields.Datetime.now(),
            "source": source,
            "ip_address": ip_address or False,
            "user_agent": user_agent or False,
            "session_id": session_id or False,
            "target_model_id": target_model_id or False,
            "target_model": target_model or False,
            "target_res_id": target_res_id or False,
            "target_display_name": target_display_name or False,
            "summary": summary or False,
            "details": details or False,
            "old_values": self._json_dumps_safe(old_values),
            "new_values": self._json_dumps_safe(new_values),
            "extra_data": self._json_dumps_safe(extra_data),
            "is_system_generated": is_system_generated,
        }

        try:
            with self.env.cr.savepoint():
                return self.sudo().with_context(fleetone_security_audit_internal=True).create(vals)
        except Exception as e:
            # Jangan sampai sistem mati hanya karena logging
            _logger.error("Failed to create FleetOne security audit log: %s", e)
            return self.browse()


# ==============================================================
# ABSTRACT MIXIN UNTUK MODEL LAIN
# ==============================================================

class FleetOneSecurityAuditMixin(models.AbstractModel):
    """
    Mixin untuk memudahkan pencatatan log security dari model lain.

    Cara pakai di modul lain (termasuk 39 addon FleetOne):
        class FleetVehicle(models.Model):
            _inherit = ['fleet.vehicle', 'fleetone.security.audit.mixin']

        Lalu gunakan:
            self._log_security_event(
                name="Vehicle access changed",
                event_type="access_assignment",
                severity="medium",
                details="User X gave Y access to this vehicle.",
            )

    Mixin ini HANYA bergantung ke model 'fleetone.security.audit.log' dan core Odoo.
    Tidak ada referensi langsung ke model-model FleetOne lainnya.
    """

    _name = "fleetone.security.audit.mixin"
    _description = "FleetOne Security Audit Mixin"
    _inherit = []

    @api.model
    def _get_security_audit_env(self):
        """Helper untuk akses environment log."""
        return self.env["fleetone.security.audit.log"]

    def _log_security_event(
        self,
        name,
        *,
        event_type="other",
        severity="info",
        actor=None,
        target=None,
        source=None,
        summary=None,
        details=None,
        old_values=None,
        new_values=None,
        extra_data=None,
        is_system_generated=False,
    ):
        """
        Catat satu event audit untuk setiap record di current recordset.

        - name: judul event (wajib).
        - event_type, severity: lihat selection di model audit log.
        - actor: user; default env.user.
        - source: jika None, bisa diisi via context 'fleetone_security_source'.
        - old_values/new_values/extra_data: akan di-JSON-kan.

        Tidak raise error fatal bila logging gagal; hanya tulis di _logger.
        """
        AuditLog = self._get_security_audit_env()

        # Jika bukan recordset spesifik, buat entri 'system' tanpa target
        if not self or not getattr(self, "_name", None):
            return AuditLog.create_log(
                name=name,
                event_type=event_type,
                severity=severity,
                actor=actor,
                target=target,
                source=source,
                summary=summary,
                details=details,
                old_values=old_values,
                new_values=new_values,
                extra_data=extra_data,
                is_system_generated=is_system_generated,
            )

        results = self.env["fleetone.security.audit.log"].browse()
        for rec in self:
            log = AuditLog.create_log(
                name=name,
                event_type=event_type,
                severity=severity,
                actor=actor,
                target=target if target is not None else rec,
                source=source,
                summary=summary,
                details=details,
                old_values=old_values,
                new_values=new_values,
                extra_data=extra_data,
                company=rec.company_id if hasattr(rec, "company_id") else None,
                is_system_generated=is_system_generated,
            )
            results |= log
        return results

