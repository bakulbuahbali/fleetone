
# -*- coding: utf-8 -*-
# File: models/fleetone_unit_status.py
# Addon: fleetone_base
# Target: Odoo 19 CE
#
# Master "Unit Status" untuk mengelompokkan status unit/kendaraan:
# - ACTIVE
# - OUT OF SERVICE
# - SOLD / DISPOSED
# - RENTAL / DEMO
# dst.
#
# Dipakai oleh:
# - field fleetone_status_id di fleet_vehicle_inherit.py
# - laporan biaya per status
# - logika PM (apakah jadwal PM masih aktif atau tidak)
# - filter di dashboard / reporting

from odoo import fields, models, _


class FleetOneUnitStatus(models.Model):
    _name = "fleetone.unit.status"
    _description = "FleetOne Unit Status"
    _inherit = ["fleetone.master.code.mixin"]  # dari base_mixin.py
    _order = "sequence, code, name"

    # code, name, active, sequence, description, company_id
    # sudah disediakan oleh FleetOneMasterCodeMixin

    status_category = fields.Selection(
        [
            ("active", "Active / In Service"),
            ("out_of_service", "Out of Service"),
            ("sold", "Sold / Disposed"),
            ("rental", "Rental / Demo"),
            ("reserve", "Reserve / Standby"),
            ("other", "Other"),
        ],
        string="Status Category",
        default="active",
        required=True,
        help=(
            "Kategori umum status unit. Dipakai untuk grouping di laporan "
            "dan logika bisnis (misalnya hanya status 'active' yang diperhitungkan "
            "pada PM dan biaya operasional berkala)."
        ),
    )

    pm_active = fields.Boolean(
        string="PM Active",
        default=True,
        help=(
            "Jika dicentang, unit dengan status ini tetap memiliki jadwal PM aktif. "
            "Jika tidak dicentang, modul fleetone_pm dapat mengabaikan unit dengan "
            "status ini (misal: SOLD, DISPOSED, OUT OF SERVICE permanen)."
        ),
    )

    is_operational = fields.Boolean(
        string="Operational Status",
        default=True,
        help=(
            "Tandai jika unit dengan status ini dianggap masih operasional "
            "(bisa dipakai trip/assignment). Jika False, unit dianggap tidak bisa "
            "dipakai dalam assignment/trip normal."
        ),
    )

    is_available = fields.Boolean(
        string="Available for Assignment",
        default=True,
        help=(
            "Menandakan apakah unit dengan status ini boleh dipilih pada "
            "penugasan/trip baru (fleetone_assignment/fleetone_trip). "
            "Misalnya: status ACTIVE → True, OUT OF SERVICE/SOLD → False."
        ),
    )

    color = fields.Integer(
        string="Color Index",
        help=(
            "Index warna (0..11) untuk tampilan status di kanban/list. "
            "Bisa dipakai oleh view untuk memberi warna berbeda per status."
        ),
    )

    show_on_dashboard = fields.Boolean(
        string="Show on Dashboard",
        default=True,
        help=(
            "Jika dicentang, unit dengan status ini akan diperhitungkan di "
            "widget/dashboard FleetOne (fleetone_dashboard). "
            "Jika tidak, akan diabaikan dari ringkasan utama."
        ),
    )

    def get_status_label(self):
        """
        Helper kecil untuk gabungan code + name + kategori,
        misalnya dipakai di report / tooltip.
        """
        self.ensure_one()
        cat_label = dict(self._fields["status_category"].selection).get(
            self.status_category, ""
        )
        if cat_label:
            return "[%s] %s (%s)" % (self.code, self.name, cat_label)
        return "[%s] %s" % (self.code, self.name)
