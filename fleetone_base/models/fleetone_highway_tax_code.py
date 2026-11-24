# -*- coding: utf-8 -*-
# File: models/fleetone_highway_tax_code.py
# Addon: fleetone_base
# Target: Odoo 19 CE
#
# Master "Highway / Road Tax Code" untuk ekosistem FleetOne.
#
# Fungsi:
# - Menyimpan konfigurasi pajak jalan / highway tax / road use tax untuk unit.
# - Dipakai di:
#   * fleet_vehicle_inherit : fleetone_highway_tax_code_id (default per unit)
#   * fleetone_contract     : (bisa dipakai di scope biaya kontrak)
#   * fleetone_cost / reporting : analisis biaya pajak jalan per unit/kelas.
#
# Desain:
# - Turunan FleetOneMasterCodeMixin → code, name, active, sequence, description, company_id
# - Tambahan:
#   * tax_type         : jenis pajak (road tax, highway use, toll pass, dsb.)
#   * jurisdiction     : yuridiksi pajak (negara/provinsi/kota)
#   * frequency        : frekuensi penagihan (annual, semi, quarterly, monthly, one-time)
#   * amount           : nilai pajak standar (per unit / per periode)
#   * max_weight_class : batas kelas berat unit (jika relevan)
#   * require_odometer : apakah perhitungan pajak berbasis jarak tempuh
#   * account_id       : akun biaya/kewajiban (opsional, untuk bridging akunting)
#

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class FleetOneHighwayTaxCode(models.Model):
    _name = "fleetone.highway.tax.code"
    _description = "FleetOne Highway / Road Tax Code"
    _inherit = ["fleetone.master.code.mixin"]  # dari base_mixin.py
    _order = "sequence, code, name"

    # code, name, active, sequence, description, company_id
    # sudah disediakan oleh FleetOneMasterCodeMixin

    tax_type = fields.Selection(
        [
            ("road_tax", "Road / Vehicle Registration Tax"),
            ("highway_use", "Highway Use Tax"),
            ("toll_pass", "Toll Pass / Electronic Toll"),
            ("weight_distance", "Weight-Distance Tax"),
            ("other", "Other Highway-related Tax"),
        ],
        string="Highway Tax Type",
        default="road_tax",
        required=True,
        help=(
            "Jenis utama pajak jalan yang diwakili kode ini, misalnya pajak "
            "registrasi kendaraan tahunan, highway use tax, atau sistem toll pass."
        ),
    )

    jurisdiction = fields.Char(
        string="Jurisdiction",
        help=(
            "Yuridiksi pajak, misalnya nama negara/provinsi/kota atau kode "
            "wilayah (contoh: 'ID-BALI', 'ID-JKT', 'TX', 'CA-BC')."
        ),
    )

    frequency = fields.Selection(
        [
            ("one_time", "One-time"),
            ("annual", "Annual"),
            ("semi_annual", "Semi-annual"),
            ("quarterly", "Quarterly"),
            ("monthly", "Monthly"),
            ("other", "Other"),
        ],
        string="Billing Frequency",
        default="annual",
        required=True,
        help=(
            "Frekuensi penagihan / pembayaran pajak jalan ini. "
            "Dipakai untuk perencanaan biaya & reminder di modul lain "
            "(misal tickler/recall/alerts)."
        ),
    )

    currency_id = fields.Many2one(
        "res.currency",
        string="Currency",
        required=True,
        default=lambda self: self.env.company.currency_id.id,
        help="Mata uang yang digunakan untuk nilai pajak ini.",
    )

    standard_amount = fields.Monetary(
        string="Standard Amount",
        currency_field="currency_id",
        help=(
            "Nilai standar pajak jalan per periode (sesuai frekuensi) per unit. "
            "Nilai aktual per unit masih bisa berbeda di modul biaya."
        ),
    )

    max_weight_class = fields.Char(
        string="Max Weight / Class",
        help=(
            "Informasi batas berat / kelas unit yang dicakup kode pajak ini "
            "(misal '≤ 7.5T', 'Class 8', dsb). Hanya informasi referensi, "
            "implementasi detail bisa di modul compliance."
        ),
    )

    require_odometer = fields.Boolean(
        string="Usage-based (Odometer)",
        help=(
            "Tandai jika perhitungan pajak ini berbasis jarak tempuh (miles/km) "
            "atau weight-distance. Modul lain dapat menggunakan flag ini untuk "
            "mengambil data odometer dari unit."
        ),
    )

    account_id = fields.Many2one(
        "account.account",
        string="Tax Expense / Liability Account",
        help=(
            "Akun biaya atau kewajiban terkait pajak jalan ini. "
            "Digunakan oleh modul bridge akunting ketika mem-posting "
            "biaya pajak jalan."
        ),
    )

    show_on_dashboard = fields.Boolean(
        string="Show on Highway Tax Dashboard",
        default=True,
        help=(
            "Jika dicentang, Highway Tax Code ini akan ikut ditampilkan "
            "dalam ringkasan biaya pajak jalan pada dashboard/reporting."
        ),
    )

    color = fields.Integer(
        string="Color Index",
        help="Index warna untuk visualisasi kode pajak jalan di grafik/dashboard.",
    )

    logging_use = fields.Boolean(
        string="Logging Vehicle",
        help="FleetWise Form 2290 logging-vehicle indicator.",
    )
    july_rate = fields.Monetary(
        string="July / Full-Year Rate",
        currency_field="currency_id",
        help="Full-year rate used as the July basis for monthly proration.",
    )
    monthly_rate_ids = fields.One2many(
        "fleetone.highway.tax.monthly.rate",
        "tax_code_id",
        string="Monthly Rates",
        copy=True,
    )
    monthly_rate_count = fields.Integer(
        compute="_compute_monthly_rate_count",
        string="Monthly Rate Count",
    )

    @api.depends("monthly_rate_ids")
    def _compute_monthly_rate_count(self):
        for rec in self:
            rec.monthly_rate_count = len(rec.monthly_rate_ids)

    @api.constrains("standard_amount", "july_rate")
    def _check_nonnegative_tax_rates(self):
        for rec in self:
            if (rec.standard_amount or 0) < 0 or (rec.july_rate or 0) < 0:
                raise ValidationError(_("Highway Tax rates cannot be negative."))

    def action_create_monthly_rates(self):
        """Create/update July-to-June proration exactly once per service month."""
        month_order = ["07", "08", "09", "10", "11", "12", "01", "02", "03", "04", "05", "06"]
        Rate = self.env["fleetone.highway.tax.monthly.rate"]
        for rec in self:
            full_rate = rec.july_rate or rec.standard_amount or 0.0
            existing = {line.service_month: line for line in rec.monthly_rate_ids}
            for index, month in enumerate(month_order):
                remaining = 12 - index
                vals = {
                    "tax_code_id": rec.id,
                    "service_month": month,
                    "month_sequence": index + 1,
                    "remaining_months": remaining,
                    "prorated_amount": rec.currency_id.round(full_rate * remaining / 12.0),
                }
                if month in existing:
                    existing[month].write(vals)
                else:
                    Rate.create(vals)
        return True

    def action_view_monthly_rates(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Monthly Highway Tax Rates"),
            "res_model": "fleetone.highway.tax.monthly.rate",
            "view_mode": "list,form",
            "domain": [("tax_code_id", "=", self.id)],
            "context": {"default_tax_code_id": self.id},
        }

    def get_full_label(self):
        """
        Helper untuk label gabungan di UI / laporan.

        Contoh:
          [HW01] Road Tax Annual (ID-JKT, Annual)
        """
        self.ensure_one()
        type_label = dict(self._fields["tax_type"].selection).get(
            self.tax_type, ""
        )
        freq_label = dict(self._fields["frequency"].selection).get(
            self.frequency, ""
        )
        base = "[%s] %s" % (self.code, self.name)
        parts = []
        if self.jurisdiction:
            parts.append(self.jurisdiction)
        if freq_label:
            parts.append(freq_label)
        if type_label:
            parts.append(type_label)
        if parts:
            return "%s (%s)" % (base, ", ".join(parts))
        return base
