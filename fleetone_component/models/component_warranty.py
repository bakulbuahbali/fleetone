# -*- coding: utf-8 -*-
# Part of FleetOne. See LICENSE file for full copyright and licensing details.

from dateutil.relativedelta import relativedelta

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class FleetOneComponentWarranty(models.Model):
    _name = "fleetone.component.warranty"
    _description = "FleetOne Component Warranty Policy"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "sequence, name, id"

    # -------------------------------------------------------------------------
    # Core
    # -------------------------------------------------------------------------
    active = fields.Boolean(
        default=True,
        tracking=True,
        help="Nonaktifkan policy jika sudah tidak digunakan, tanpa menghapus histori pemakaian.",
    )

    sequence = fields.Integer(
        default=10,
        tracking=True,
        help="Urutan tampilan pada dropdown/menu.",
    )

    name = fields.Char(
        string="Warranty Policy Name",
        required=True,
        index="trigram",
        tracking=True,
        translate=True,
        help="Nama policy garansi. Contoh: Standard 12 Months / 100,000 km.",
    )

    code = fields.Char(
        string="Policy Code",
        index=True,
        tracking=True,
        help="Kode singkat policy (opsional). Contoh: STD-12M-100K.",
    )

    description = fields.Text(
        translate=True,
        help="Deskripsi singkat policy garansi (opsional).",
    )

    note = fields.Html(
        string="Internal Note",
        sanitize=True,
        sanitize_overridable=True,
        help="Catatan internal (mis. prosedur klaim, dokumen wajib, pengecualian, dsb.).",
    )

    # -------------------------------------------------------------------------
    # Multi-company
    # -------------------------------------------------------------------------
    company_id = fields.Many2one(
        "res.company",
        string="Company",
        default=lambda self: self.env.company,
        required=True,
        index=True,
        tracking=True,
        help="Company pemilik policy garansi.",
    )

    # Optional: vendor/manufacturer responsible
    partner_id = fields.Many2one(
        "res.partner",
        string="Warranty Provider",
        index=True,
        tracking=True,
        ondelete="set null",
        help="Vendor/manufacturer/partner yang bertanggung jawab atas garansi (opsional).",
    )

    # -------------------------------------------------------------------------
    # Coverage Rules
    # -------------------------------------------------------------------------
    warranty_months = fields.Integer(
        string="Warranty Months",
        default=0,
        tracking=True,
        help="Masa garansi berbasis bulan. 0 berarti tidak digunakan.",
    )

    warranty_km = fields.Integer(
        string="Warranty Limit (km)",
        default=0,
        tracking=True,
        help="Batas garansi berbasis kilometer. 0 berarti tidak digunakan.",
    )

    warranty_hours = fields.Integer(
        string="Warranty Limit (hours)",
        default=0,
        tracking=True,
        help="Batas garansi berbasis jam. 0 berarti tidak digunakan.",
    )

    require_install_date = fields.Boolean(
        string="Require Install Date",
        default=True,
        tracking=True,
        help="Jika aktif, warranty start diharapkan mengikuti tanggal install/registrasi.",
    )

    start_rule = fields.Selection(
        [
            ("install", "Start from Install Date"),
            ("purchase", "Start from Purchase Date"),
            ("delivery", "Start from Delivery Date"),
            ("manual", "Manual Start Date"),
        ],
        string="Warranty Start Rule",
        default="install",
        required=True,
        tracking=True,
        help="Aturan awal garansi. Implementasi detail dapat di-extend oleh modul purchase/inventory.",
    )

    expiry_rule = fields.Selection(
        [
            ("any", "Expire if ANY limit is exceeded (date/km/hours)"),
            ("all", "Expire if ALL provided limits are exceeded"),
            ("date_only", "Date Only"),
            ("km_only", "KM Only"),
            ("hours_only", "Hours Only"),
        ],
        string="Expiry Rule",
        default="any",
        required=True,
        tracking=True,
        help="Logika expired bila lebih dari satu limit dipakai.",
    )

    # -------------------------------------------------------------------------
    # Reminders / Alerts defaults
    # -------------------------------------------------------------------------
    reminder_enabled = fields.Boolean(
        string="Enable Reminder",
        default=True,
        tracking=True,
        help="Jika aktif, sistem dapat membuat activity/reminder sebelum garansi habis.",
    )

    reminder_days_before = fields.Integer(
        string="Days Before Expiry",
        default=30,
        tracking=True,
        help="Berapa hari sebelum warranty end date dibuat reminder (default 30).",
    )

    reminder_km_before = fields.Integer(
        string="KM Before Expiry",
        default=1000,
        tracking=True,
        help="Berapa km sebelum batas km dibuat reminder (default 1000 km).",
    )

    reminder_hours_before = fields.Integer(
        string="Hours Before Expiry",
        default=50,
        tracking=True,
        help="Berapa jam sebelum batas hours dibuat reminder (default 50 jam).",
    )

    reminder_activity_type_id = fields.Many2one(
        "mail.activity.type",
        string="Reminder Activity Type",
        ondelete="set null",
        help="Jenis aktivitas untuk reminder garansi (opsional).",
    )

    reminder_summary = fields.Char(
        string="Reminder Summary",
        default="Warranty Expiry Reminder",
        help="Ringkasan activity saat reminder dibuat (opsional).",
    )

    reminder_note = fields.Html(
        string="Reminder Note",
        sanitize=True,
        sanitize_overridable=True,
        help="Catatan activity saat reminder dibuat (opsional).",
    )

    # -------------------------------------------------------------------------
    # Optional Integration Pointer (safe)
    # -------------------------------------------------------------------------
    linked_document_ref = fields.Reference(
        string="Reference Document",
        selection="_selection_linked_document_ref",
        help="Opsional: tautkan policy ke dokumen tertentu (mis. kontrak vendor/garansi) "
             "tanpa hard-depend ke addon lain.",
    )

    # -------------------------------------------------------------------------
    # Derived / Helpers
    # -------------------------------------------------------------------------
    has_any_limit = fields.Boolean(
        string="Has Any Limit",
        compute="_compute_has_any_limit",
        store=True,
        help="Menandakan policy punya minimal satu limit (months/km/hours).",
    )

    display_name_full = fields.Char(
        string='Full Component Reference',
        compute="_compute_display_name_full",
        store=True,
        index=True,
        help="Nama tampilan gabungan untuk dropdown/search.",
    )

    # -------------------------------------------------------------------------
    # SQL Constraints
    # -------------------------------------------------------------------------
    _fleetone_component_warranty_name_company_uniq = models.Constraint(
        'UNIQUE (company_id, name)',
        'Warranty Policy Name harus unik per Company.',
    )
    _fleetone_component_warranty_code_company_uniq = models.Constraint(
        'UNIQUE (company_id, code)',
        'Warranty Policy Code harus unik per Company.',
    )

    # -------------------------------------------------------------------------
    # Compute
    # -------------------------------------------------------------------------
    @api.depends("warranty_months", "warranty_km", "warranty_hours")
    def _compute_has_any_limit(self):
        for rec in self:
            rec.has_any_limit = bool(
                (rec.warranty_months and rec.warranty_months > 0)
                or (rec.warranty_km and rec.warranty_km > 0)
                or (rec.warranty_hours and rec.warranty_hours > 0)
            )

    @api.depends("code", "name", "warranty_months", "warranty_km", "warranty_hours")
    def _compute_display_name_full(self):
        for rec in self:
            parts = []
            if rec.code:
                parts.append(f"[{rec.code}]")
            parts.append(rec.name or "")
            # Add rule summary
            limits = []
            if rec.warranty_months and rec.warranty_months > 0:
                limits.append(_("%s months") % rec.warranty_months)
            if rec.warranty_km and rec.warranty_km > 0:
                limits.append(_("%s km") % rec.warranty_km)
            if rec.warranty_hours and rec.warranty_hours > 0:
                limits.append(_("%s hours") % rec.warranty_hours)
            if limits:
                parts.append(" / ".join(limits))
            rec.display_name_full = " - ".join([p for p in parts if p]).strip()

    # -------------------------------------------------------------------------
    # Reference selection (safe optional integrations)
    # -------------------------------------------------------------------------
    @api.model
    def _selection_linked_document_ref(self):
        """Return only models guaranteed by this addon and its declared dependencies."""
        return [
            ("fleet.vehicle", "FleetOne Unit"),
            ("maintenance.request", "Maintenance Request"),
            ("stock.picking", "Stock Picking"),
            ("stock.move", "Stock Move"),
            ("res.partner", "Partner"),
        ]

    def name_get(self):
        return [(rec.id, rec.display_name_full or rec.name or "") for rec in self]

    # -------------------------------------------------------------------------
    # Validations
    # -------------------------------------------------------------------------
    @api.constrains("warranty_months", "warranty_km", "warranty_hours")
    def _check_non_negative_limits(self):
        for rec in self:
            if rec.warranty_months is not None and rec.warranty_months < 0:
                raise ValidationError(_("Warranty Months tidak boleh negatif."))
            if rec.warranty_km is not None and rec.warranty_km < 0:
                raise ValidationError(_("Warranty Limit (km) tidak boleh negatif."))
            if rec.warranty_hours is not None and rec.warranty_hours < 0:
                raise ValidationError(_("Warranty Limit (hours) tidak boleh negatif."))

            if (rec.warranty_months or 0) == 0 and (rec.warranty_km or 0) == 0 and (rec.warranty_hours or 0) == 0:
                raise ValidationError(_("Minimal salah satu limit (months/km/hours) harus diisi (> 0)."))

    @api.constrains("reminder_days_before", "reminder_km_before", "reminder_hours_before")
    def _check_non_negative_reminders(self):
        for rec in self:
            if rec.reminder_days_before is not None and rec.reminder_days_before < 0:
                raise ValidationError(_("Days Before Expiry tidak boleh negatif."))
            if rec.reminder_km_before is not None and rec.reminder_km_before < 0:
                raise ValidationError(_("KM Before Expiry tidak boleh negatif."))
            if rec.reminder_hours_before is not None and rec.reminder_hours_before < 0:
                raise ValidationError(_("Hours Before Expiry tidak boleh negatif."))

    # -------------------------------------------------------------------------
    # CRUD Overrides (normalize)
    # -------------------------------------------------------------------------
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get("name"):
                vals["name"] = vals["name"].strip()
            if vals.get("code"):
                vals["code"] = vals["code"].strip()
        return super().create(vals_list)

    def write(self, vals):
        if vals.get("name"):
            vals["name"] = vals["name"].strip()
        if vals.get("code"):
            vals["code"] = vals["code"].strip()
        return super().write(vals)

    # -------------------------------------------------------------------------
    # Helper API - Apply policy to registry (used by wizard or template onchange)
    # -------------------------------------------------------------------------
    def prepare_registry_warranty_vals(self, start_date=None):
        """
        Utility method untuk menghasilkan dict nilai warranty yang bisa langsung di-write ke registry.
        Tidak melakukan write di sini agar aman dipakai oleh wizard/inherit lain.

        :param start_date: date object atau string date; jika None, tidak di-set.
        """
        self.ensure_one()
        vals = {
            "warranty_policy_id": self.id,
            "warranty_months": self.warranty_months or 0,
            "warranty_limit_km": self.warranty_km or 0,
            "warranty_limit_hours": self.warranty_hours or 0,
        }
        if start_date:
            vals["warranty_start_date"] = start_date
        return vals

    # -------------------------------------------------------------------------
    # Helper API - Compute warranty end date for a given start date
    # -------------------------------------------------------------------------
    def compute_end_date(self, start_date):
        """
        Menghitung tanggal akhir garansi berdasarkan start_date dan warranty_months policy.
        Jika months=0, return False.
        """
        self.ensure_one()
        if not start_date or not self.warranty_months or self.warranty_months <= 0:
            return False
        start = fields.Date.to_date(start_date)
        return start + relativedelta(months=self.warranty_months)




