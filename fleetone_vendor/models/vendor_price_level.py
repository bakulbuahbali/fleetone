# -*- coding: utf-8 -*-
# Part of FleetOne. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError

class FleetoneVendorPriceLevel(models.Model):
    _name = "fleetone.vendor.price.level"
    _description = "Vendor Price Level"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "sequence, code, name, id"

    # -------------------------------------------------------------------------
    # Core Identity
    # -------------------------------------------------------------------------
    active = fields.Boolean(default=True, tracking=True)

    sequence = fields.Integer(
        default=10,
        tracking=True,
        help="Urutan tampilan pada list & pilihan price level.",
    )

    code = fields.Char(
        required=True,
        index=True,
        tracking=True,
        help="Kode unik skema harga (mis. A, B, C, LAB_STD, dsb).",
    )

    name = fields.Char(
        required=True,
        index=True,
        tracking=True,
        help="Nama skema harga vendor (mis. Standard, Premium, Emergency).",
    )

    description = fields.Text(
        tracking=False,
        help="Catatan/penjelasan internal mengenai skema harga ini.",
    )

    # -------------------------------------------------------------------------
    # Multi-company & Currency
    # -------------------------------------------------------------------------
    company_id = fields.Many2one(
        "res.company",
        string="Company",
        default=lambda self: self.env.company,
        index=True,
        required=True,
        tracking=True,
    )

    currency_id = fields.Many2one(
        "res.currency",
        string="Currency",
        related="company_id.currency_id",
        store=True,
        readonly=True,
    )

    # -------------------------------------------------------------------------
    # Pricing Rules (Simple default scheme)
    # -------------------------------------------------------------------------
    labor_rate = fields.Monetary(
        string="Labor Rate",
        currency_field="currency_id",
        tracking=True,
        help="Tarif standar per jam (atau unit rate) untuk tenaga kerja.",
    )

    parts_markup_percent = fields.Float(
        string="Parts Markup (%)",
        digits=(16, 4),
        tracking=True,
        help="Persentase markup untuk parts/sparepart. Contoh: 10 berarti +10%.",
    )

    min_parts_markup_percent = fields.Float(
        string="Min Markup (%)",
        digits=(16, 4),
        tracking=True,
        help="Batas minimal markup (opsional) untuk mencegah markup terlalu kecil.",
    )

    max_parts_markup_percent = fields.Float(
        string="Max Markup (%)",
        digits=(16, 4),
        tracking=True,
        help="Batas maksimal markup (opsional) untuk mencegah markup terlalu besar.",
    )

    apply_tax = fields.Boolean(
        string="Apply Tax",
        default=False,
        tracking=True,
        help="Jika diaktifkan, skema harga ini menandai bahwa pajak akan diperhitungkan "
             "di proses transaksi (implementasi pajak biasanya ada di modul transaksi/RO/PO).",
    )

    # -------------------------------------------------------------------------
    # Validity window (enterprise-friendly)
    # -------------------------------------------------------------------------
    date_start = fields.Date(
        string="Effective From",
        tracking=True,
        help="Tanggal mulai berlaku (opsional). Kosong berarti selalu berlaku.",
    )

    date_end = fields.Date(
        string="Effective To",
        tracking=True,
        help="Tanggal akhir berlaku (opsional). Kosong berarti tidak ada batas akhir.",
    )

    is_current = fields.Boolean(
        string="Currently Effective",
        compute="_compute_is_current",
        store=False,
        help="Indikasi apakah hari ini berada dalam rentang berlaku.",
    )

    # -------------------------------------------------------------------------
    # Vendor linkage (optional convenience)
    # -------------------------------------------------------------------------
    vendor_ids = fields.One2many(
        "fleetone.vendor",
        "price_level_id",
        string="Vendors",
        readonly=True,
        help="Vendor-vendor yang menggunakan skema price level ini.",
    )

    vendor_count = fields.Integer(
        compute="_compute_vendor_count",
        string="Vendor Count",
    )

    parts_markup_pct = fields.Float(
        string="Parts Markup Compatibility (%)",
        default=0.0,
        tracking=True,
        digits=(16, 4),
        help="Markup parts dalam persen. Contoh: 15 = markup 15% dari biaya parts.",
    )

    parts_markup_factor = fields.Float(
        string="Parts Markup Factor",
        compute="_compute_parts_markup_factor",
        store=True,
        digits=(16, 6),
        help="Faktor markup = 1 + (Parts Markup (%) / 100).",
    )

    @api.depends("parts_markup_pct")
    def _compute_parts_markup_factor(self):
        for rec in self:
            rec.parts_markup_factor = 1.0 + ((rec.parts_markup_pct or 0.0) / 100.0)


    # -------------------------------------------------------------------------
    # SQL Constraints
    # -------------------------------------------------------------------------
    _price_level_code_company_unique = models.Constraint(
        "UNIQUE (code, company_id)",
        "Kode Price Level harus unik per Company.",
    )

    # -------------------------------------------------------------------------
    # Computes
    # -------------------------------------------------------------------------
    @api.constrains("parts_markup_pct")
    def _check_parts_markup_pct(self):
        for rec in self:
            if rec.parts_markup_pct is not None and rec.parts_markup_pct < 0:
                raise ValidationError(_("Parts Markup (%) cannot be negative."))
            # kalau kamu ingin membatasi maksimal 1000% misalnya, boleh aktifkan:
            # if rec.parts_markup_pct > 1000:
            #     raise ValidationError(_("Parts Markup (%) is too large."))

    @api.depends("vendor_ids")
    def _compute_vendor_count(self):
        for rec in self:
            rec.vendor_count = len(rec.vendor_ids)

    def _compute_is_current(self):
        today = fields.Date.context_today(self)
        for rec in self:
            if rec.date_start and today < rec.date_start:
                rec.is_current = False
            elif rec.date_end and today > rec.date_end:
                rec.is_current = False
            else:
                rec.is_current = True

    # -------------------------------------------------------------------------
    # Constraints
    # -------------------------------------------------------------------------
    @api.constrains("date_start", "date_end")
    def _check_date_range(self):
        for rec in self:
            if rec.date_start and rec.date_end and rec.date_end < rec.date_start:
                raise ValidationError(_("Effective To tidak boleh lebih kecil dari Effective From."))

    @api.constrains("parts_markup_percent", "min_parts_markup_percent", "max_parts_markup_percent")
    def _check_markup_bounds(self):
        for rec in self:
            # Optional bounds consistency
            if rec.min_parts_markup_percent and rec.max_parts_markup_percent:
                if rec.max_parts_markup_percent < rec.min_parts_markup_percent:
                    raise ValidationError(_("Max Markup (%) tidak boleh lebih kecil dari Min Markup (%)."))

            # If bounds set, enforce parts_markup_percent in bounds
            if rec.min_parts_markup_percent and rec.parts_markup_percent < rec.min_parts_markup_percent:
                raise ValidationError(_("Parts Markup (%) lebih kecil dari Min Markup (%)."))
            if rec.max_parts_markup_percent and rec.parts_markup_percent > rec.max_parts_markup_percent:
                raise ValidationError(_("Parts Markup (%) lebih besar dari Max Markup (%)."))

            # Practical guardrails
            if rec.parts_markup_percent < -100.0:
                raise ValidationError(_("Parts Markup (%) tidak boleh kurang dari -100%."))

    @api.constrains("labor_rate")
    def _check_labor_rate(self):
        for rec in self:
            if rec.labor_rate and rec.labor_rate < 0:
                raise ValidationError(_("Labor Rate tidak boleh negatif."))

    # -------------------------------------------------------------------------
    # Display / Name
    # -------------------------------------------------------------------------
    def name_get(self):
        result = []
        for rec in self:
            parts = []
            if rec.code:
                parts.append("[%s]" % rec.code)
            parts.append(rec.name or "")
            # Optional quick hints
            hints = []
            if rec.labor_rate:
                hints.append(_("Labor: %s") % (rec.currency_id.symbol and f"{rec.currency_id.symbol}{rec.labor_rate:,.2f}" or f"{rec.labor_rate:,.2f}"))
            if rec.parts_markup_percent:
                hints.append(_("Parts: %s%%") % (rec.parts_markup_percent))
            if hints:
                parts.append(" - " + ", ".join(hints))
            display = " ".join([p for p in parts if p])
            result.append((rec.id, display))
        return result

    # -------------------------------------------------------------------------
    # Public Helpers (used by RO/PO modules later)
    # -------------------------------------------------------------------------
    def _assert_singleton(self):
        if len(self) != 1:
            raise ValidationError(_("Operasi ini membutuhkan satu record Price Level."))

    def compute_parts_sale_price(self, base_cost):
        """
        Hitung harga parts setelah markup berdasarkan base_cost.
        base_cost: float (harga dasar/cost)
        return: float (harga setelah markup)
        """
        self._assert_singleton()
        base_cost = float(base_cost or 0.0)
        if base_cost < 0:
            raise ValidationError(_("Base cost tidak boleh negatif."))

        markup = (self.parts_markup_percent or 0.0) / 100.0
        return base_cost * (1.0 + markup)

    def compute_labor_amount(self, hours):
        """
        Hitung biaya labor berdasarkan jam dan labor_rate default.
        hours: float (jumlah jam)
        return: float (amount)
        """
        self._assert_singleton()
        hours = float(hours or 0.0)
        if hours < 0:
            raise ValidationError(_("Hours tidak boleh negatif."))
        return (self.labor_rate or 0.0) * hours

    # -------------------------------------------------------------------------
    # Business utilities
    # -------------------------------------------------------------------------
    def action_archive(self):
        for rec in self:
            rec.active = False

    def action_unarchive(self):
        for rec in self:
            rec.active = True

