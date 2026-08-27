
# -*- coding: utf-8 -*-
# File: models/fleetone_tax_code.py
# Addon: fleetone_base
# Target: Odoo 19 CE
#
# Master "Tax Code" untuk ekosistem FleetOne.
#
# Fungsi:
# - Menyimpan konfigurasi pajak untuk transaksi Fleet:
#   * Repair Orders (labor, parts, miscellaneous)
#   * Fuel / Fluid Tickets
#   * Biaya license/permit/fee tertentu
# - Bisa dikaitkan ke unit (fleet_vehicle_inherit) & partner (res_partner_inherit)
#   sebagai default tax code.
#
# Desain:
# - Turunan FleetOneMasterCodeMixin → code, name, active, sequence, description, company_id
# - Tambahan:
#   * tax_scope       : ruang lingkup pajak (repair, fuel, all, dst.)
#   * jurisdiction    : yuridiksi pajak (negara/provinsi/kota)
#   * rate            : persentase pajak
#   * price_includes  : apakah harga sudah termasuk pajak
#   * account_id      : akun pajak / kewajiban (opsional, untuk bridge akunting)
#   * analytic_tag_ids: tag analitik (opsional)
#   * flags apply_to_*: labor, parts, tire, fluid, misc
#

from odoo import fields, models, _


class FleetOneTaxCode(models.Model):
    _name = "fleetone.tax.code"
    _description = "FleetOne Tax Code"
    _inherit = ["fleetone.master.code.mixin"]  # dari base_mixin.py
    _order = "sequence, code, name"

    # code, name, active, sequence, description, company_id
    # sudah disediakan oleh FleetOneMasterCodeMixin

    tax_scope = fields.Selection(
        [
            ("all", "All Fleet Transactions"),
            ("repair", "Repair / Maintenance"),
            ("fuel", "Fuel / Fluid"),
            ("parts", "Parts / Inventory"),
            ("license_fee", "License / Permit / Fee"),
            ("other", "Other"),
        ],
        string="Tax Scope",
        default="all",
        required=True,
        help=(
            "Ruang lingkup utama penggunaan Tax Code ini. "
            "Dipakai untuk filter & defaulting di modul repair, fuel, inventory, dsb."
        ),
    )

    jurisdiction = fields.Char(
        string="Tax Jurisdiction",
        help=(
            "Yuridiksi pajak, misalnya nama negara/provinsi/kota atau kode "
            "pajak lokal (contoh: 'ID-BALI', 'TX-HOUSTON'). "
            "Bisa digunakan di laporan untuk memisahkan pajak antar wilayah."
        ),
    )

    tax_rate = fields.Float(
        string="Tax Rate (%)",
        digits=(16, 4),
        required=True,
        help=(
            "Persentase pajak (dalam %) yang akan diterapkan pada transaksi "
            "FleetOne yang menggunakan Tax Code ini."
        ),
    )

    price_includes_tax = fields.Boolean(
        string="Price Includes Tax",
        help=(
            "Jika dicentang, berarti harga pada transaksi sudah termasuk pajak. "
            "Jika tidak, pajak akan dihitung di atas (add-on). "
            "Implementasi detail bisa ditangani di modul bridge akunting."
        ),
    )

    # Bendera jenis charge apa saja yang dikenakan pajak ini
    apply_to_labor = fields.Boolean(
        string="Apply to Labor",
        default=True,
        help="Tandai jika Tax Code ini diterapkan pada biaya tenaga kerja.",
    )
    apply_to_parts = fields.Boolean(
        string="Apply to Parts",
        default=True,
        help="Tandai jika Tax Code ini diterapkan pada biaya spare part.",
    )
    apply_to_tire = fields.Boolean(
        string="Apply to Tires",
        help="Tandai jika Tax Code ini diterapkan pada biaya ban.",
    )
    apply_to_fluid = fields.Boolean(
        string="Apply to Fuel / Fluid",
        help="Tandai jika Tax Code ini diterapkan pada biaya fuel/fluid.",
    )
    apply_to_misc = fields.Boolean(
        string="Apply to Misc Charges",
        help="Tandai jika Tax Code ini diterapkan pada biaya lain-lain.",
    )

    account_id = fields.Many2one(
        "account.account",
        string="Tax Account",
        help=(
            "Akun kewajiban pajak terkait Tax Code ini. "
            "Digunakan oleh modul integrasi akunting ketika mem-posting "
            "transaksi FleetOne ke jurnal."
        ),
    )

    # analytic_tag_ids = fields.Many2many(
    #     "account.analytic.tag",
    #     string="Analytic Tags",
    #     help=(
    #         "Tag analitik default yang akan dilampirkan ke baris pajak "
    #         "untuk membantu pelacakan biaya/pendapatan per program/proyek."
    #     ),
    # )

    show_on_dashboard = fields.Boolean(
        string="Show on Tax Dashboard",
        default=True,
        help=(
            "Jika dicentang, Tax Code ini muncul di ringkasan pajak "
            "di dashboard / reporting FleetOne."
        ),
    )

    color = fields.Integer(
        string="Color Index",
        help=(
            "Index warna untuk visualisasi Tax Code di grafik / dashboard "
            "(opsional)."
        ),
    )

    def get_full_label(self):
        """
        Helper untuk label di UI / report.

        Contoh:
          [TX01] Tax 11% (Repair / Maintenance)
        """
        self.ensure_one()
        scope_label = dict(self._fields["tax_scope"].selection).get(
            self.tax_scope, ""
        )
        base = "[%s] %s" % (self.code, self.name)
        rate_text = " @ %.4f%%" % self.tax_rate if self.tax_rate else ""
        if scope_label:
            return "%s%s (%s)" % (base, rate_text, scope_label)
        return "%s%s" % (base, rate_text)
