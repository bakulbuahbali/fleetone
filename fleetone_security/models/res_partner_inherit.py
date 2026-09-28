
# -*- coding: utf-8 -*-
# Copyright (C) FleetOne
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl-3.0.en.html)

from odoo import api, fields, models, _
from odoo.exceptions import UserError
import json
import logging

_logger = logging.getLogger(__name__)


class ResPartner(models.Model):
    """
    Extension res.partner untuk kebutuhan Security FleetOne.

    Fokus:
    - Menyimpan metadata risk & KYC/compliance per partner.
      (Customer, vendor, driver, leasing, asuransi, dsb. yang dipakai di 39 modul FleetOne.)
    - Menyimpan preferensi & kebijakan portal access di level partner (bukan user).
    - Memberi hook audit untuk perubahan penting (risk, KYC, portal policy).

    Catatan:
    - Tidak mengubah mekanisme portal core Odoo.
    - Tidak bergantung pada model-model FleetOne lain (fleetone_vehicle, driver, dsb.).
      Integrasi cukup baca field-field ini dari modul lain.
    """

    _inherit = "res.partner"

    # ---------------------------------------------------------
    # RISK PROFILE
    # ---------------------------------------------------------
    fleetone_security_risk_level = fields.Selection(
        [
            ("low", "Low"),
            ("medium", "Medium"),
            ("high", "High"),
            ("critical", "Critical"),
        ],
        string="FleetOne Risk Level",
        default="medium",
        help=(
            "Profil risiko umum partner ini di konteks FleetOne (pembayaran, kontrak, akses portal, dsb.). "
            "Tidak secara otomatis memblokir transaksi, tetapi dapat digunakan oleh modul FleetOne lain."
        ),
    )

    fleetone_risk_notes = fields.Text(
        string="Risk Notes",
        help="Catatan tambahan terkait penilaian risiko partner ini.",
    )

    # ---------------------------------------------------------
    # KYC / COMPLIANCE STATUS
    # ---------------------------------------------------------
    fleetone_kyc_status = fields.Selection(
        [
            ("not_required", "Not Required"),
            ("pending", "Pending Verification"),
            ("verified", "Verified"),
            ("rejected", "Rejected"),
        ],
        string="KYC / Compliance Status",
        default="not_required",
        help=(
            "Status KYC/Compliance partner ini untuk kepentingan kontrak, asuransi, leasing, dsb. "
            "Tidak terhubung langsung dengan sistem KYC eksternal, bersifat metadata internal."
        ),
    )

    fleetone_kyc_last_check = fields.Date(
        string="Last KYC Check",
        help="Tanggal verifikasi/pengecekan KYC terakhir.",
    )

    fleetone_kyc_next_check = fields.Date(
        string="Next KYC Review",
        help="Tanggal review/pengecekan KYC berikutnya (perencanaan).",
    )

    fleetone_kyc_notes = fields.Text(
        string="KYC Notes",
        help="Catatan internal terkait dokumen/hasil KYC atau compliance.",
    )

    fleetone_kyc_required = fields.Boolean(
        string="KYC Required",
        help=(
            "Jika aktif, modul FleetOne lain boleh menganggap bahwa KYC partner ini wajib diselesaikan "
            "sebelum kontrak/akses tertentu diberikan."
        ),
        default=False,
    )

    # ---------------------------------------------------------
    # PORTAL ACCESS & POLICY (LEVEL PARTNER)
    # ---------------------------------------------------------
    fleetone_portal_access_allowed = fields.Boolean(
        string="Portal Access Allowed",
        help=(
            "Jika aktif, partner ini diperbolehkan memiliki akun portal (misalnya vendor portal, driver portal, dsb.). "
            "Enforcement-nya dilakukan modul lain; field ini hanyalah kebijakan/pedoman."
        ),
        default=True,
    )

    fleetone_portal_access_required = fields.Boolean(
        string="Portal Access Required",
        help=(
            "Jika aktif, partner ini DIHARAPKAN memiliki akun portal untuk proses bisnis FleetOne "
            "(misalnya submit dokumen, cek status pekerjaan, dsb.)."
        ),
        default=False,
    )

    fleetone_portal_comment = fields.Text(
        string="Portal Access Notes",
        help="Catatan tambahan terkait kebutuhan portal untuk partner ini.",
    )

    fleetone_is_security_contact = fields.Boolean(
        string="Security Contact",
        help=(
            "Tandai jika partner ini adalah contact security utama (misalnya vendor SOC, pihak asuransi yang "
            "menangani incident, dsb.) di konteks FleetOne."
        ),
        default=False,
    )

    # ---------------------------------------------------------
    # MISC / META
    # ---------------------------------------------------------
    fleetone_security_tags = fields.Char(
        string="Security Tags",
        help=(
            "Label/tag bebas terkait security dalam bentuk teks, dipisahkan koma "
            "(contoh: 'VIP,Leasing,HighValueContract')."
        ),
    )

    # ---------------------------------------------------------
    # AUDIT HELPER
    # ---------------------------------------------------------
    def _log_partner_security_change(self, name, event_type="config_change",
                                     severity="info", summary=None, details=None,
                                     old_values=None, new_values=None, extra_data=None):
        """
        Helper internal untuk kirim log ke fleetone.security.audit.log.
        Tidak pernah raise error fatal (supaya perubahan partner tidak gagal hanya karena logging).
        """
        try:
            AuditLog = self.env["fleetone.security.audit.log"]
        except Exception:
            _logger.error("fleetone.security.audit.log model not available for partner security logging.")
            return

        for partner in self:
            try:
                AuditLog.create_log(
                    name=name,
                    event_type=event_type,
                    severity=severity,
                    actor=self.env.user,
                    target=partner,
                    summary=summary,
                    details=details,
                    old_values=old_values,
                    new_values=new_values,
                    extra_data=extra_data or {},
                    company=partner.company_id or self.env.company,
                )
            except Exception as e:
                _logger.error("Failed to write FleetOne partner security log for partner %s: %s", partner.id, e)

    # ---------------------------------------------------------
    # WRITE OVERRIDE: AUDIT PERUBAHAN SECURITY-RELATED FIELDS
    # ---------------------------------------------------------
    def write(self, vals):
        """
        Extend write() untuk mengaudit perubahan:

        - Risk profile & notes
        - KYC / compliance status & dates
        - Portal access flags
        - Security tags & security contact flag

        Tidak mengubah behaviour inti res.partner, hanya menambah logging.
        """
        fields_of_interest = {
            "fleetone_security_risk_level",
            "fleetone_risk_notes",
            "fleetone_kyc_status",
            "fleetone_kyc_last_check",
            "fleetone_kyc_next_check",
            "fleetone_kyc_notes",
            "fleetone_kyc_required",
            "fleetone_portal_access_allowed",
            "fleetone_portal_access_required",
            "fleetone_portal_comment",
            "fleetone_is_security_contact",
            "fleetone_security_tags",
        }

        need_audit = any(f in vals for f in fields_of_interest)
        old_state = {}

        if need_audit:
            for partner in self:
                old_state[partner.id] = {
                    "fleetone_security_risk_level": partner.fleetone_security_risk_level,
                    "fleetone_risk_notes": partner.fleetone_risk_notes,
                    "fleetone_kyc_status": partner.fleetone_kyc_status,
                    "fleetone_kyc_last_check": str(partner.fleetone_kyc_last_check)
                    if partner.fleetone_kyc_last_check
                    else False,
                    "fleetone_kyc_next_check": str(partner.fleetone_kyc_next_check)
                    if partner.fleetone_kyc_next_check
                    else False,
                    "fleetone_kyc_notes": partner.fleetone_kyc_notes,
                    "fleetone_kyc_required": partner.fleetone_kyc_required,
                    "fleetone_portal_access_allowed": partner.fleetone_portal_access_allowed,
                    "fleetone_portal_access_required": partner.fleetone_portal_access_required,
                    "fleetone_portal_comment": partner.fleetone_portal_comment,
                    "fleetone_is_security_contact": partner.fleetone_is_security_contact,
                    "fleetone_security_tags": partner.fleetone_security_tags,
                }

        res = super(ResPartner, self).write(vals)

        if need_audit:
            for partner in self:
                old_vals = old_state.get(partner.id, {})
                new_vals = {
                    "fleetone_security_risk_level": partner.fleetone_security_risk_level,
                    "fleetone_risk_notes": partner.fleetone_risk_notes,
                    "fleetone_kyc_status": partner.fleetone_kyc_status,
                    "fleetone_kyc_last_check": str(partner.fleetone_kyc_last_check)
                    if partner.fleetone_kyc_last_check
                    else False,
                    "fleetone_kyc_next_check": str(partner.fleetone_kyc_next_check)
                    if partner.fleetone_kyc_next_check
                    else False,
                    "fleetone_kyc_notes": partner.fleetone_kyc_notes,
                    "fleetone_kyc_required": partner.fleetone_kyc_required,
                    "fleetone_portal_access_allowed": partner.fleetone_portal_access_allowed,
                    "fleetone_portal_access_required": partner.fleetone_portal_access_required,
                    "fleetone_portal_comment": partner.fleetone_portal_comment,
                    "fleetone_is_security_contact": partner.fleetone_is_security_contact,
                    "fleetone_security_tags": partner.fleetone_security_tags,
                }

                changed = [k for k in old_vals if old_vals.get(k) != new_vals.get(k)]
                if not changed:
                    continue

                # Eskalasi severity jika risk atau KYC status berubah
                if "fleetone_security_risk_level" in changed or "fleetone_kyc_status" in changed:
                    severity = "high"
                else:
                    severity = "medium"

                summary = _("Partner security-related fields changed: %s") % ", ".join(changed)
                details = json.dumps(
                    {"before": old_vals, "after": new_vals, "changed_fields": changed},
                    ensure_ascii=False,
                    default=str,
                )

                partner._log_partner_security_change(
                    name=_("Partner security profile updated"),
                    event_type="config_change",
                    severity=severity,
                    summary=summary,
                    details=details,
                    old_values=old_vals,
                    new_values=new_vals,
                    extra_data={"changed_fields": changed},
                )

        return res

    # ---------------------------------------------------------
    # ACTIONS: KYC STATUS HELPERS
    # ---------------------------------------------------------
    def action_fleetone_mark_kyc_not_required(self):
        for partner in self:
            partner.write(
                {
                    "fleetone_kyc_status": "not_required",
                    "fleetone_kyc_required": False,
                }
            )
        return True

    def action_fleetone_mark_kyc_pending(self):
        today = fields.Date.context_today(self)
        for partner in self:
            partner.write(
                {
                    "fleetone_kyc_status": "pending",
                    "fleetone_kyc_last_check": today,
                }
            )
        return True

    def action_fleetone_mark_kyc_verified(self, next_review_date=False):
        today = fields.Date.context_today(self)
        for partner in self:
            vals = {
                "fleetone_kyc_status": "verified",
                "fleetone_kyc_last_check": today,
            }
            if next_review_date:
                vals["fleetone_kyc_next_check"] = next_review_date
            partner.write(vals)
        return True

    def action_fleetone_mark_kyc_rejected(self):
        today = fields.Date.context_today(self)
        for partner in self:
            partner.write(
                {
                    "fleetone_kyc_status": "rejected",
                    "fleetone_kyc_last_check": today,
                }
            )
        return True

    # ---------------------------------------------------------
    # ACTIONS: PORTAL ACCESS HELPERS
    # ---------------------------------------------------------
    def action_fleetone_allow_portal(self):
        for partner in self:
            partner.write(
                {
                    "fleetone_portal_access_allowed": True,
                }
            )
        return True

    def action_fleetone_disallow_portal(self):
        for partner in self:
            # Blocking portal access policy-level (tidak menghapus user portal otom.)
            partner.write(
                {
                    "fleetone_portal_access_allowed": False,
                    "fleetone_portal_access_required": False,
                }
            )
        return True

    def action_fleetone_require_portal(self):
        for partner in self:
            if not partner.fleetone_portal_access_allowed:
                # Hanya warning ringan; keputusan business logic modul lain.
                raise UserError(
                    _(
                        "Portal access is currently disallowed for partner %s. "
                        "Allow portal access first before marking it as required."
                    )
                    % partner.display_name
                )
            partner.write(
                {
                    "fleetone_portal_access_required": True,
                }
            )
        return True

    def action_fleetone_unrequire_portal(self):
        for partner in self:
            partner.write(
                {
                    "fleetone_portal_access_required": False,
                }
            )
        return True

    # ---------------------------------------------------------
    # UTILS: SIMPLE RISK MATRIX ENTRY
    # ---------------------------------------------------------
    def get_fleetone_risk_matrix_entry(self):
        """
        Utility untuk modul reporting:
        mengembalikan dict ringkas profil risiko partner ini.
        """
        self.ensure_one()
        return {
            "partner_id": self.id,
            "name": self.display_name,
            "company": self.company_id.display_name if self.company_id else "",
            "risk_level": self.fleetone_security_risk_level,
            "kyc_status": self.fleetone_kyc_status,
            "kyc_last_check": str(self.fleetone_kyc_last_check) if self.fleetone_kyc_last_check else "",
            "kyc_required": self.fleetone_kyc_required,
            "portal_allowed": self.fleetone_portal_access_allowed,
            "portal_required": self.fleetone_portal_access_required,
        }

