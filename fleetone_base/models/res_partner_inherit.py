
# -*- coding: utf-8 -*-
# File: models/res_partner_inherit.py
# Addon: fleetone_base
# Target: Odoo 19 CE

from odoo import api, fields, models, _


class ResPartner(models.Model):
    """
    Extend res.partner agar bisa berperan sebagai:
    - Vendor perawatan (parts, fuel, outside repair, tire, dsb.)
    - Customer/klien fleet (unit milik customer yang kita rawat)
    - Stakeholder lain di ekosistem FleetOne.

    Konsep diambil dari:
    - Customer Code Table (owner unit eksternal, terms, price level, tax) 
    - Vendor Code Form (vendor parts, vendor outside maintenance, tax rate, dll.) 
    - Terms Code, Price Level, Tax Code (master tabel yang dipakai banyak transaksi). 
    """

    _inherit = "res.partner"

    # ---------------------------------------------------------------------
    # ROLE FLAGS UNTUK FLEETONE
    # ---------------------------------------------------------------------
    fleetone_is_fleet_partner = fields.Boolean(
        string="FleetOne Partner",
        compute="_compute_fleetone_is_fleet_partner",
        store=True,
        help=(
            "Tercentang jika partner ini digunakan di modul FleetOne "
            "sebagai vendor, customer armada, atau pihak terkait lain."
        ),
    )

    # Peran sebagai vendor dalam ekosistem FleetOne
    fleetone_is_parts_vendor = fields.Boolean(
        string="Fleet Parts Vendor",
        help=(
            "Partner ini memasok spare part untuk perawatan armada "
            "(dipakai di Inventory, Purchase, Repair, Tire, Supplies)."
        ),
    )
    fleetone_is_repair_vendor = fields.Boolean(
        string="Outside Repair Vendor",
        help=(
            "Partner ini digunakan untuk pekerjaan perawatan di luar bengkel "
            "internal (Outside Repair di Repair Order)."
        ),
    )
    fleetone_is_fuel_vendor = fields.Boolean(
        string="Fuel / Fluid Vendor",
        help=(
            "Partner ini memasok bahan bakar atau fluid lain yang tercatat "
            "pada Fuel/Fluid dan Inventory (tank, pump, quick receive)."
        ),
    )
    fleetone_is_tire_vendor = fields.Boolean(
        string="Tire Vendor",
        help=(
            "Partner ini memasok ban atau jasa retread/flat repair "
            "(dipakai modul Tires & Repair)."
        ),
    )
    fleetone_is_service_vendor = fields.Boolean(
        string="Service / PM Vendor",
        help=(
            "Partner ini menangani pekerjaan kontrak servis/PM tertentu "
            "secara rutin (kontrak servis, PM outsourcing)."
        ),
    )

    # Peran sebagai customer armada
    fleetone_is_fleet_customer = fields.Boolean(
        string="Fleet Maintenance Customer",
        help=(
            "Partner ini adalah customer yang armadanya kita pelihara "
            "(unit milik customer, billing maintenance eksternal)."
        ),
    )
    fleetone_customer_category = fields.Selection(
        [
            ("internal_dept", "Internal Department/Unit"),
            ("external_fleet", "External Fleet Customer"),
            ("leasing", "Leasing / Rental"),
            ("other", "Other"),
        ],
        string="Fleet Customer Category",
        help=(
            "Kategori customer dari sudut pandang operasi fleet, "
            "membantu grouping dalam reporting dan penentuan tarif."
        ),
    )

    # ---------------------------------------------------------------------
    # PENGATURAN FINANSIAL KHUSUS FLEET (MIRIP Terms, Price Level, Tax Code)
    # Master tabelnya didefinisikan di fleetone_base sebagai:
    # - fleetone.terms.code      (Terms Code Form) 
    # - fleetone.price.level     (Price Level Form)
    # - fleetone.tax.code        (Tax Code Form)
    # ---------------------------------------------------------------------
    fleetone_terms_code_id = fields.Many2one(
        "fleetone.terms.code",
        string="Fleet Terms Code",
        help=(
            "Terms pembayaran khusus transaksi FleetOne (RO, inventory, fuel). "
            "Diadaptasi dari Terms Code yang menyimpan nama terms dan due days."
        ),
    )
    fleetone_price_level_id = fields.Many2one(
        "fleetone.price.level",
        string="Fleet Price Level",
        help=(
            "Price Level (jadwal tarif) untuk customer ini, menyimpan "
            "kombinasi tarif labor dan markup parts untuk pekerjaan "
            "perawatan eksternal, mirip Price Level Form di manual."
        ),
    )
    fleetone_tax_code_id = fields.Many2one(
        "fleetone.tax.code",
        string="Fleet Tax Code",
        help=(
            "Tax Code untuk transaksi FleetOne (Repair Order, Fuel Ticket). "
            "Tax Code dipakai untuk menghitung pajak berdasarkan lokasi "
            "home base unit atau lokasi transaksi."
        ),
    )

    # Tambahan override/shortcut nilai finansial langsung di partner
    fleetone_labor_rate = fields.Monetary(
        string="Default Labor Rate",
        currency_field="currency_id",
        help=(
            "Tarif tenaga kerja default (per jam) untuk vendor/cust ini "
            "ketika digunakan di Repair Order. Bisa diganti per baris RO."
        ),
    )
    fleetone_parts_markup_percent = fields.Float(
        string="Default Parts Markup (%)",
        help=(
            "Markup parts default (dalam persen) ketika melakukan billing "
            "ke customer ini atau ketika vendor ini punya skema khusus."
        ),
        digits=(16, 2),
    )

    # ---------------------------------------------------------------------
    # KAITAN DENGAN MASTER LOKASI/DEPARTEMEN FLEETONE
    # (dipakai di reporting, tracker, contract)
    # ---------------------------------------------------------------------
    fleetone_home_location_id = fields.Many2one(
        "fleetone.location",
        string="Fleet Home Location",
        help=(
            "Lokasi utama partner ini terkait operasi fleet. "
            "Untuk vendor: lokasi bengkel/gudang utama. "
            "Untuk customer: lokasi site utama armada mereka."
        ),
    )
    fleetone_home_department_id = fields.Many2one(
        "fleetone.department",
        string="Fleet Home Department",
        help=(
            "Departemen utama yang terkait partner ini, "
            "misalnya departemen internal pemilik unit atau "
            "departemen yang sering berhubungan dengan vendor."
        ),
    )

    # ---------------------------------------------------------------------
    # INFORMASI TAMBAHAN UNTUK ANALISIS & INTEGRASI
    # ---------------------------------------------------------------------
    fleetone_vendor_rating = fields.Selection(
        [
            ("a", "A - Preferred"),
            ("b", "B - Standard"),
            ("c", "C - Limited"),
        ],
        string="Vendor Rating (Fleet)",
        help=(
            "Klasifikasi kualitas vendor untuk analisis dan rekomendasi "
            "(digunakan modul reporting / ai_predictive)."
        ),
    )
    fleetone_notes = fields.Text(
        string="FleetOne Notes",
        help=(
            "Catatan khusus terkait penggunaan partner ini di modul FleetOne, "
            "misalnya spesialisasi perbaikan, SLA, batasan kontrak, dsb."
        ),
    )

    # Flag bantu untuk cepat filter di proses tertentu
    fleetone_can_receive_ro = fields.Boolean(
        string="Usable on Repair Orders",
        help=(
            "Jika dicentang, partner ini muncul sebagai kandidat vendor "
            "atau customer pada Repair Order (outside repair, billing)."
        ),
        default=True,
    )
    fleetone_can_receive_inventory_po = fields.Boolean(
        string="Usable on Fleet Inventory PO",
        help=(
            "Jika dicentang, partner ini muncul pada PO/Quick Receive "
            "perlengkapan perawatan armada (modul inventory & purchase)."
        ),
        default=True,
    )
    fleetone_can_receive_fuel_tx = fields.Boolean(
        string="Usable on Fuel Purchases",
        help=(
            "Jika dicentang, partner ini muncul sebagai vendor pada "
            "transaksi pembelian fuel/fluid (tank update, quick receive)."
        ),
        default=True,
    )

    # ---------------------------------------------------------------------
    # COMPUTE & HELPERS
    # ---------------------------------------------------------------------
    @api.depends(
        "fleetone_is_parts_vendor",
        "fleetone_is_repair_vendor",
        "fleetone_is_fuel_vendor",
        "fleetone_is_tire_vendor",
        "fleetone_is_service_vendor",
        "fleetone_is_fleet_customer",
    )
    def _compute_fleetone_is_fleet_partner(self):
        for partner in self:
            partner.fleetone_is_fleet_partner = any(
                [
                    partner.fleetone_is_parts_vendor,
                    partner.fleetone_is_repair_vendor,
                    partner.fleetone_is_fuel_vendor,
                    partner.fleetone_is_tire_vendor,
                    partner.fleetone_is_service_vendor,
                    partner.fleetone_is_fleet_customer,
                ]
            )

    @api.model
    def create(self, vals):
        """Sinkronkan peran fleet vendor/customer dengan flag customer/supplier Odoo."""
        partner = super().create(vals)
        partner._fleetone_sync_partner_roles()
        return partner

    def write(self, vals):
        res = super().write(vals)
        self._fleetone_sync_partner_roles()
        return res

    def _fleetone_sync_partner_roles(self):
        """Set customer_rank / supplier_rank ketika dipakai di FleetOne.

        - Jika partner berperan sebagai vendor (parts/repair/fuel/tire/service),
          pastikan supplier_rank > 0.
        - Jika partner berperan sebagai fleet customer, pastikan customer_rank > 0.
        """
        for partner in self:
            # Update supplier_rank
            if (
                partner.fleetone_is_parts_vendor
                or partner.fleetone_is_repair_vendor
                or partner.fleetone_is_fuel_vendor
                or partner.fleetone_is_tire_vendor
                or partner.fleetone_is_service_vendor
            ):
                if partner.supplier_rank == 0:
                    super(ResPartner, partner).write({"supplier_rank": 1})

            # Update customer_rank
            if partner.fleetone_is_fleet_customer and partner.customer_rank == 0:
                super(ResPartner, partner).write({"customer_rank": 1})

    # Helper kecil untuk dipanggil modul lain
    def is_fleet_vendor(self):
        """Return recordset partner yang relevan sebagai vendor FleetOne."""
        return self.filtered(
            lambda p: p.fleetone_is_parts_vendor
            or p.fleetone_is_repair_vendor
            or p.fleetone_is_fuel_vendor
            or p.fleetone_is_tire_vendor
            or p.fleetone_is_service_vendor
        )

    def is_fleet_customer(self):
        """Return recordset partner yang berperan sebagai customer fleet."""
        return self.filtered(lambda p: p.fleetone_is_fleet_customer)
