
# -*- coding: utf-8 -*-
# File: models/fleetone_class_code.py
# Addon: fleetone_base
# Target: Odoo 19 CE
#
# Master "Class Code" untuk mengelompokkan jenis unit (kendaraan / equipment).
# Terinspirasi dari konsep Class / Unit Type di Unit Master FleetWise:
# misalnya LIGHT DUTY, TRAILER, EQUIPMENT, dsb.
#
# Dipakai oleh:
# - field fleetone_class_id di fleet_vehicle_inherit.py
# - laporan biaya per kelas unit
# - analisis lifecycle & PM template per kelas

from odoo import fields, models, _


class FleetOneClassCode(models.Model):
    _name = "fleetone.class.code"
    _description = "FleetOne Unit Class Code"
    _inherit = ["fleetone.master.code.mixin"]  # dari base_mixin.py
    _order = "sequence, code, name"

    # code, name, active, sequence, description, company_id
    # sudah disediakan oleh FleetOneMasterCodeMixin

    class_type = fields.Selection(
        [
            ("vehicle", "Vehicle"),
            ("trailer", "Trailer"),
            ("equipment", "Equipment"),
            ("other", "Other"),
        ],
        string="Class Type",
        default="vehicle",
        required=True,
        help=(
            "Jenis utama dari kelas unit ini. "
            "Digunakan untuk filter di laporan dan untuk pemetaan PM template."
        ),
    )

    default_pm_group_id = fields.Many2one(
        "fleetone.pm.group",
        string="Default PM Group",
        help=(
            "PM Group default yang biasanya digunakan oleh unit di class ini. "
            "Ketika unit baru dibuat dan memilih Class Code ini, "
            "PM Group ini bisa di-set otomatis (jika belum diisi)."
        ),
    )

    default_gvw = fields.Float(
        string="Default GVW",
        help=(
            "GVW (Gross Vehicle Weight) tipikal untuk kelas ini. "
            "Bisa digunakan sebagai nilai awal ketika membuat unit baru."
        ),
    )
    default_axle_count = fields.Integer(
        string="Default Axle Count",
        help="Jumlah axle tipikal unit di kelas ini.",
    )

    is_default = fields.Boolean(
        string="Default Class",
        help=(
            "Tandai jika ini adalah Class Code default yang ingin ditawarkan "
            "saat membuat unit baru ketika tidak ada pilihan lain yang jelas."
        ),
    )

    def get_display_label(self):
        """Helper untuk dipakai di report atau UI lain."""
        self.ensure_one()
        type_label = dict(self._fields["class_type"].selection).get(
            self.class_type, ""
        )
        if type_label:
            return "[%s] %s (%s)" % (self.code, self.name, type_label)
        return "[%s] %s" % (self.code, self.name)
