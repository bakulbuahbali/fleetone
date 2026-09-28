
# -*- coding: utf-8 -*-
import json
import hashlib

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError


class FleetOneIntegrationMixin(models.AbstractModel):
    """
    Mixin generik untuk kebutuhan integrasi (import/export/sync) FleetOne.
    Aman untuk Odoo 19 CE:
    - Tidak pernah mengakses field yang belum tentu ada (cek record._fields.get()).
    - Cocok dipakai di model fleetone.vendor dan model FleetOne lainnya.
    """
    _name = "fleetone.integration.mixin"
    _description = "FleetOne Integration Mixin"

    # -------------------------------------------------------------------------
    # Integration identity
    # -------------------------------------------------------------------------
    integration_backend = fields.Selection(
        [
            ("none", "None"),
            ("api", "API"),
            ("csv", "CSV"),
            ("legacy", "Legacy System"),
            ("other", "Other"),
        ],
        string="Integration Backend",
        default="none",
        tracking=True,
        help="Sumber integrasi data (API/CSV/Legacy).",
    )

    external_system = fields.Char(
        string="External System",
        tracking=True,
        help="Nama sistem eksternal (mis. FleetWise, ERP lama, vendor portal).",
    )

    external_id = fields.Char(
        string="External ID",
        index=True,
        tracking=True,
        help="ID unik record di sistem eksternal (string).",
    )

    external_ref = fields.Char(
        string="External Reference",
        index=True,
        tracking=True,
        help="Reference tambahan dari sistem eksternal (kode, nomor vendor, dsb).",
    )

    sync_state = fields.Selection(
        [
            ("new", "New"),
            ("synced", "Synced"),
            ("pending", "Pending"),
            ("error", "Error"),
            ("ignored", "Ignored"),
        ],
        string="Sync State",
        default="new",
        index=True,
        tracking=True,
    )

    last_sync_at = fields.Datetime(
        string="Last Sync At",
        tracking=True,
        readonly=True,
    )

    last_sync_message = fields.Text(
        string="Last Sync Message",
        readonly=True,
        help="Catatan terakhir saat sync (error/hasil).",
    )

    last_payload_json = fields.Text(
        string="Last Payload (JSON)",
        readonly=True,
        help="Payload terakhir yang diterima/dikirim (untuk audit).",
    )

    payload_hash = fields.Char(
        string="Payload Hash",
        readonly=True,
        index=True,
        help="Hash payload terakhir untuk deteksi perubahan.",
    )



    def _integration_require_manager(self):
        """Protect public RPC helpers that write integration audit/sync fields."""
        if self.env.su or self.env.context.get("fleetone_integration_internal"):
            return True
        if not self.env.user.has_group("fleetone_base.group_fleetone_manager"):
            raise AccessError(_("Only a FleetOne Manager can run vendor integration write operations."))
        return True

    # -------------------------------------------------------------------------
    # Safe field utilities
    # -------------------------------------------------------------------------
    def _field_exists(self, field_name):
        self.ensure_one()
        return bool(self._fields.get(field_name))

    def _safe_get(self, field_name, default=None):
        """
        Ambil nilai field jika field ada; kalau tidak ada, return default.
        """
        self.ensure_one()
        if not field_name:
            return default
        if not self._fields.get(field_name):
            return default
        return self[field_name]

    def _safe_set(self, field_name, value):
        """
        Set nilai field hanya jika field ada pada model.
        """
        self.ensure_one()
        if not field_name:
            return False
        if not self._fields.get(field_name):
            return False
        self[field_name] = value
        return True

    def _first_existing_field(self, record, candidates):
        """
        Return nama field pertama yang tersedia pada record berdasarkan urutan prioritas.
        """
        record.ensure_one()
        for fname in candidates or []:
            if record._fields.get(fname):
                return fname
        return None

    # -------------------------------------------------------------------------
    # Safe partner utilities (penting: jangan hard-depend ke partner.mobile)
    # -------------------------------------------------------------------------
    def _partner_get(self, partner, candidates, default=None):
        """
        Get nilai dari res.partner untuk field yang tersedia.
        contoh candidates: ("mobile", "mobile_phone", "phone")
        """
        partner.ensure_one()
        fname = self._first_existing_field(partner, candidates)
        if not fname:
            return default
        return partner[fname]

    def _partner_set(self, partner, candidates, value):
        """
        Set nilai ke res.partner pada field pertama yang tersedia.
        """
        partner.ensure_one()
        fname = self._first_existing_field(partner, candidates)
        if not fname:
            return False
        partner[fname] = value
        return True

    # -------------------------------------------------------------------------
    # Payload helpers
    # -------------------------------------------------------------------------
    def _normalize_payload(self, payload):
        """
        Pastikan payload dict; kalau string, coba parse JSON.
        """
        if payload is None:
            return {}
        if isinstance(payload, dict):
            return payload
        if isinstance(payload, str):
            payload = payload.strip()
            if not payload:
                return {}
            try:
                return json.loads(payload)
            except Exception:
                raise ValidationError(_("Invalid JSON payload."))
        raise ValidationError(_("Payload must be a dict or a JSON string."))

    def _payload_to_hash(self, payload_dict):
        """
        Hash stabil untuk payload agar bisa deteksi perubahan.
        """
        stable = json.dumps(payload_dict or {}, sort_keys=True, ensure_ascii=False)
        return hashlib.sha256(stable.encode("utf-8")).hexdigest()

    # -------------------------------------------------------------------------
    # Mapping hooks (override di model turunan)
    # -------------------------------------------------------------------------
    def _integration_export_mapping(self):
        """
        Override di model turunan.
        Return dict: { "external_key": "local_field_name" } atau callable.
        """
        return {}

    def _integration_import_mapping(self):
        """
        Override di model turunan.
        Return dict: { "local_field_name": "external_key" } atau callable.
        """
        return {}

    # -------------------------------------------------------------------------
    # Export / Import core
    # -------------------------------------------------------------------------
    def integration_prepare_export_payload(self):
        """
        Siapkan payload export berdasarkan mapping.
        Aman: hanya ambil field yang memang ada.
        """
        self.ensure_one()
        self._integration_require_manager()
        mapping = self._integration_export_mapping() or {}
        payload = {}

        for ext_key, local in mapping.items():
            if callable(local):
                payload[ext_key] = local(self)
                continue
            payload[ext_key] = self._safe_get(local)

        # Audit payload
        payload_hash = self._payload_to_hash(payload)
        self.sudo().write(
            {
                "last_payload_json": json.dumps(payload, ensure_ascii=False),
                "payload_hash": payload_hash,
            }
        )
        return payload

    def integration_apply_import_payload(self, payload):
        """
        Apply payload import ke record ini.
        Aman: hanya set field yang ada.
        """
        self.ensure_one()
        self._integration_require_manager()
        payload = self._normalize_payload(payload)
        mapping = self._integration_import_mapping() or {}

        vals = {}
        for local_field, ext_key in mapping.items():
            if callable(ext_key):
                vals[local_field] = ext_key(self, payload)
                continue
            if ext_key in payload:
                # hanya masukkan field yang eksis pada model
                if self._fields.get(local_field):
                    vals[local_field] = payload.get(ext_key)

        if vals:
            self.write(vals)

        payload_hash = self._payload_to_hash(payload)
        self.sudo().write(
            {
                "last_payload_json": json.dumps(payload, ensure_ascii=False),
                "payload_hash": payload_hash,
            }
        )
        return True

    # -------------------------------------------------------------------------
    # Generic sync markers
    # -------------------------------------------------------------------------
    def integration_mark_synced(self, message=None):
        self.ensure_one()
        self._integration_require_manager()
        self.sudo().write(
            {
                "sync_state": "synced",
                "last_sync_at": fields.Datetime.now(),
                "last_sync_message": message or _("Synced successfully."),
            }
        )
        return True

    def integration_mark_pending(self, message=None):
        self.ensure_one()
        self._integration_require_manager()
        self.sudo().write(
            {
                "sync_state": "pending",
                "last_sync_at": fields.Datetime.now(),
                "last_sync_message": message or _("Pending synchronization."),
            }
        )
        return True

    def integration_mark_error(self, message=None):
        self.ensure_one()
        self._integration_require_manager()
        self.sudo().write(
            {
                "sync_state": "error",
                "last_sync_at": fields.Datetime.now(),
                "last_sync_message": message or _("Synchronization error."),
            }
        )
        return True

