
# -*- coding: utf-8 -*-
# File: models/fleetone_department.py
# Addon: fleetone_base
# Target: Odoo 19 CE
#
# Master "Department" untuk ekosistem FleetOne.
#
# Fungsi:
# - Mengelompokkan unit / biaya / aktivitas per departemen.
# - Dipakai di:
#   * res_company_inherit: fleetone_default_department_id
#   * res_partner_inherit: fleetone_home_department_id
#   * fleet_vehicle_inherit: fleetone_department_id
#   * Modul lain: repair, PM, cost, reporting, dashboard, dsb.
#
# Desain:
# - Mewarisi FleetOneMasterCodeMixin → punya code, name, active, sequence,
#   description, company_id.
# - Tambahan:
#   * department_type: Ops / Maintenance / Admin / Finance / Other
#   * manager_id: penanggung jawab departemen
#   * cost_center_code: referensi ke kode cost center (jika dihubungkan ke akunting)
#   * is_default: penanda default department di company tertentu

from odoo import fields, models, _


class FleetOneDepartment(models.Model):
    _name = "fleetone.department"
    _description = "FleetOne Department"
    _inherit = ["fleetone.master.code.mixin"]  # dari base_mixin.py
    _order = "sequence, code, name"

    # code, name, active, sequence, description, company_id
    # sudah disediakan oleh FleetOneMasterCodeMixin

    department_type = fields.Selection(
        [
            ("operations", "Operations"),
            ("maintenance", "Maintenance / Workshop"),
            ("logistics", "Logistics / Transport"),
            ("admin", "Administration"),
            ("finance", "Finance / Accounting"),
            ("other", "Other"),
        ],
        string="Department Type",
        default="operations",
        required=True,
        help=(
            "Jenis utama departemen, membantu grouping pada laporan biaya "
            "dan alokasi unit (misal: Operations, Maintenance, Finance)."
        ),
    )

    manager_id = fields.Many2one(
        "res.users",
        string="Department Manager",
        help=(
            "User yang menjadi penanggung jawab departemen ini. "
            "Dapat digunakan di notifikasi, approval, atau laporan."
        ),
    )

    cost_center_code = fields.Char(
        string="Cost Center Code",
        help=(
            "Kode cost center yang terkait dengan departemen ini. "
            "Bisa disinkronkan dengan struktur biaya di modul akunting."
        ),
    )

    is_default = fields.Boolean(
        string="Default Department",
        help=(
            "Tandai jika departemen ini adalah default untuk perusahaan "
            "ini (misalnya ketika unit baru dibuat tanpa departemen spesifik)."
        ),
    )

    def get_full_label(self):
        """
        Helper untuk menampilkan label gabungan di report/UI lain.

        Contoh:
        [OPS] Operations - Main Yard (Operations)
        """
        self.ensure_one()
        type_label = dict(self._fields["department_type"].selection).get(
            self.department_type, ""
        )
        if type_label:
            return "[%s] %s (%s)" % (self.code, self.name, type_label)
        return "[%s] %s" % (self.code, self.name)
