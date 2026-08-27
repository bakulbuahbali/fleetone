
# -*- coding: utf-8 -*-
# File: models/fleetone_pm_group.py
# Addon: fleetone_base
# Target: Odoo 19 CE
#
# Master "PM Group" untuk ekosistem FleetOne.
#
# Konsep:
# - Mengelompokkan unit berdasarkan pola pemeliharaan (Preventive Maintenance).
#   Contoh: LIGHT DUTY, DUMP TRUCK, TRACTOR, TRAILER, EQUIPMENT, dsb.
# - Di manual FleetWise, template PM (PM Group) dipakai untuk membangun
#   jadwal PM unit (Unit PM Schedule) ketika unit di-assign ke group tertentu.
#
# Dipakai oleh:
# - res_company_inherit : fleetone_default_pm_group_id
# - fleet_vehicle_inherit : fleetone_pm_group_id
# - addon fleetone_pm : generator PM schedule & pengaturan interval.
#
# Desain:
# - Turunan FleetOneMasterCodeMixin → code, name, active, sequence, description, company_id
# - Ditambah:
#   * pm_group_type       : jenis unit (vehicle, trailer, equipment, other)
#   * meter_basis         : basis interval utama (miles, hours, days, mixed)
#   * default_*_interval  : interval default (miles, hours, days)
#   * auto_generate_on_unit_create : apakah otomatis generate schedule saat unit baru dibuat
#   * allow_overdue_pm    : apakah unit boleh lewat jatuh tempo sebelum dianggap stop
#   * notes_instruction   : instruksi umum untuk inspeksi PM di group ini

from odoo import api, fields, models, _


class FleetOnePMGroup(models.Model):
    _name = "fleetone.pm.group"
    _description = "FleetOne PM Group"
    _inherit = ["fleetone.master.code.mixin"]  # dari base_mixin.py
    _order = "sequence, code, name"

    # code, name, active, sequence, description, company_id
    # sudah disediakan oleh FleetOneMasterCodeMixin

    pm_group_type = fields.Selection(
        [
            ("vehicle", "Vehicle"),
            ("trailer", "Trailer"),
            ("equipment", "Equipment"),
            ("other", "Other"),
        ],
        string="PM Group Type",
        default="vehicle",
        required=True,
        help=(
            "Jenis unit utama yang menggunakan PM Group ini. "
            "Dipakai untuk filter ketika memilih group pada Unit Master "
            "dan pada laporan PM."
        ),
    )

    meter_basis = fields.Selection(
        [
            ("miles", "Miles / Kilometers"),
            ("hours", "Hours"),
            ("days", "Days / Calendar"),
            ("mixed", "Mixed (Miles & Hours)"),
        ],
        string="Primary Interval Basis",
        default="miles",
        required=True,
        help=(
            "Basis interval utama PM di group ini. "
            "Contoh: untuk kendaraan on-road biasanya berbasis Miles/Km, "
            "sedangkan equipment sering berbasis Hours."
        ),
    )

    # Interval default (boleh kosong, addon fleetone_pm bisa override di detail line)
    default_miles_interval = fields.Integer(
        string="Default Miles/Km Interval",
        help=(
            "Interval default (Miles/Km) untuk item PM di group ini. "
            "Dipakai sebagai nilai awal ketika membuat template PM "
            "di modul fleetone_pm."
        ),
    )
    default_hours_interval = fields.Integer(
        string="Default Hours Interval",
        help=(
            "Interval default (Hours) untuk item PM di group ini. "
            "Cocok untuk equipment atau generator yang berbasis jam kerja."
        ),
    )
    default_days_interval = fields.Integer(
        string="Default Days Interval",
        help=(
            "Interval default (Days) untuk item PM di group ini. "
            "Cocok untuk inspeksi tahunan / bulanan (calendar-based PM)."
        ),
    )

    auto_generate_on_unit_create = fields.Boolean(
        string="Auto-generate PM Schedule on Unit Create",
        default=True,
        help=(
            "Jika dicentang, modul fleetone_pm akan otomatis membuat "
            "jadwal PM unit berdasarkan template group ini ketika "
            "unit baru dibuat atau ketika PM Group diubah."
        ),
    )

    allow_overdue_pm = fields.Boolean(
        string="Allow Overdue PM Operation",
        default=True,
        help=(
            "Jika dicentang, unit masih boleh dioperasikan meskipun ada PM "
            "yang sudah lewat jatuh tempo (overdue). "
            "Jika tidak dicentang, modul lain (trip/assignment) bisa "
            "menggunakan flag ini untuk mencegah penugasan pada unit "
            "dengan PM overdue."
        ),
    )

    notes_instruction = fields.Text(
        string="General PM Instructions",
        help=(
            "Instruksi umum untuk teknisi ketika melakukan PM pada unit "
            "dengan PM Group ini. Misalnya: 'Periksa semua selang rem dan "
            "kebocoran oli', 'Gunakan torque pattern khusus', dsb."
        ),
        translate=True,
    )

    # Flag tambahan untuk integrasi reporting & dashboard
    show_on_pm_dashboard = fields.Boolean(
        string="Show on PM Dashboard",
        default=True,
        help=(
            "Jika dicentang, PM Group ini akan dimasukkan dalam ringkasan "
            "PM di modul fleetone_dashboard."
        ),
    )

    color = fields.Integer(
        string="Color Index",
        help=(
            "Index warna untuk visualisasi PM Group pada dashboard atau "
            "grafik (opsional)."
        ),
    )

    # -------------------------------------------------------------------------
    # HELPERS
    # -------------------------------------------------------------------------
    def get_default_interval_dict(self):
        """
        Helper yang bisa dipakai modul fleetone_pm untuk mengambil
        interval default dalam bentuk dict.

        Return example:
            {
                'basis': 'miles',
                'miles': 5000,
                'hours': 0,
                'days': 0,
            }
        """
        self.ensure_one()
        return {
            "basis": self.meter_basis,
            "miles": self.default_miles_interval or 0,
            "hours": self.default_hours_interval or 0,
            "days": self.default_days_interval or 0,
        }

    @api.model
    def get_default_pm_group_for_type(self, group_type=None):
        """
        Helper untuk mencari PM Group default per jenis unit.
        Dipakai misalnya ketika unit baru dibuat tanpa PM Group eksplisit.

        Prioritas:
        1. PM Group dengan pm_group_type = group_type dan is_default=True (jika kelak ditambah)
        2. PM Group dengan pm_group_type = group_type, sequence terkecil
        3. PM Group apa saja dengan sequence terkecil.
        """
        if group_type:
            rec = self.search(
                [
                    ("pm_group_type", "=", group_type),
                    ("active", "=", True),
                ],
                order="sequence asc, id asc",
                limit=1,
            )
            if rec:
                return rec
        # fallback: group aktif dengan sequence terkecil
        return self.search([("active", "=", True)], order="sequence asc, id asc", limit=1)
