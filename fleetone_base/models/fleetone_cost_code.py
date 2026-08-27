
# -*- coding: utf-8 -*-
# File: models/fleetone_cost_code.py
# Addon: fleetone_base
# Target: Odoo 19 CE
#
# Master "Cost Code" untuk ekosistem FleetOne.
#
# Fungsi:
# - Mengelompokkan biaya perawatan armada per kategori:
#   PM, General Repair, Accident, Tire, Fuel, Oil/Lube, License/Tax, Insurance, dll.
# - Dipakai di:
#   * res_company_inherit : fleetone_default_cost_code_id
#   * fleet_vehicle_inherit : fleetone_cost_code_id (default cost code per unit)
#   * fleetone_repair : cost code per Repair Order / line
#   * fleetone_cost, fleetone_reporting, fleetone_dashboard: analisis biaya.
#
# Desain:
# - Turunan FleetOneMasterCodeMixin → code, name, active, sequence, description, company_id
# - Tambahan:
#   * cost_category     : kategori utama biaya
#   * applies_to_*      : flag jenis transaksi (labor, parts, tire, fluid, misc)
#   * account_id        : akun biaya default (opsional)
#   * analytic_account_id: analytic account / cost center (opsional)
#   * is_warranty       : menandai biaya yang terkait warranty (untuk reporting)
#

from odoo import fields, models, _


class FleetOneCostCode(models.Model):
    _name = "fleetone.cost.code"
    _description = "FleetOne Cost Code"
    _inherit = ["fleetone.master.code.mixin"]  # dari base_mixin.py
    _order = "sequence, code, name"

    # code, name, active, sequence, description, company_id
    # sudah disediakan oleh FleetOneMasterCodeMixin

    cost_category = fields.Selection(
        [
            ("pm", "PM / Scheduled Maintenance"),
            ("repair", "General / Corrective Repair"),
            ("accident", "Accident / Body Repair"),
            ("tire", "Tire / Wheel"),
            ("fuel", "Fuel"),
            ("fluid", "Oil / Fluid / Lubricant"),
            ("inspection", "Inspection / Safety Check"),
            ("license_fee", "License / Permit / Tax"),
            ("insurance", "Insurance"),
            ("misc", "Miscellaneous / Other"),
        ],
        string="Cost Category",
        default="repair",
        required=True,
        help=(
            "Kategori utama untuk kode biaya ini. Dipakai untuk analisis biaya "
            "per kategori (PM vs Repair vs Accident vs Fuel, dll)."
        ),
    )

    applies_to_labor = fields.Boolean(
        string="Applies to Labor",
        default=True,
        help="Tandai jika Cost Code ini digunakan untuk biaya tenaga kerja.",
    )
    applies_to_parts = fields.Boolean(
        string="Applies to Parts",
        default=True,
        help="Tandai jika Cost Code ini digunakan untuk biaya spare part.",
    )
    applies_to_tire = fields.Boolean(
        string="Applies to Tires",
        help="Tandai jika Cost Code ini digunakan untuk biaya ban (tire).",
    )
    applies_to_fluid = fields.Boolean(
        string="Applies to Fluid / Fuel",
        help=(
            "Tandai jika Cost Code ini digunakan untuk biaya fuel/fluid "
            "atau oli/pelumas."
        ),
    )
    applies_to_misc = fields.Boolean(
        string="Applies to Misc Charges",
        help="Tandai jika Cost Code ini digunakan untuk biaya lain-lain.",
    )

    account_id = fields.Many2one(
        "account.account",
        string="Default Expense Account",
        help=(
            "Akun biaya default untuk transaksi dengan Cost Code ini. "
            "Bisa dipakai modul integrasi akunting (fleetone_cost / bridge)."
        ),
    )
    analytic_account_id = fields.Many2one(
        "account.analytic.account",
        string="Analytic Account",
        help=(
            "Analytic account / cost center default untuk biaya dengan Cost "
            "Code ini. Cocok untuk pelacakan biaya per proyek/kontrak."
        ),
    )

    is_warranty = fields.Boolean(
        string="Warranty Related",
        help=(
            "Tandai jika biaya dengan Cost Code ini terkait klaim garansi "
            "atau pekerjaan warranty (untuk keperluan reporting)."
        ),
    )

    show_on_dashboard = fields.Boolean(
        string="Show on Cost Dashboard",
        default=True,
        help=(
            "Jika dicentang, Cost Code ini akan muncul dalam ringkasan biaya "
            "di dashboard FleetOne (fleetone_dashboard)."
        ),
    )

    color = fields.Integer(
        string="Color Index",
        help="Index warna untuk visualisasi kategori biaya di grafik/dashboard.",
    )

    def get_full_label(self):
        """
        Helper untuk menampilkan label gabungan di report/UI lain.

        Contoh:
          [PM] Preventive Maintenance (PM / Scheduled Maintenance)
        """
        self.ensure_one()
        cat_label = dict(self._fields["cost_category"].selection).get(
            self.cost_category, ""
        )
        base = "[%s] %s" % (self.code, self.name)
        if cat_label:
            return "%s (%s)" % (base, cat_label)
        return base
