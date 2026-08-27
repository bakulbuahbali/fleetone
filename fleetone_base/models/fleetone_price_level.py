
# -*- coding: utf-8 -*-
# File: models/fleetone_price_level.py
# Addon: fleetone_base
# Target: Odoo 19 CE
#
# Master "Price Level" untuk ekosistem FleetOne.
#
# Fungsi:
# - Menyimpan aturan tarif / harga untuk:
#   * Labor (per jam)
#   * Markup parts
#   * (opsional) markup tire & fluid
# - Biasanya di-assign ke:
#   * Partner (customer)  → fleetone_price_level_id di res_partner_inherit
#   * Unit                → fleetone_price_level_id di fleet_vehicle_inherit
# - Nanti dipakai di modul:
#   * fleetone_repair     : billing RO ke customer
#   * fleetone_cost       : analisis revenue vs cost
#
# Desain:
# - Turunan FleetOneMasterCodeMixin → code, name, active, sequence, description, company_id
# - Bisa juga mewarisi FleetOneDateRangeMixin jika ingin berlaku periode tertentu.
#   Untuk kesederhanaan awal, kita buat field date_start/date_end manual di sini.
#
# Catatan:
# - Model ini menyimpan DEFAULT aturan pricing. Detail per job/line masih bisa
#   diatur di modul lain (misalnya matrix tarif per Class/Department/Contract).

from odoo import api, fields, models, _


class FleetOnePriceLevel(models.Model):
    _name = "fleetone.price.level"
    _description = "FleetOne Price Level"
    _inherit = ["fleetone.master.code.mixin"]  # dari base_mixin.py
    _order = "sequence, code, name"

    # code, name, active, sequence, description, company_id
    # sudah disediakan oleh FleetOneMasterCodeMixin

    level_type = fields.Selection(
        [
            ("customer", "Customer Price Level"),
            ("vendor", "Vendor Price Level"),
            ("both", "Both Customer & Vendor"),
        ],
        string="Level Type",
        default="customer",
        required=True,
        help=(
            "Menandai apakah Price Level ini dipakai untuk billing ke customer, "
            "negosiasi harga dengan vendor, atau keduanya."
        ),
    )

    applies_to = fields.Selection(
        [
            ("repair", "Repair / Maintenance"),
            ("pm", "Preventive Maintenance Only"),
            ("all", "All Fleet Services"),
        ],
        string="Applies To",
        default="repair",
        required=True,
        help=(
            "Area layanan yang menggunakan Price Level ini. "
            "Misalnya hanya untuk Repair, hanya PM, atau semua layanan."
        ),
    )

    # -------------------------------------------------------------------------
    # LABOR RATE
    # -------------------------------------------------------------------------
    labor_rate_mode = fields.Selection(
        [
            ("fixed", "Fixed Rate"),
            ("multiplier", "Multiplier of Standard"),
        ],
        string="Labor Rate Mode",
        default="fixed",
        required=True,
        help=(
            "Cara menentukan tarif labor:\n"
            "- Fixed Rate: tarif/jam tetap dari field labor_rate.\n"
            "- Multiplier: tarif dihitung dari standard_rate * multiplier."
        ),
    )

    labor_rate = fields.Monetary(
        string="Labor Rate",
        currency_field="currency_id",
        help=(
            "Tarif tenaga kerja per jam untuk Price Level ini "
            "(dipakai jika Labor Rate Mode = Fixed)."
        ),
    )

    labor_multiplier = fields.Float(
        string="Labor Multiplier",
        digits=(16, 4),
        help=(
            "Faktor pengali terhadap tarif standard labor perusahaan "
            "(dipakai jika Labor Rate Mode = Multiplier). "
            "Contoh: 1.20 = 120% dari standard rate."
        ),
    )

    # -------------------------------------------------------------------------
    # PARTS / TIRE / FLUID MARKUP
    # -------------------------------------------------------------------------
    parts_pricing_basis = fields.Selection(
        [
            ("cost", "Based on Cost"),
            ("list", "Based on List Price"),
            ("other", "Other"),
        ],
        string="Parts Pricing Basis",
        default="cost",
        required=True,
        help=(
            "Basis perhitungan markup parts:\n"
            "- Cost: markup dari harga modal/cost.\n"
            "- List: markup dari harga list/standard.\n"
            "- Other: basis lain (bisa di-handle modul lain)."
        ),
    )

    parts_markup_percent = fields.Float(
        string="Parts Markup (%)",
        digits=(16, 4),
        help=(
            "Persentase markup untuk parts.\n"
            "Contoh: 35.0000 = 35% di atas basis yang dipilih."
        ),
    )

    tire_markup_percent = fields.Float(
        string="Tire Markup (%)",
        digits=(16, 4),
        help=(
            "Persentase markup khusus untuk ban (tire). "
            "Jika kosong, sistem bisa fallback ke Parts Markup."
        ),
    )

    fluid_markup_percent = fields.Float(
        string="Fluid / Lube Markup (%)",
        digits=(16, 4),
        help=(
            "Persentase markup khusus untuk fluid/oli/pelumas. "
            "Jika kosong, sistem dapat menggunakan Parts Markup sebagai default."
        ),
    )

    min_markup_percent = fields.Float(
        string="Minimum Markup (%)",
        digits=(16, 4),
        help=(
            "Batas bawah markup yang diizinkan untuk transaksi di Price Level ini. "
            "Sistem dapat memberi peringatan jika markup aktual kurang dari ini."
        ),
    )

    max_markup_percent = fields.Float(
        string="Maximum Markup (%)",
        digits=(16, 4),
        help=(
            "Batas atas markup yang diizinkan (misal untuk kontrak regulasi). "
            "Sistem dapat memberi peringatan jika markup aktual melebihi batas ini."
        ),
    )

    # -------------------------------------------------------------------------
    # PERIODE BERLAKU (SIMPLE DATE RANGE)
    # -------------------------------------------------------------------------
    date_start = fields.Date(
        string="Start Date",
        help=(
            "Tanggal mulai berlakunya Price Level ini. "
            "Biarkan kosong jika langsung berlaku."
        ),
    )

    date_end = fields.Date(
        string="End Date",
        help=(
            "Tanggal berakhirnya Price Level ini. "
            "Biarkan kosong jika tidak ada batas akhir."
        ),
    )

    active_range = fields.Boolean(
        string="Active in Date Range",
        compute="_compute_active_range",
        store=True,
        help="True jika hari ini berada di antara Start Date dan End Date.",
    )

    currency_id = fields.Many2one(
        "res.currency",
        string="Currency",
        required=True,
        default=lambda self: self.env.company.currency_id.id,
        help="Mata uang yang digunakan untuk tarif labor di Price Level ini.",
    )

    show_on_pricing_dashboard = fields.Boolean(
        string="Show on Pricing Dashboard",
        default=True,
        help=(
            "Jika dicentang, Price Level ini akan dimasukkan dalam ringkasan "
            "pricing di modul dashboard/reporting."
        ),
    )

    color = fields.Integer(
        string="Color Index",
        help="Index warna untuk visualisasi Price Level di grafik / dashboard.",
    )

    # -------------------------------------------------------------------------
    # COMPUTE & HELPERS
    # -------------------------------------------------------------------------
    @api.depends("date_start", "date_end")
    def _compute_active_range(self):
        today = fields.Date.context_today(self)
        for rec in self:
            if rec.date_start and rec.date_start > today:
                rec.active_range = False
            elif rec.date_end and rec.date_end < today:
                rec.active_range = False
            else:
                rec.active_range = True

    def get_effective_labor_rate(self, standard_rate=None):
        """
        Hitung tarif labor efektif berdasarkan mode dan parameter.

        Args:
            standard_rate (float): tarif standard perusahaan, jika mode=multiplier.

        Return:
            float: tarif labor yang akan digunakan.
        """
        self.ensure_one()
        if self.labor_rate_mode == "fixed":
            return self.labor_rate or 0.0

        # multiplier mode
        if standard_rate is None:
            standard_rate = 0.0
        multiplier = self.labor_multiplier or 1.0
        return (standard_rate or 0.0) * multiplier

    def get_markup_info(self):
        """
        Helper untuk mengambil parameter markup dalam bentuk dict.

        Return example:
            {
                "basis": "cost",
                "parts": 35.0,
                "tire": 30.0,
                "fluid": 25.0,
                "min": 10.0,
                "max": 50.0,
            }
        """
        self.ensure_one()
        return {
            "basis": self.parts_pricing_basis,
            "parts": self.parts_markup_percent or 0.0,
            "tire": self.tire_markup_percent or self.parts_markup_percent or 0.0,
            "fluid": self.fluid_markup_percent or self.parts_markup_percent or 0.0,
            "min": self.min_markup_percent or 0.0,
            "max": self.max_markup_percent or 0.0,
        }

    def get_label_with_scope(self):
        """
        Helper untuk label di UI/Report:

        Contoh:
          [PL01] Standard Retail (Customer, Repair)
        """
        self.ensure_one()
        lt_label = dict(self._fields["level_type"].selection).get(
            self.level_type, ""
        )
        ap_label = dict(self._fields["applies_to"].selection).get(
            self.applies_to, ""
        )
        base = "[%s] %s" % (self.code, self.name)
        if lt_label and ap_label:
            return "%s (%s, %s)" % (base, lt_label, ap_label)
        if lt_label:
            return "%s (%s)" % (base, lt_label)
        if ap_label:
            return "%s (%s)" % (base, ap_label)
        return base
