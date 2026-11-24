# -*- coding: utf-8 -*-
# File: models/res_company_inherit.py
# Addon: fleetone_base
# Target: Odoo 19 CE

from odoo import fields, models, _


class ResCompany(models.Model):
    _inherit = "res.company"

    # -------------------------------------------------------------------------
    # GLOBAL FLEETONE FLAGS
    # -------------------------------------------------------------------------
    fleetone_enabled = fields.Boolean(
        string="Use FleetOne for this Company",
        help=(
            "Jika dicentang, perusahaan ini menggunakan FleetOne sebagai "
            "sistem manajemen armada utama. Modul-modul FleetOne lain "
            "dapat memakai flag ini untuk mengaktifkan fitur tertentu."
        ),
        default=True,
    )

    # -------------------------------------------------------------------------
    # DEFAULT MASTER REFERENCES (digunakan lintas modul FleetOne)
    # - Department / Location: dipakai Repair, PM, Trip, Cost Reporting
    # - Cost Code / Contract: dipakai Repair, Cost, Contract, Reporting
    # - PM Group: template default saat unit baru dibuat
    # -------------------------------------------------------------------------
    fleetone_default_department_id = fields.Many2one(
        "fleetone.department",
        string="Default Fleet Department",
        help=(
            "Departemen default untuk unit/RO baru. "
            "Dipakai oleh modul vehicle, repair, cost & reporting "
            "untuk grouping biaya per departemen."
        ),
        copy=False,
    )
    fleetone_default_location_id = fields.Many2one(
        "fleetone.location",
        string="Default Fleet Location",
        help=(
            "Lokasi default untuk unit/RO baru. "
            "Dipakai modul vehicle, tracker, inventory, repair, fuel."
        ),
        copy=False,
    )
    fleetone_default_unit_status_id = fields.Many2one(
        "fleetone.unit.status",
        string="Default Unit Status",
        help=(
            "Status unit default ketika kendaraan baru dibuat "
            "(misal: ACTIVE). Berhubungan dengan PM aktif/non-aktif."
        ),
        copy=False,
    )
    fleetone_default_cost_code_id = fields.Many2one(
        "fleetone.cost.code",
        string="Default Cost Code",
        help=(
            "Cost code default untuk Repair Order yang tidak memiliki "
            "cost code spesifik. Digunakan di modul repair & reporting "
            "untuk mapping biaya ke akun/klasifikasi biaya."
        ),
        copy=False,
    )
    fleetone_default_pm_group_id = fields.Many2one(
        "fleetone.pm.group",
        string="Default PM Group",
        help=(
            "PM Group default saat unit baru dibuat. "
            "Modul fleetone_pm dapat menggunakan ini untuk otomatis "
            "membangun PM schedule dari template group."
        ),
        copy=False,
    )
    fleetone_default_class_id = fields.Many2one(
        "fleetone.class.code",
        string="Default Class Code",
        copy=False,
    )
    fleetone_default_highway_tax_code_id = fields.Many2one(
        "fleetone.highway.tax.code",
        string="Default Highway Tax Code",
        copy=False,
    )
    fleetone_default_tax_code_id = fields.Many2one(
        "fleetone.tax.code",
        string="Default Tax Code",
        copy=False,
    )
    fleetone_default_terms_code_id = fields.Many2one(
        "fleetone.terms.code",
        string="Default Terms Code",
        copy=False,
    )
    fleetone_default_price_level_id = fields.Many2one(
        "fleetone.price.level",
        string="Default Price Level",
        copy=False,
    )

    # fleetone_default_contract_id = fields.Many2one(
    #     "fleetone.contract",
    #     string="Default Operating Contract",
    #     help=(
    #         "Kontrak operasi default (misal: kontrak utama pelanggan besar). "
    #         "Dipakai modul contract, trip & reporting sebagai nilai bawaan."
    #     ),
    #     copy=False,
    # )

    # -------------------------------------------------------------------------
    # USER DEFINED FIELD LABELS UNTUK UNIT / KENDARAAN
    # Mengikuti konsep 'User Defined Fields' di Unit Master pada FleetWise,
    # dengan label yang dikonfigurasi di System Control.
    # -------------------------------------------------------------------------
    fleetone_udf_unit_label_1 = fields.Char(
        string="Unit UDF #1 Label",
        help=(
            "Label untuk kolom User Defined Field #1 pada form Unit/Kendaraan. "
            "Modul fleetone_vehicle akan menampilkan label ini di tab "
            "User Defined Fields."
        ),
        translate=True,
    )
    fleetone_udf_unit_label_2 = fields.Char(
        string="Unit UDF #2 Label",
        help="Label untuk kolom User Defined Field #2 pada form Unit/Kendaraan.",
        translate=True,
    )
    fleetone_udf_unit_label_3 = fields.Char(
        string="Unit UDF #3 Label",
        help="Label untuk kolom User Defined Field #3 pada form Unit/Kendaraan.",
        translate=True,
    )
    fleetone_udf_unit_label_4 = fields.Char(
        string="Unit UDF #4 Label",
        help="Label untuk kolom User Defined Field #4 pada form Unit/Kendaraan.",
        translate=True,
    )
    fleetone_udf_unit_label_5 = fields.Char(
        string="Unit UDF #5 Label",
        help="Label untuk kolom User Defined Field #5 pada form Unit/Kendaraan.",
        translate=True,
    )
    fleetone_udf_unit_label_6 = fields.Char(
        string="Unit UDF #6 Label",
        help="Label untuk kolom User Defined Field #6 pada form Unit/Kendaraan.",
        translate=True,
    )
    fleetone_udf_unit_label_7 = fields.Char(
        string="Unit UDF #7 Label",
        help="Label untuk kolom User Defined Field #7 pada form Unit/Kendaraan.",
        translate=True,
    )
    fleetone_udf_unit_label_8 = fields.Char(
        string="Unit UDF #8 Label",
        help="Label untuk kolom User Defined Field #8 pada form Unit/Kendaraan.",
        translate=True,
    )
    fleetone_udf_unit_label_9 = fields.Char(
        string="Unit UDF #9 Label",
        help="Label untuk kolom User Defined Field #9 pada form Unit/Kendaraan.",
        translate=True,
    )

    # -------------------------------------------------------------------------
    # DEFAULT NOTES / TEXT TEMPLATE UNTUK DOKUMEN OPERASIONAL
    # - Default RO Note: dipanggil dari Repair Order seperti di manual
    #   (System Control -> Default Repair Order Note).
    # - Header/Footer: dipakai di report & cetakan (RO, PM, Fluid, dsb.)
    # -------------------------------------------------------------------------
    fleetone_default_ro_note = fields.Text(
        string="Default Repair Order Note",
        help=(
            "Catatan default yang akan diisikan pada Repair Order baru "
            "oleh modul fleetone_repair. Mirip dengan 'Default RO Note' "
            "di System Control FleetWise."
        ),
        translate=True,
    )
    fleetone_report_header = fields.Char(
        string="Fleet Report Header",
        help=(
            "Judul/tagline khusus yang muncul di header laporan FleetOne "
            "(Unit List, PM Due, Repair Analysis, Fuel/Fluid, dsb.). "
            "Kosongkan untuk menggunakan nama perusahaan standar."
        ),
        translate=True,
    )
    fleetone_report_footer = fields.Text(
        string="Fleet Report Footer",
        help=(
            "Catatan kaki umum untuk semua laporan FleetOne "
            "(misal: informasi kontak workshop, disclaimer, dsb.)."
        ),
        translate=True,
    )

    # -------------------------------------------------------------------------
    # INVENTORY & FUEL/FLUID BRIDGING PREFERENCES (digunakan modul inventory,
    # fuel, fluid, tire, supplies, transfer)
    # -------------------------------------------------------------------------
    fleetone_default_inventory_location_id = fields.Many2one(
        "stock.location",
        string="Default Parts Inventory Location",
        help=(
            "Lokasi gudang default untuk parts perawatan armada. "
            "Dipakai sebagai nilai bawaan di modul fleetone_inventory, "
            "fleetone_repair (pengambilan parts), dan modul Tires/Tools."
        ),
        copy=False,
    )
    fleetone_link_fuel_with_inventory = fields.Boolean(
        string="Link Fuel Tanks with Inventory",
        help=(
            "Jika dicentang, modul fuel/fluid akan mencoba mensinkronkan "
            "tanki bahan bakar dengan stok di Inventory (Quick Receive, "
            "Adjustment, Update Tank, dsb.). Cocok dengan konsep Tank "
            "Code + Inventory pada manual FleetWise."
        ),
        default=False,
    )

    fleetone_enable_fuel_pump_interface = fields.Boolean(
        string="Enable Fuel Pump Interface",
        help=(
            "Aktifkan integrasi impor tiket dari Fuel Pump Interface ke "
            "tabel Fluid/Fuel Ticket, sebagaimana pada modul Fuel Pump "
            "Interface di FleetWise. Modul fleetone_fuel/fluid akan "
            "menghormati flag ini ketika menyediakan menu impor."
        ),
        default=False,
    )

    # -------------------------------------------------------------------------
    # UTILITIES / AUDIT (REPAIR ORDER UPDATE LOGGING, DLL.)
    # Sinkron dengan opsi di System Control -> RO Update Logging, dsb.
    # -------------------------------------------------------------------------
    fleetone_ro_update_logging = fields.Boolean(
        string="Enable RO Update Logging",
        help=(
            "Jika dicentang, modul fleetone_repair akan menulis log detail "
            "setiap perubahan penting pada Repair Order (mirip RO Update "
            "Logging Form di FleetWise) untuk keperluan audit."
        ),
        default=True,
    )

    fleetone_security_group_required = fields.Boolean(
        string="Enforce Fleet Security Groups",
        help=(
            "Jika aktif, modul fleetone_security akan memaksa mapping "
            "user ke group keamanan FleetOne sebelum dapat mengakses "
            "menu-menu FleetOne (mirip konsep Security Group/User di manual)."
        ),
        default=True,
    )

    # -------------------------------------------------------------------------
    # HELPER METHODS
    # -------------------------------------------------------------------------
    def get_fleetone_unit_udf_labels(self):
        """Return dict label UDF unit per company.

        Dipakai di modul fleetone_vehicle untuk men-generate label
        pada tab User Defined Fields secara dinamis.
        """
        self.ensure_one()
        return {
            "udf1": self.fleetone_udf_unit_label_1 or _("User Field 1"),
            "udf2": self.fleetone_udf_unit_label_2 or _("User Field 2"),
            "udf3": self.fleetone_udf_unit_label_3 or _("User Field 3"),
            "udf4": self.fleetone_udf_unit_label_4 or _("User Field 4"),
            "udf5": self.fleetone_udf_unit_label_5 or _("User Field 5"),
            "udf6": self.fleetone_udf_unit_label_6 or _("User Field 6"),
            "udf7": self.fleetone_udf_unit_label_7 or _("User Field 7"),
            "udf8": self.fleetone_udf_unit_label_8 or _("User Field 8"),
            "udf9": self.fleetone_udf_unit_label_9 or _("User Field 9"),
        }

    def get_fleetone_ro_default_note(self):
        """Helper supaya modul lain cukup panggil env.company.get_fleetone_ro_default_note()."""
        self.ensure_one()
        return self.fleetone_default_ro_note or ""
