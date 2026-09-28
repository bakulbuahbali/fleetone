
# -*- coding: utf-8 -*-
##############################################################################
# FleetOne (Odoo 19 CE) - fleetone_vendor
# Model: fleetone.vendor.terms
#
# Catatan penting (anti-error Odoo 19):
# - Jangan pakai related ke res.partner.mobile (field bisa tidak ada).
# - Jika butuh kontak vendor, lakukan compute+inverse yang aman dengan cek _fields.
##############################################################################

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class FleetoneVendorTerms(models.Model):
    _name = "fleetone.vendor.terms"
    _description = "FleetOne Vendor Payment Terms"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "sequence, code, name, id"
    _rec_name = "display_name"

    # -------------------------------------------------------------------------
    # Core Identity
    # -------------------------------------------------------------------------
    active = fields.Boolean(default=True, tracking=True)

    sequence = fields.Integer(
        default=10,
        tracking=True,
        help="Urutan tampilan (lebih kecil lebih dulu).",
    )

    code = fields.Char(
        string="Terms Code",
        required=True,
        index=True,
        tracking=True,
        help="Kode unik Terms (contoh: NET30, NET14, COD).",
    )

    name = fields.Char(
        string="Terms Name",
        required=True,
        index=True,
        tracking=True,
        help="Nama Terms yang mudah dibaca (contoh: Net 30 Days).",
    )

    display_name = fields.Char(
        string="Display Name",
        compute="_compute_display_name",
        store=True,
        index=True,
        help="Gabungan Code + Name untuk tampilan.",
    )

    company_id = fields.Many2one(
        "res.company",
        string="Company",
        required=True,
        default=lambda self: self.env.company,
        index=True,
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
    # Terms Configuration
    # -------------------------------------------------------------------------
    terms_type = fields.Selection(
        [
            ("net", "Net Days"),
            ("cod", "Cash on Delivery"),
            ("prepaid", "Prepaid"),
            ("eom", "End of Month"),
            ("custom", "Custom"),
        ],
        string="Type",
        default="net",
        required=True,
        tracking=True,
        help=(
            "Tipe perhitungan jatuh tempo. "
            "Net Days = invoice_date + due_days; "
            "EOM = akhir bulan + due_days; "
            "COD/Prepaid = jatuh tempo hari yang sama."
        ),
    )

    due_days = fields.Integer(
        string="Due Days",
        default=0,
        tracking=True,
        help="Jumlah hari dari tanggal referensi (umumnya tanggal invoice) hingga jatuh tempo.",
    )

    grace_days = fields.Integer(
        string="Grace Days",
        default=0,
        tracking=True,
        help="Hari toleransi (masa tenggang) setelah jatuh tempo sebelum dianggap terlambat.",
    )

    allow_early_payment_discount = fields.Boolean(
        string="Early Payment Discount",
        default=False,
        tracking=True,
        help="Jika aktif, mendukung diskon pembayaran lebih awal.",
    )

    discount_percent = fields.Float(
        string="Discount (%)",
        digits=(16, 4),
        default=0.0,
        tracking=True,
        help="Persentase diskon jika bayar lebih awal.",
    )

    discount_days = fields.Integer(
        string="Discount Days",
        default=0,
        tracking=True,
        help="Batas hari untuk mendapatkan diskon (invoice_date + discount_days).",
    )

    late_fee_percent = fields.Float(
        string="Late Fee (%)",
        digits=(16, 4),
        default=0.0,
        tracking=True,
        help="Persentase denda keterlambatan (opsional, untuk kebijakan internal).",
    )

    late_fee_flat = fields.Monetary(
        string="Late Fee (Flat)",
        currency_field="currency_id",
        default=0.0,
        tracking=True,
        help="Denda keterlambatan nominal tetap (opsional).",
    )

    payment_method = fields.Selection(
        [
            ("bank_transfer", "Bank Transfer"),
            ("cash", "Cash"),
            ("cheque", "Cheque"),
            ("card", "Card"),
            ("virtual_account", "Virtual Account"),
            ("other", "Other"),
        ],
        string="Preferred Payment Method",
        default="bank_transfer",
        tracking=True,
        help="Preferensi metode pembayaran untuk vendor (opsional).",
    )

    notes = fields.Text(
        string="Internal Notes",
        help="Catatan internal terkait Terms vendor.",
    )

    terms_summary = fields.Char(
        string="Summary",
        compute="_compute_terms_summary",
        store=True,
        help="Ringkasan human-readable untuk memudahkan user.",
    )

    # -------------------------------------------------------------------------
    # Constraints
    # -------------------------------------------------------------------------
    _terms_code_company_unique = models.Constraint(
        "UNIQUE (company_id, code)",
        "Terms Code harus unik per company.",
    )

    # -------------------------------------------------------------------------
    # Computes
    # -------------------------------------------------------------------------
    @api.depends("code", "name")
    def _compute_display_name(self):
        for rec in self:
            c = (rec.code or "").strip()
            n = (rec.name or "").strip()
            if c and n:
                rec.display_name = f"[{c}] {n}"
            else:
                rec.display_name = c or n or _("(No Terms)")

    @api.depends(
        "terms_type",
        "due_days",
        "grace_days",
        "allow_early_payment_discount",
        "discount_percent",
        "discount_days",
        "late_fee_percent",
        "late_fee_flat",
    )
    def _compute_terms_summary(self):
        for rec in self:
            parts = []
            t = rec.terms_type

            if t == "cod":
                parts.append(_("COD"))
            elif t == "prepaid":
                parts.append(_("Prepaid"))
            elif t == "eom":
                parts.append(_("EOM"))
            elif t == "custom":
                parts.append(_("Custom"))
            else:
                parts.append(_("Net"))

            if t in ("net", "eom", "custom"):
                parts.append(_("%s days") % (rec.due_days or 0))
            else:
                parts.append(_("due today"))

            if rec.grace_days:
                parts.append(_("grace %s days") % rec.grace_days)

            if rec.allow_early_payment_discount and rec.discount_percent and rec.discount_days:
                parts.append(_("discount %s%% within %s days") % (rec.discount_percent, rec.discount_days))

            if rec.late_fee_percent:
                parts.append(_("late fee %s%%") % rec.late_fee_percent)
            if rec.late_fee_flat:
                parts.append(_("late fee %s%s") % (rec.currency_id.symbol or "", f"{rec.late_fee_flat:,.2f}"))

            rec.terms_summary = ", ".join(parts)

    # -------------------------------------------------------------------------
    # Onchange / Validations
    # -------------------------------------------------------------------------
    @api.constrains("due_days", "grace_days", "discount_days")
    def _check_non_negative_days(self):
        for rec in self:
            if rec.due_days is not None and rec.due_days < 0:
                raise ValidationError(_("Due Days tidak boleh negatif."))
            if rec.grace_days is not None and rec.grace_days < 0:
                raise ValidationError(_("Grace Days tidak boleh negatif."))
            if rec.discount_days is not None and rec.discount_days < 0:
                raise ValidationError(_("Discount Days tidak boleh negatif."))

    @api.constrains("discount_percent")
    def _check_discount_percent(self):
        for rec in self:
            if rec.discount_percent < 0:
                raise ValidationError(_("Discount (%) tidak boleh negatif."))
            if rec.discount_percent > 100:
                raise ValidationError(_("Discount (%) tidak boleh lebih dari 100."))

    @api.onchange("terms_type")
    def _onchange_terms_type_defaults(self):
        for rec in self:
            # Default ringan supaya user cepat isi
            if rec.terms_type in ("cod", "prepaid"):
                rec.due_days = 0
                rec.grace_days = 0
            # EOM biasanya tetap pakai due_days sebagai offset setelah akhir bulan
            # Net/Custom biarkan user tentukan.

    @api.onchange("allow_early_payment_discount")
    def _onchange_early_discount(self):
        for rec in self:
            if not rec.allow_early_payment_discount:
                rec.discount_percent = 0.0
                rec.discount_days = 0

    # -------------------------------------------------------------------------
    # Utilities (business helper)
    # -------------------------------------------------------------------------
    def compute_due_date(self, base_date):
        """
        Hitung tanggal jatuh tempo dari base_date (biasanya invoice_date).
        base_date: datetime.date
        Return: datetime.date (atau False bila base_date kosong)
        """
        self.ensure_one()
        if not base_date:
            return False

        if self.terms_type in ("cod", "prepaid"):
            return base_date

        # Konversi base_date ke date (jaga-jaga)
        base = fields.Date.to_date(base_date)

        if self.terms_type == "eom":
            # End Of Month: ambil hari terakhir bulan base, lalu tambah due_days
            # Cara aman: ke tanggal 1 bulan berikutnya, mundur 1 hari.
            first_next_month = (base.replace(day=1) + fields.Date.delta(days=32)).replace(day=1)
            eom = first_next_month - fields.Date.delta(days=1)
            return eom + fields.Date.delta(days=int(self.due_days or 0))

        # net / custom => base + due_days
        return base + fields.Date.delta(days=int(self.due_days or 0))

    def compute_discount_deadline(self, base_date):
        """
        Hitung deadline diskon pembayaran lebih awal.
        Return date atau False jika diskon tidak aktif.
        """
        self.ensure_one()
        if not base_date or not self.allow_early_payment_discount:
            return False
        if not self.discount_days:
            return False
        base = fields.Date.to_date(base_date)
        return base + fields.Date.delta(days=int(self.discount_days or 0))

    # -------------------------------------------------------------------------
    # UX
    # -------------------------------------------------------------------------
    def name_get(self):
        res = []
        for rec in self:
            # gunakan display_name yang sudah computed
            res.append((rec.id, rec.display_name or rec.name or rec.code))
        return res

