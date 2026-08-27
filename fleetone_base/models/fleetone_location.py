
# -*- coding: utf-8 -*-
# File: models/fleetone_location.py
# Addon: fleetone_base
# Target: Odoo 19 CE
#
# Master "Location" untuk ekosistem FleetOne.
#
# Fungsi:
# - Menandai lokasi home/base unit (yard, pool, site proyek, dll).
# - Dipakai di:
#   * res_company_inherit: fleetone_default_location_id
#   * res_partner_inherit: fleetone_home_location_id
#   * fleet_vehicle_inherit: fleetone_location_id
#   * Modul lain: tracker, trip/assignment, inventory gudang parts,
#     fuel site, workshop, dashboard & reporting.
#
# Desain:
# - Mewarisi FleetOneMasterCodeMixin → code, name, active, sequence,
#   description, company_id.
# - Tambahan:
#   * location_type  : jenis lokasi (Yard, Workshop, Fuel Site, Office, dsb.)
#   * partner_id     : partner terkait (misal alamat resmi customer/vendor).
#   * street/city/region/state/country : info lokasi untuk reporting.
#   * is_default     : default location untuk company.
#   * flags          : is_workshop, is_fuel_site, is_inventory_location, is_trip_origin/destination.
#   * koordinat GPS  : gps_latitude, gps_longitude (opsional).
#

from odoo import fields, models, _


class FleetOneLocation(models.Model):
    _name = "fleetone.location"
    _description = "FleetOne Location"
    _inherit = ["fleetone.master.code.mixin"]  # dari base_mixin.py
    _order = "sequence, code, name"

    # code, name, active, sequence, description, company_id
    # sudah disediakan oleh FleetOneMasterCodeMixin

    location_type = fields.Selection(
        [
            ("yard", "Yard / Pool"),
            ("workshop", "Workshop / Garage"),
            ("fuel_site", "Fuel Site / Tank"),
            ("office", "Office / Admin"),
            ("customer_site", "Customer Site / Job Site"),
            ("warehouse", "Warehouse / Parts Store"),
            ("other", "Other"),
        ],
        string="Location Type",
        default="yard",
        required=True,
        help=(
            "Jenis utama lokasi. Dipakai untuk filter di laporan, "
            "serta untuk mengarahkan proses (trip origin/destination, "
            "fuel site, workshop, dsb.)."
        ),
    )

    partner_id = fields.Many2one(
        "res.partner",
        string="Related Partner",
        help=(
            "Partner yang terkait dengan lokasi ini (misalnya perusahaan "
            "pemilik site, customer, atau vendor). Alamat partner bisa "
            "digunakan sebagai dasar alamat lokasi."
        ),
    )

    # Informasi alamat (bisa override/beda dengan partner)
    street = fields.Char(string="Street")
    street2 = fields.Char(string="Street 2")
    city = fields.Char(string="City")
    zip = fields.Char(string="ZIP")
    state_id = fields.Many2one("res.country.state", string="State")
    country_id = fields.Many2one("res.country", string="Country")

    is_default = fields.Boolean(
        string="Default Location",
        help=(
            "Tandai jika lokasi ini adalah default untuk perusahaan ini, "
            "misalnya yard utama atau head office untuk armada."
        ),
    )

    # Flags fungsional untuk modul lain
    is_workshop = fields.Boolean(
        string="Workshop Location",
        help=(
            "Jika dicentang, lokasi ini dapat digunakan sebagai workshop/garage "
            "default untuk Repair Order dan PM (fleetone_workshop/fleetone_pm)."
        ),
    )
    is_fuel_site = fields.Boolean(
        string="Fuel / Fluid Site",
        help=(
            "Jika dicentang, lokasi ini dapat digunakan sebagai lokasi pengisian "
            "bahan bakar/fluid (fleetone_fuel/fleetone_fluid), misalnya SPBU internal."
        ),
    )
    is_inventory_location = fields.Boolean(
        string="Inventory Location",
        help=(
            "Jika dicentang, lokasi ini berkaitan dengan lokasi stok di modul "
            "Inventory (stock.location). Dapat dipetakan manual oleh modul "
            "fleetone_inventory."
        ),
    )
    is_trip_origin = fields.Boolean(
        string="Trip Origin",
        help=(
            "Jika dicentang, lokasi ini umum dipakai sebagai titik origin "
            "untuk Trip/Assignment (fleetone_trip/fleetone_assignment)."
        ),
    )
    is_trip_destination = fields.Boolean(
        string="Trip Destination",
        help=(
            "Jika dicentang, lokasi ini umum dipakai sebagai titik destination "
            "untuk Trip/Assignment."
        ),
    )

    # Koordinat opsional untuk integrasi tracker / peta
    gps_latitude = fields.Float(
        string="GPS Latitude",
        digits=(10, 7),
        help="Koordinat latitude lokasi ini (opsional, untuk integrasi peta/tracker).",
    )
    gps_longitude = fields.Float(
        string="GPS Longitude",
        digits=(10, 7),
        help="Koordinat longitude lokasi ini.",
    )

    def get_full_label(self):
        """
        Helper untuk menampilkan label gabungan di report/UI:

        Contoh:
          [YARD1] Main Yard (Yard / Pool - Jakarta)
        """
        self.ensure_one()
        type_label = dict(self._fields["location_type"].selection).get(
            self.location_type, ""
        )
        city = self.city or ""
        base = "[%s] %s" % (self.code, self.name)
        if type_label and city:
            return "%s (%s - %s)" % (base, type_label, city)
        if type_label:
            return "%s (%s)" % (base, type_label)
        if city:
            return "%s (%s)" % (base, city)
        return base
