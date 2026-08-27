
# -*- coding: utf-8 -*-
# File: models/mixins/audit_mixin.py
# Addon: fleetone_base
# Target: Odoo 19 CE
#
# Konsep:
# - Menyediakan mixin generik untuk:
#   * Tracking sumber data (manual, import, mobile, integration, dsb)
#   * Lock / unlock / void record dengan alasan & user
#   * Audit log create / write / unlink ke tabel khusus fleetone.audit.log
# - Terinspirasi dari:
#   * RO Update Logging Form di FleetWise yang mencatat perubahan RO
#     termasuk user yang melakukan update
#   * System Control yang memungkinkan menghidupkan / mematikan logging,
#     buffer & reminder sesuai konfigurasi perusahaan
#
# Catatan:
# - Mixin ini bisa dipakai di semua model transaksi penting:
#   repair, PM, fluid, inventory, trip, contract, dsb. (40 addon FleetOne).
# - Menghindari rekursi audit dengan context key `fleetone_skip_audit`.
# - Menghormati konfigurasi perusahaan jika field konfigurasi tersedia
#   (misal: company.fleetone_audit_enabled, company.fleetone_audit_log_write, dll).

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError


class FleetOneAuditMixin(models.AbstractModel):
    """
    Mixin generik untuk audit & kontrol dokumen.

    Fitur utama:
    - audit_source: asal transaksi (Manual Entry, Import, Integration, Mobile).
    - Lock / Unlock dokumen dengan jejak siapa & kapan.
    - Void (pembatalan) dokumen secara soft-delete, tanpa menghapus data.
    - Otomatis mencatat perubahan ke model fleetone.audit.log
      (create / write / unlink) bila audit diaktifkan di level company.

    Cara pakai di model lain:
    -------------------------
    class FleetRepairOrder(models.Model):
        _name = "fleetone.repair.order"
        _inherit = ["fleetone.audit.mixin", ...]
        ...

    Secara default:
    - Setiap create/write/unlink akan dicek apakah perlu dibuat audit log.
    - Record yang `audit_is_locked = True` tidak bisa diubah/dihapus
      kecuali user punya group "fleetone_base.group_fleetone_audit_manager".
    """

    _name = "fleetone.audit.mixin"
    _description = "FleetOne Audit & Control Mixin"
    _abstract = True

    # -------------------------------------------------------------------------
    # Sumber & catatan audit
    # -------------------------------------------------------------------------
    audit_source = fields.Selection(
        [
            ("manual", "Manual Entry"),
            ("import", "Import / Data Migration"),
            ("integration", "External Integration / API"),
            ("mobile", "Mobile App"),
            ("scheduler", "Scheduled Job"),
            ("system", "System / Internal Process"),
        ],
        string="Audit Source",
        default="manual",
        help=(
            "Menandai asal utama data untuk record ini, misalnya input manual "
            "user back-office, hasil import, API integration, atau mobile app."
        ),
        tracking=True,
    )
    audit_source_ref = fields.Char(
        string="Source Reference",
        help=(
            "Referensi teknis asal transaksi, misalnya nama file import, "
            "ID transaksi eksternal, nomor batch, dll."
        ),
        tracking=True,
    )
    audit_note = fields.Text(
        string="Audit Note",
        help=(
            "Catatan audit bebas, misalnya alasan perubahan data, "
            "nomor tiket, atau referensi internal lainnya."
        ),
        tracking=True,
    )

    # -------------------------------------------------------------------------
    # Lock / Unlock (Read Only Control)
    # -------------------------------------------------------------------------
    audit_is_locked = fields.Boolean(
        string="Locked (Read Only)",
        help=(
            "Jika diaktifkan, record ini dianggap terkunci dan tidak boleh "
            "diubah/dihapus oleh user biasa. Hanya FleetOne Audit Manager "
            "yang boleh mengubah atau membuka kembali lock."
        ),
        readonly=True,
    )
    audit_lock_user_id = fields.Many2one(
        "res.users",
        string="Locked By",
        readonly=True,
    )
    audit_lock_date = fields.Datetime(
        string="Locked On",
        readonly=True,
    )
    audit_lock_reason = fields.Char(
        string="Lock Reason",
        readonly=True,
        help="Alasan bisnis/operasional mengapa record ini dikunci.",
    )

    # -------------------------------------------------------------------------
    # Void (Soft Delete / Cancellation)
    # -------------------------------------------------------------------------
    audit_is_void = fields.Boolean(
        string="Voided",
        help=(
            "Menandai bahwa record ini dibatalkan (void) tetapi tetap disimpan "
            "untuk keperluan audit dan histori."
        ),
        readonly=True,
    )
    audit_void_user_id = fields.Many2one(
        "res.users",
        string="Voided By",
        readonly=True,
    )
    audit_void_date = fields.Datetime(
        string="Voided On",
        readonly=True,
    )
    audit_void_reason = fields.Char(
        string="Void Reason",
        readonly=True,
    )

    # -------------------------------------------------------------------------
    # Link ke log audit
    # -------------------------------------------------------------------------
    audit_log_count = fields.Integer(
        string="Audit Log Count",
        compute="_compute_audit_log_count",
    )

    def _compute_audit_log_count(self):
        """Hitung jumlah log audit untuk setiap record."""
        AuditLog = self.env["fleetone.audit.log"]
        # read_group di atas model + res_id
        groups = AuditLog.read_group(
            [("model", "=", self._name), ("res_id", "in", self.ids)],
            ["res_id"],
            ["res_id"],
        )
        mapping = {g["res_id"]: g["res_id_count"] for g in groups}
        for rec in self:
            rec.audit_log_count = mapping.get(rec.id, 0)

    # -------------------------------------------------------------------------
    # Konfigurasi & helper
    # -------------------------------------------------------------------------
    @api.model
    def _fleetone_audit_company_flag(self, flag_name, default=False):
        """
        Helper aman untuk membaca flag konfigurasi company.

        Tidak melempar error jika field konfigurasi belum ada di res.company.
        """
        company = self.env.company
        return getattr(company, flag_name, default)

    @api.model
    def _fleetone_audit_should_log(self, operation):
        """
        Tentukan apakah perlu menulis audit log untuk operasi tertentu.

        Hierarki:
        - Jika ada `company.fleetone_audit_enabled` dan True -> semua operasi.
        - Jika ada `company.fleetone_audit_log_<op>` -> override per operasi.
          Contoh field yang mungkin ada:
            * fleetone_audit_log_create
            * fleetone_audit_log_write
            * fleetone_audit_log_unlink
        """
        enabled_global = self._fleetone_audit_company_flag(
            "fleetone_audit_enabled", False
        )
        if not enabled_global:
            # cek flag spesifik operasi
            op_flag = "fleetone_audit_log_%s" % operation
            return self._fleetone_audit_company_flag(op_flag, False)
        return True

    def _fleetone_audit_prepare_value(self, field_name, value):
        """
        Normalisasi nilai field agar aman disimpan di fields.Json.

        - Many2one -> {"id": X, "display_name": "..."}
        - One2many/Many2many -> {"ids": [1, 2, 3]}
        - Lainnya -> nilai apa adanya (harus tipe dasar Python).
        """
        field = self._fields.get(field_name)
        if not field:
            return value

        if isinstance(field, fields.Many2one):
            if not value:
                return False
            return {"id": value.id, "display_name": value.display_name}
        if isinstance(field, (fields.One2many, fields.Many2many)):
            return {"ids": value.ids}
        return value

    def _fleetone_audit_log(self, operation, record, changes, message=None):
        """
        Tulis satu baris fleetone.audit.log untuk record tertentu.

        - operation: "create" / "write" / "unlink" / "lock" / "unlock" / "void"
        - changes: dict (akan disimpan ke Json), contoh:
            {
                "field1": {"old": "...", "new": "..."},
                "field2": {"old": 0, "new": 1},
            }
        """
        if self.env.context.get("fleetone_skip_audit"):
            return

        AuditLog = self.env["fleetone.audit.log"].with_context(
            fleetone_skip_audit=True, fleetone_internal_audit_create=True
        ).sudo()

        # Ambil company terkait record jika ada, jika tidak pakai company aktif
        company = (
            record.company_id
            if "company_id" in record._fields and record.company_id
            else self.env.company
        )

        # Cari sumber & referensi jika field ada di model
        source = getattr(record, "audit_source", "manual")
        source_ref = getattr(record, "audit_source_ref", False)

        AuditLog.create(
            {
                "name": message
                or _("Audit: %(op)s on %(model)s #%(id)s")
                % {
                    "op": operation.upper(),
                    "model": record._description or record._name,
                    "id": record.id,
                },
                "company_id": company.id,
                "model": record._name,
                "res_id": record.id,
                "operation": operation,
                "user_id": self.env.user.id,
                "change_values": changes or {},
                "audit_source": source,
                "audit_source_ref": source_ref,
            }
        )

    # -------------------------------------------------------------------------
    # Override Create / Write / Unlink untuk logging & lock protection
    # -------------------------------------------------------------------------
    @api.model_create_multi
    def create(self, vals_list):
        records = super(FleetOneAuditMixin, self).create(vals_list)

        if not self._fleetone_audit_should_log("create"):
            return records

        for rec, vals in zip(records, vals_list):
            # Simpan hanya field yang dikirim pada create
            changes = {}
            for field_name in vals.keys():
                if field_name not in rec._fields:
                    continue
                new_val = self._fleetone_audit_prepare_value(
                    field_name, rec[field_name]
                )
                changes[field_name] = {"old": False, "new": new_val}

            if changes:
                self._fleetone_audit_log("create", rec, changes)

        return records

    def write(self, vals):
        # Proteksi lock: record yang locked hanya bisa diubah oleh audit manager
        locked_records = self.filtered(lambda r: r.audit_is_locked)
        if locked_records:
            if not self.env.user.has_group(
                "fleetone_base.group_fleetone_audit_manager"
            ):
                raise UserError(
                    _(
                        "You cannot modify locked records. "
                        "Please contact a FleetOne Audit Manager."
                    )
                )

        # Ambil nilai lama untuk field yang akan berubah
        audit_needed = self._fleetone_audit_should_log("write")
        old_values = {}
        if audit_needed:
            for rec in self:
                data = {}
                for field_name in vals.keys():
                    if field_name not in rec._fields:
                        continue
                    data[field_name] = self._fleetone_audit_prepare_value(
                        field_name, rec[field_name]
                    )
                old_values[rec.id] = data

        result = super(FleetOneAuditMixin, self).write(vals)

        if audit_needed:
            for rec in self:
                before = old_values.get(rec.id, {})
                after = {}
                for field_name in vals.keys():
                    if field_name not in rec._fields:
                        continue
                    after[field_name] = self._fleetone_audit_prepare_value(
                        field_name, rec[field_name]
                    )

                # Hitung diff saja
                changes = {}
                for fname, old_val in before.items():
                    new_val = after.get(fname)
                    if new_val != old_val:
                        changes[fname] = {"old": old_val, "new": new_val}

                if changes:
                    self._fleetone_audit_log("write", rec, changes)

        return result

    def unlink(self):
        # Proteksi lock & void
        locked_or_void = self.filtered(
            lambda r: r.audit_is_locked or r.audit_is_void
        )
        if locked_or_void and not self.env.user.has_group(
            "fleetone_base.group_fleetone_audit_manager"
        ):
            raise UserError(
                _(
                    "You cannot delete locked or voided records. "
                    "Please contact a FleetOne Audit Manager."
                )
            )

        audit_needed = self._fleetone_audit_should_log("unlink")
        # Backup info sebelum delete untuk log
        backup = {}
        if audit_needed:
            for rec in self:
                backup[rec.id] = {
                    "display_name": rec.display_name,
                }

        result = super(FleetOneAuditMixin, self).unlink()

        if audit_needed:
            # Tidak bisa pakai recordset lagi (sudah terhapus),
            # jadi pakai info backup secara minimal.
            AuditLog = self.env["fleetone.audit.log"].with_context(
                fleetone_skip_audit=True, fleetone_internal_audit_create=True
            ).sudo()
            company = self.env.company
            for rec_id, data in backup.items():
                AuditLog.create(
                    {
                        "name": _(
                            "Audit: DELETE on %s #%s"
                        )
                        % (self._description or self._name, rec_id),
                        "company_id": company.id,
                        "model": self._name,
                        "res_id": rec_id,
                        "operation": "unlink",
                        "user_id": self.env.user.id,
                        "change_values": {
                            "display_name": {
                                "old": data.get("display_name"),
                                "new": False,
                            }
                        },
                        "audit_source": "system",
                    }
                )

        return result

    # -------------------------------------------------------------------------
    # Aksi: View Logs, Lock / Unlock / Void
    # -------------------------------------------------------------------------
    def action_view_audit_logs(self):
        """Action helper untuk membuka log audit dari tombol smart button."""
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Audit Logs"),
            "res_model": "fleetone.audit.log",
            "view_mode": "list,form",
            "target": "current",
            "domain": [
                ("model", "=", self._name),
                ("res_id", "=", self.id),
            ],
            "context": {"default_model": self._name, "default_res_id": self.id},
        }

    def action_lock_record(self, reason=False):
        """Lock record: biasanya dipakai ketika dokumen sudah final/closed."""
        if not self.env.user.has_group(
            "fleetone_base.group_fleetone_audit_manager"
        ):
            raise UserError(
                _("Only FleetOne Audit Managers can lock records.")
            )

        for rec in self:
            if rec.audit_is_locked:
                continue
            vals = {
                "audit_is_locked": True,
                "audit_lock_user_id": self.env.user.id,
                "audit_lock_date": fields.Datetime.now(),
            }
            if reason:
                vals["audit_lock_reason"] = reason
            super(FleetOneAuditMixin, rec).write(vals)

            if self._fleetone_audit_should_log("write"):
                self._fleetone_audit_log(
                    "lock",
                    rec,
                    {"audit_is_locked": {"old": False, "new": True}},
                    message=_("Record locked."),
                )

    def action_unlock_record(self):
        """Unlock record jika diperlukan (dengan jejak audit)."""
        if not self.env.user.has_group(
            "fleetone_base.group_fleetone_audit_manager"
        ):
            raise UserError(
                _("Only FleetOne Audit Managers can unlock records.")
            )

        for rec in self:
            if not rec.audit_is_locked:
                continue
            super(FleetOneAuditMixin, rec).write(
                {
                    "audit_is_locked": False,
                    "audit_lock_user_id": False,
                    "audit_lock_date": False,
                    "audit_lock_reason": False,
                }
            )
            if self._fleetone_audit_should_log("write"):
                self._fleetone_audit_log(
                    "unlock",
                    rec,
                    {"audit_is_locked": {"old": True, "new": False}},
                    message=_("Record unlocked."),
                )

    def action_void_record(self, reason=False):
        """
        Menandai record sebagai void (dibatalkan) tanpa menghapusnya.

        Cocok untuk:
        - Membatalkan transaksi yang sudah pernah terpakai di laporan,
          tetapi tidak boleh dihapus demi jejak audit.
        """
        for rec in self:
            if rec.audit_is_void:
                continue
            vals = {
                "audit_is_void": True,
                "audit_void_user_id": self.env.user.id,
                "audit_void_date": fields.Datetime.now(),
            }
            if reason:
                vals["audit_void_reason"] = reason
            super(FleetOneAuditMixin, rec).write(vals)

            if self._fleetone_audit_should_log("write"):
                self._fleetone_audit_log(
                    "void",
                    rec,
                    {"audit_is_void": {"old": False, "new": True}},
                    message=_("Record voided."),
                )


class FleetOneAuditLog(models.Model):
    """
    Tabel log audit umum FleetOne.

    Menyimpan jejak perubahan penting dari 40 addon FleetOne:
    - Model & res_id yang berubah
    - Operasi (create, write, unlink, lock, unlock, void, dsb.)
    - User & tanggal
    - Delta nilai field dalam bentuk Json (change_values)
    """

    _name = "fleetone.audit.log"
    _description = "FleetOne Audit Log"
    _order = "date desc, id desc"
    _rec_name = "name"

    name = fields.Char(
        string="Description",
        required=True,
        help="Ringkasan singkat peristiwa audit.",
    )
    date = fields.Datetime(
        string="Date",
        default=fields.Datetime.now,
        required=True,
        index=True,
    )
    company_id = fields.Many2one(
        "res.company",
        string="Company",
        required=True,
        default=lambda self: self.env.company.id,
        index=True,
    )

    model = fields.Char(
        string="Model Technical Name",
        required=True,
        index=True,
        help="Nama teknis model (misal: fleetone.repair.order).",
    )
    res_id = fields.Integer(
        string="Record ID",
        required=True,
        index=True,
        help="ID record terkait di model tersebut.",
    )

    operation = fields.Selection(
        [
            ("create", "Create"),
            ("write", "Update"),
            ("unlink", "Delete"),
            ("lock", "Lock"),
            ("unlock", "Unlock"),
            ("void", "Void"),
            ("other", "Other"),
        ],
        string="Operation",
        required=True,
        index=True,
    )

    user_id = fields.Many2one(
        "res.users",
        string="User",
        required=True,
        default=lambda self: self.env.user.id,
        index=True,
    )

    audit_source = fields.Selection(
        [
            ("manual", "Manual Entry"),
            ("import", "Import / Data Migration"),
            ("integration", "External Integration / API"),
            ("mobile", "Mobile App"),
            ("scheduler", "Scheduled Job"),
            ("system", "System / Internal Process"),
        ],
        string="Audit Source",
        default="manual",
    )
    audit_source_ref = fields.Char(
        string="Source Reference",
    )

    change_values = fields.Json(
        string="Changes (Before/After)",
        help=(
            "Detail perubahan field dalam format "
            "{field_name: {old: ..., new: ...}}."
        ),
    )
    message = fields.Text(
        string="Details",
        help="Penjelasan tambahan atau payload teknis jika diperlukan.",
    )

    resource_ref = fields.Reference(
        string="Related Record",
        selection="_selection_target_models",
        help=(
            "Referensi ke record yang terkait. "
            "Gunakan ini untuk cepat membuka dokumen sumber."
        ),
    )

    @api.model_create_multi
    def create(self, vals_list):
        if not self.env.context.get("fleetone_internal_audit_create"):
            raise AccessError(_("Audit logs are created only by FleetOne internal audit services."))
        return super().create(vals_list)

    def write(self, vals):
        raise AccessError(_("FleetOne audit logs are immutable."))

    def unlink(self):
        raise AccessError(_("FleetOne audit logs are immutable."))

    @api.model
    def _selection_target_models(self):
        """Semua model terdaftar bisa jadi target Reference."""
        models = self.env["ir.model"].search([])
        return [(m.model, m.name) for m in models]

    @api.onchange("model", "res_id")
    def _onchange_model_res_id(self):
        """Update resource_ref ketika model/res_id berubah (di UI)."""
        for rec in self:
            if rec.model and rec.res_id:
                rec.resource_ref = "%s,%s" % (rec.model, rec.res_id)
            else:
                rec.resource_ref = False
