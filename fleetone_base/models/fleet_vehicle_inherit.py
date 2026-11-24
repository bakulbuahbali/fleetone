# -*- coding: utf-8 -*-
# File: models/fleet_vehicle_inherit.py
# Addon: fleetone_base
# Target: Odoo 19 CE

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError

class FleetVehicle(models.Model):
    """
    Ekstensi model core `fleet.vehicle` agar bisa berperan sebagai
    'Unit Master' FleetOne (kendaraan / equipment / asset tetap).

    Fitur yang dicakup di sini adalah fondasi yang akan dipakai lintas
    modul FleetOne:
    - Identitas unit (Unit ID) terpisah dari license plate.
    - Department, Location, Status, Class, Customer / Owner.
    - Konfigurasi PM Group (template schedule).
    - Info fuel & meter dasar (multi meter hook ke modul meter/fluid).
    - Highway tax info.
    - Acquisition & Disposal.
    - Insurance & Warranty ringkas (detail bisa di modul insurance).
    - User Defined Fields (label di-resolve dari res.company).
    - Notes & hook ke history/repair/docs (diisi penuh oleh modul lain).

    Detail perilaku lanjutan (PM schedule, fluid ticket, RO, tracker,
    inventory, dll.) akan diimplementasikan pada addon spesifik
    (fleetone_pm, fleetone_fluid, fleetone_repair, dst).
    """
    _inherit = "fleet.vehicle"    

    # -------------------------------------------------------------------------
    # IDENTITAS UNIT FLEETONE
    # -------------------------------------------------------------------------
    fleetone_unit_id = fields.Char(
        string="Unit ID",
        help=(
            "Kode unik Unit sesuai konsep Unit Master di FleetWise "
            "(maks. 12 karakter alfanumerik). Berbeda dengan Nomor Polisi. "
            "Dipakai sebagai key utama unit di seluruh modul FleetOne."
        ),
        copy=False,
        index=True,
    )

    _fleetone_unit_company_unique = models.Constraint(
        "UNIQUE (fleetone_unit_id, company_id)",
        "FleetOne Unit ID must be unique per company.",
    )

    fleetone_class_id = fields.Many2one(
        "fleetone.class.code",
        string="Class Code",
        help=(
            "Class Code untuk mengelompokkan jenis kendaraan/equipment "
            "(misal: LIGHT DUTY, TRAILER, EQUIPMENT). Digunakan pada report "
            "biaya per kelas unit dan analisis lifecycle."  # 
        ),
    )

    fleetone_status_id = fields.Many2one(
        "fleetone.unit.status",
        string="Unit Status",
        help=(
            "Status unit (ACTIVE, SOLD, OUT OF SERVICE, dsb.). "
            "Status juga menentukan apakah jadwal PM unit masih aktif "
            "di modul fleetone_pm."  # 
        ),
    )

    # Department & Location → penting untuk laporan biaya per dept/location
    fleetone_department_id = fields.Many2one(
        "fleetone.department",
        string="Department",
        help=(
            "Departemen pemilik/penanggung jawab unit. Digunakan untuk "
            "laporan cost by Department dan pseudo 'internal billing'."
        ),
        index=True,
    )
    fleetone_location_id = fields.Many2one(
        "fleetone.location",
        string='FleetOne Location',
        help=(
            "Lokasi home/base unit. Digunakan pada laporan biaya, tracker, "
            "dan pengelompokan inventory/repair per lokasi."  # 
        ),
        index=True,
    )

    # Owner / Customer (jika unit bukan milik perusahaan)
    fleetone_customer_id = fields.Many2one(
        "res.partner",
        string="Fleet Customer / Owner",
        domain=[("fleetone_is_fleet_customer", "=", True)],
        help=(
            "Owner unit bila bukan milik perusahaan. "
            "Mengacu ke Customer Code Table di FleetWise. "  # 
        ),
    )

    # Vendor pembeli unit (purchase vendor)
    fleetone_purchase_vendor_id = fields.Many2one(
        "res.partner",
        string="Purchase Vendor",
        domain=[("fleetone_is_parts_vendor", "=", True)],
        help=(
            "Vendor yang menjual unit ini ketika dibeli. "
            "Dipakai pada laporan biaya per vendor/kontrak."
        ),
    )

    # -------------------------------------------------------------------------
    # PM GROUP & KONFIGURASI PERAWATAN
    # -------------------------------------------------------------------------
    fleetone_pm_group_id = fields.Many2one(
        "fleetone.pm.group",
        string="PM Group",
        help=(
            "PM Group Code yang menjadi template jadwal PM unit ini "
            "(misal: LIGHT DUTY, DUMP TRUCK, TRACTOR). "
            "Modul fleetone_pm akan membuat Unit PM Schedule dari group ini."  # 
        ),
    )

    # Default Cost/Tax/Terms/Price Level khusus untuk unit ini
    fleetone_cost_code_id = fields.Many2one(
        "fleetone.cost.code",
        string="Default Cost Code",
        help=(
            "Cost Code default untuk Repair Order unit ini "
            "(ACCIDENT, GENERAL REPAIR, PM, ROAD CALL, dll.)."  # 
        ),
    )
    fleetone_tax_code_id = fields.Many2one(
        "fleetone.tax.code",
        string="Default Tax Code",
        help=(
            "Tax Code default untuk unit ini. Digunakan pada Fuel Tickets "
            "dan Repair Order untuk perhitungan pajak berdasarkan home base "
            "unit."  # 
        ),
    )
    fleetone_terms_code_id = fields.Many2one(
        "fleetone.terms.code",
        string="Default Terms Code",
        help=(
            "Terms Code default yang dipakai ketika unit ini ditagihkan "
            "pada customer (jika unit bukan milik perusahaan)."
        ),
    )
    fleetone_price_level_id = fields.Many2one(
        "fleetone.price.level",
        string="Default Price Level",
        help=(
            "Price Level (kombinasi tarif labor & markup parts) default "
            "ketika melakukan billing ke owner unit ini."  # 
        ),
    )

    # Kontrak operasi (misal: kontrak logistik, sewa, proyek)
    # fleetone_contract_id = fields.Many2one(
    #     "fleetone.contract",
    #     string="Operating Contract",
    #     help=(
    #         "Kontrak operasi utama tempat unit ini digunakan. "
    #         "Detail kontrak dikelola di modul fleetone_contract."
    #     ),
    # )

    # -------------------------------------------------------------------------
    # SPESIFIKASI TEKNIS & DIMENSI (mirip tab Specifications) 
    # -------------------------------------------------------------------------
    fleetone_gvw = fields.Float(
        string="GVW",
        help="Gross Vehicle Weight (berat kotor maksimum) unit.",
    )
    fleetone_empty_weight = fields.Float(
        string="Empty Weight",
        help="Berat kosong unit tanpa muatan.",
    )
    fleetone_length = fields.Float(
        string="Length",
        help="Panjang unit (meter atau feet, sesuai kebijakan perusahaan).",
    )
    fleetone_width = fields.Float(
        string="Width",
        help="Lebar unit.",
    )
    fleetone_height = fields.Float(
        string="Height",
        help="Tinggi unit.",
    )
    fleetone_axle_count = fields.Integer(
        string="Axle Count",
        help="Jumlah axle pada unit (untuk tujuan pajak dan spesifikasi).",
    )

    # -------------------------------------------------------------------------
    # FUEL & METERS (hook untuk modul fluid/meter) 
    # -------------------------------------------------------------------------
    fleetone_primary_meter_type = fields.Selection(
        [
            ("odometer", "Odometer (Miles/Km)"),
            ("hours", "Hour Meter"),
            ("other", "Other Meter"),
        ],
        string="Primary Meter Type",
        help=(
            "Jenis meter utama untuk perhitungan PM dan laporan biaya "
            "(odometer, hour meter, atau meter lain)."
        ),
        default="odometer",
    )
    fleetone_hour_meter = fields.Float(
        string="Current Hour Meter",
        help=(
            "Nilai hour meter terkini. History dan penggantian meter "
            "akan dikelola oleh modul fleetone_meter/fluid."
        ),
        digits=(16, 1),
    )
    fleetone_other_meter = fields.Float(
        string="Current Other Meter",
        help=(
            "Meter lain (misal: PTO Hours, engine hours terpisah, dsb.). "
            "Interpretasi detail akan ditetapkan di konfigurasi."
        ),
        digits=(16, 1),
    )
    fleetone_tank_capacity = fields.Float(
        string="Fuel Tank Capacity",
        help=(
            "Kapasitas tanki utama unit. Dipakai untuk validasi volume "
            "pada Fluid Ticket (mis: tiket diwarnai merah jika melebihi "
            "kapasitas tanki)."  # 
        ),
        digits=(16, 2),
    )
    fleetone_expected_mpg_min = fields.Float(
        string="Expected MPG Min",
        help=(
            "Minimum Miles per Gallon atau Km/L yang dianggap wajar. "
            "Dipakai untuk mem-flag tiket fuel yang boros."
        ),
        digits=(16, 2),
    )
    fleetone_expected_mpg_max = fields.Float(
        string="Expected MPG Max",
        help=(
            "Maximum Miles per Gallon atau Km/L yang dianggap wajar. "
            "Nilai di luar range akan di-flag saat posting Fluid Ticket."
        ),
        digits=(16, 2),
    )

    # -------------------------------------------------------------------------
    # HIGHWAY TAX (mirip tab Highway Tax) 
    # -------------------------------------------------------------------------
    fleetone_highway_tax_code_id = fields.Many2one(
        "fleetone.highway.tax.code",
        string="Highway Tax Code",
        help=(
            "Kode pajak jalan yang dipakai untuk kebutuhan laporan "
            "semacam IRS Form 2290 atau regulasi serupa."
        ),
    )
    fleetone_highway_tax_logging = fields.Boolean(
        string="Used for Logging",
        help="Tandai jika unit digunakan untuk logging (kayu) sesuai aturan pajak.",
    )

    # -------------------------------------------------------------------------
    # ACQUISITION & DISPOSAL (tab Acquisition & Disposal) 
    # -------------------------------------------------------------------------
    fleetone_currency_id = fields.Many2one(
        "res.currency",
        string="Fleet Currency",
        related="company_id.currency_id",
        store=True,
        readonly=True,
    )

    fleetone_purchase_date = fields.Date(
        string="Purchase Date",
        help="Tanggal pembelian unit.",
    )
    fleetone_purchase_price = fields.Monetary(
        string="Purchase Price",
        currency_field="fleetone_currency_id",
        help="Harga beli unit (tidak termasuk pajak/biaya lain).",
    )
    fleetone_purchase_odometer = fields.Float(
        string="Odometer at Purchase",
        digits=(16, 1),
        help="Angka odometer pada saat unit dibeli.",
    )

    fleetone_disposal_date = fields.Date(
        string="Disposal / Sold Date",
        help="Tanggal unit dijual atau dipensiunkan.",
    )
    fleetone_disposal_price = fields.Monetary(
        string="Disposal / Sold Price",
        currency_field="fleetone_currency_id",
        help="Harga jual / nilai disposal unit.",
    )
    fleetone_disposal_odometer = fields.Float(
        string="Odometer at Disposal",
        digits=(16, 1),
        help="Angka odometer pada saat unit dijual/dipensiunkan.",
    )
    fleetone_disposal_reason = fields.Char(
        string="Disposal Reason",
        help="Ringkasan alasan unit dijual/dipensiunkan.",
    )

    # -------------------------------------------------------------------------
    # INSURANCE & WARRANTY (tab Insurance and Warranty) 
    # -------------------------------------------------------------------------
    fleetone_insured_value = fields.Monetary(
        string="Insured Value",
        currency_field="fleetone_currency_id",
        help="Nilai pertanggungan utama untuk unit ini.",
    )
    fleetone_insurance_expiry = fields.Date(
        string="Insurance Expiry",
        help=(
            "Tanggal berakhirnya polis asuransi utama. "
            "Detail polis & klaim dikelola di modul fleetone_insurance."
        ),
    )
    fleetone_warranty_start = fields.Date(
        string="Warranty Start",
        help="Tanggal mulai garansi utama unit.",
    )
    fleetone_warranty_end = fields.Date(
        string="Warranty End",
        help="Tanggal berakhirnya garansi utama unit.",
    )
    fleetone_warranty_notes = fields.Text(
        string="Warranty Notes",
        help="Catatan tambahan terkait ketentuan garansi unit.",
    )

    # FleetWise parity: Standard and Extended warranty are independent coverage
    # tiers and may expire by date, odometer, or hour meter.  The legacy
    # fleetone_warranty_* fields above remain intact for backward compatibility.
    fleetone_standard_warranty_start = fields.Date(
        string="Standard Warranty Start",
        help="Tanggal mulai manufacturer/standard warranty.",
    )
    fleetone_standard_warranty_end = fields.Date(
        string="Standard Warranty End",
        help="Tanggal akhir standard warranty (inclusive).",
    )
    fleetone_standard_warranty_odometer_limit = fields.Float(
        string="Standard Warranty Odometer End",
        digits=(16, 1),
        help="Absolute odometer reading at which standard warranty ends.",
    )
    fleetone_standard_warranty_hour_limit = fields.Float(
        string="Standard Warranty Hour End",
        digits=(16, 1),
        help="Absolute hour-meter reading at which standard warranty ends.",
    )
    fleetone_standard_warranty_reference = fields.Char(
        string="Standard Warranty Reference",
        help="Warranty certificate, agreement, or manufacturer reference.",
    )
    fleetone_standard_warranty_terms = fields.Text(
        string="Standard Warranty Terms",
        help="Operational summary of standard warranty terms.",
    )
    fleetone_extended_warranty_start = fields.Date(
        string="Extended Warranty Start",
        help="Tanggal mulai extended warranty.",
    )
    fleetone_extended_warranty_end = fields.Date(
        string="Extended Warranty End",
        help="Tanggal akhir extended warranty (inclusive).",
    )
    fleetone_extended_warranty_odometer_limit = fields.Float(
        string="Extended Warranty Odometer End",
        digits=(16, 1),
        help="Absolute odometer reading at which extended warranty ends.",
    )
    fleetone_extended_warranty_hour_limit = fields.Float(
        string="Extended Warranty Hour End",
        digits=(16, 1),
        help="Absolute hour-meter reading at which extended warranty ends.",
    )
    fleetone_extended_warranty_reference = fields.Char(
        string="Extended Warranty Reference",
        help="Extended warranty contract/certificate reference.",
    )
    fleetone_extended_warranty_terms = fields.Text(
        string="Extended Warranty Terms",
        help="Operational summary of extended warranty terms.",
    )

    # -------------------------------------------------------------------------
    # USER DEFINED FIELDS (tab User Defined Fields) 
    # Label disimpan di res.company (fleetone_default_udf_unit_label_*),
    # di sini hanya nilai per-unit-nya.
    # -------------------------------------------------------------------------
    fleetone_udf_unit_1 = fields.Char(
        string="User Field 1",
        help="User Defined Field #1 untuk unit. Label dinamis dari Perusahaan.",
    )
    fleetone_udf_unit_2 = fields.Char(
        string="User Field 2",
        help="User Defined Field #2 untuk unit.",
    )
    fleetone_udf_unit_3 = fields.Char(
        string="User Field 3",
        help="User Defined Field #3 untuk unit.",
    )
    fleetone_udf_unit_4 = fields.Char(
        string="User Field 4",
        help="User Defined Field #4 untuk unit.",
    )
    fleetone_udf_unit_5 = fields.Char(
        string="User Field 5",
        help="User Defined Field #5 untuk unit.",
    )
    fleetone_udf_unit_6 = fields.Char(
        string="User Field 6",
        help="User Defined Field #6 untuk unit.",
    )
    fleetone_udf_unit_7 = fields.Char(
        string="User Field 7",
        help="User Defined Field #7 untuk unit.",
    )
    fleetone_udf_unit_8 = fields.Char(
        string="User Field 8",
        help="User Defined Field #8 untuk unit.",
    )
    fleetone_udf_unit_9 = fields.Char(
        string="User Field 9",
        help="User Defined Field #9 untuk unit.",
    )

    fleetone_udf_unit_label_1_display = fields.Char(compute="_compute_fleetone_udf_display_labels", string="UDF 1 Label")
    fleetone_udf_unit_label_2_display = fields.Char(compute="_compute_fleetone_udf_display_labels", string="UDF 2 Label")
    fleetone_udf_unit_label_3_display = fields.Char(compute="_compute_fleetone_udf_display_labels", string="UDF 3 Label")
    fleetone_udf_unit_label_4_display = fields.Char(compute="_compute_fleetone_udf_display_labels", string="UDF 4 Label")
    fleetone_udf_unit_label_5_display = fields.Char(compute="_compute_fleetone_udf_display_labels", string="UDF 5 Label")
    fleetone_udf_unit_label_6_display = fields.Char(compute="_compute_fleetone_udf_display_labels", string="UDF 6 Label")
    fleetone_udf_unit_label_7_display = fields.Char(compute="_compute_fleetone_udf_display_labels", string="UDF 7 Label")
    fleetone_udf_unit_label_8_display = fields.Char(compute="_compute_fleetone_udf_display_labels", string="UDF 8 Label")
    fleetone_udf_unit_label_9_display = fields.Char(compute="_compute_fleetone_udf_display_labels", string="UDF 9 Label")

    # -------------------------------------------------------------------------
    # NOTES, HISTORY & DOKUMEN (hook ke modul lain) 
    # -------------------------------------------------------------------------
    fleetone_internal_notes = fields.Text(
        string="FleetOne Notes",
        help=(
            "Catatan internal khusus operasi fleet (beda dengan catatan "
            "standar Odoo). Biasanya berisi hal-hal yang ingin terlihat di "
            "Unit Master tapi tidak di dokumen lain."
        ),
    )

    # Hook ke Repair History (akan diisi penuh di modul fleetone_repair)
    # fleetone_repair_order_ids = fields.One2many(
    #     "fleetone.repair.order",
    #     "vehicle_id",
    #     string="Fleet Repair Orders",
    #     help=(
    #         "Daftar Repair Order FleetOne untuk unit ini. "
    #         "Digunakan untuk tab 'Repair History' dan analisis biaya."
    #     ),
    # )

    # Hook ke dokumen PDF (modul fleetone_documents)
    # fleetone_document_ids = fields.One2many(
    #     "fleetone.unit.document",
    #     "vehicle_id",
    #     string="Fleet Documents",
    #     help=(
    #         "Dokumen PDF / lampiran lain terkait unit ini "
    #         "(accident report, kontrak sewa, foto, dsb.)."
    #     ),
    # )

    # -------------------------------------------------------------------------
    # COMPUTED HELPER
    # -------------------------------------------------------------------------
    fleetone_has_active_pm = fields.Boolean(
        string="Has Active PM Schedule",
        compute="_compute_fleetone_has_active_pm",
        store=True,
        help=(
            "True jika unit memiliki jadwal PM aktif di modul fleetone_pm. "
            "Field ini bisa dipakai sebagai filter di list kendaraan."
        ),
    )

    @api.depends("fleetone_status_id")
    def _compute_fleetone_has_active_pm(self):
        """
        Implementasi awal yang sederhana:
        - Jika status unit menandai PM non-aktif → False.
        - Jika tidak, modul fleetone_pm boleh override/extend compute
          dengan menghitung benar-benar berdasarkan Unit PM Schedule.
        """
        # Di sini kita asumsikan model fleetone.unit.status punya boolean
        # field `pm_active`. Jika model belum tersedia, nilai default True.
        for vehicle in self:
            pm_active = True
            status = vehicle.fleetone_status_id
            if status and hasattr(status, "pm_active"):
                pm_active = bool(status.pm_active)
            vehicle.fleetone_has_active_pm = pm_active

    @api.depends(
        "company_id",
        "company_id.fleetone_udf_unit_label_1",
        "company_id.fleetone_udf_unit_label_2",
        "company_id.fleetone_udf_unit_label_3",
        "company_id.fleetone_udf_unit_label_4",
        "company_id.fleetone_udf_unit_label_5",
        "company_id.fleetone_udf_unit_label_6",
        "company_id.fleetone_udf_unit_label_7",
        "company_id.fleetone_udf_unit_label_8",
        "company_id.fleetone_udf_unit_label_9",
    )
    def _compute_fleetone_udf_display_labels(self):
        for vehicle in self:
            company = vehicle.company_id or self.env.company
            labels = company.get_fleetone_unit_udf_labels()
            for index in range(1, 10):
                vehicle[f"fleetone_udf_unit_label_{index}_display"] = labels[f"udf{index}"]

    # Helper untuk mengambil label UDF dinamis dari company
    def fleetone_get_udf_labels(self):
        """
        Kembalikan dict label UDF untuk digunakan di view atau report.
        Mengambil dari res.company.get_fleetone_unit_udf_labels().
        """
        company = self.env.company
        return company.get_fleetone_unit_udf_labels()


    def fleetone_evaluate_unit_warranty(self, as_of=None, odometer=None, hours=None):
        """Evaluate Unit warranty at explicit repair evidence.

        Returns a deterministic dictionary rather than a boolean so Repair can
        persist an auditable snapshot.  Missing meter evidence never creates a
        false coverage claim; it yields ``review`` when a meter limit exists.
        Legacy warranty dates are used only when the new Standard tier is empty.
        """
        self.ensure_one()
        as_of = fields.Date.to_date(as_of) if as_of else fields.Date.context_today(self)

        def _number(value):
            if value is None or value is False or value == "":
                return None
            return float(value)

        def _positive_limit(value):
            number = _number(value)
            return number if number is not None and number > 0 else None

        current_odometer = _number(odometer)
        current_hours = _number(hours)

        def _tier_payload(prefix, label, legacy=False):
            start = getattr(self, f"fleetone_{prefix}_warranty_start", False)
            end = getattr(self, f"fleetone_{prefix}_warranty_end", False)
            odo_limit = _positive_limit(getattr(self, f"fleetone_{prefix}_warranty_odometer_limit", False))
            hour_limit = _positive_limit(getattr(self, f"fleetone_{prefix}_warranty_hour_limit", False))
            reference = getattr(self, f"fleetone_{prefix}_warranty_reference", False) or ""
            terms = getattr(self, f"fleetone_{prefix}_warranty_terms", False) or ""
            if legacy and not any((start, end, odo_limit, hour_limit, reference, terms)):
                start = self.fleetone_warranty_start
                end = self.fleetone_warranty_end
                terms = self.fleetone_warranty_notes or ""
            configured = any((start, end, odo_limit is not None, hour_limit is not None, reference, terms))
            if not configured:
                return {"tier": prefix, "label": label, "state": "none", "reason": _("Not configured"),
                        "reference": reference, "terms": terms, "start": start, "end": end,
                        "odometer_limit": odo_limit, "hour_limit": hour_limit}
            reasons = []
            review = []
            if start and as_of < start:
                reasons.append(_("coverage starts on %s") % start)
            if end and as_of > end:
                reasons.append(_("date limit %s passed") % end)
            if odo_limit is not None:
                if current_odometer is None:
                    review.append(_("odometer evidence is required (limit %s)") % odo_limit)
                elif current_odometer >= odo_limit:
                    reasons.append(_("odometer limit %s reached") % odo_limit)
            if hour_limit is not None:
                if current_hours is None:
                    review.append(_("hour-meter evidence is required (limit %s)") % hour_limit)
                elif current_hours >= hour_limit:
                    reasons.append(_("hour-meter limit %s reached") % hour_limit)
            state = "expired" if reasons else ("review" if review else "active")
            detail = reasons or review or [_('coverage limits are satisfied')]
            return {
                "tier": prefix, "label": label, "state": state, "reason": "; ".join(detail),
                "reference": reference, "terms": terms, "start": start, "end": end,
                "odometer_limit": odo_limit, "hour_limit": hour_limit,
            }

        standard = _tier_payload("standard", _("Standard"), legacy=True)
        extended = _tier_payload("extended", _("Extended"))
        active = next((item for item in (standard, extended) if item["state"] == "active"), None)
        review = next((item for item in (standard, extended) if item["state"] == "review"), None)
        chosen = active or review
        if chosen:
            overall_state = chosen["state"]
            message = _("%s warranty: %s") % (chosen["label"], chosen["reason"])
        elif standard["state"] == "none" and extended["state"] == "none":
            overall_state = "none"
            chosen = {"tier": "none", "label": _("None"), "reference": "", "terms": "", "reason": _("No warranty configured")}
            message = _("No Unit warranty is configured.")
        else:
            overall_state = "expired"
            chosen = extended if extended["state"] != "none" else standard
            expired_details = [item for item in (standard, extended) if item["state"] == "expired"]
            message = _("Warranty expired: %s") % "; ".join(
                _("%s — %s") % (item["label"], item["reason"]) for item in expired_details
            )
        return {
            "state": overall_state,
            "tier": chosen.get("tier", "none"),
            "message": message,
            "reference": chosen.get("reference", ""),
            "terms": chosen.get("terms", ""),
            "standard": standard,
            "extended": extended,
            "as_of": as_of,
            "odometer": current_odometer,
            "hours": current_hours,
        }


    # -------------------------------------------------------------------------
    # ODOO 19 / ENTERPRISE DATA INTEGRITY
    # -------------------------------------------------------------------------
    @api.model_create_multi
    def create(self, vals_list):
        """Normalize Unit ID without changing ordinary Odoo Fleet records."""
        clean_vals = []
        for vals in vals_list:
            vals = dict(vals)
            if "fleetone_unit_id" in vals and vals.get("fleetone_unit_id"):
                vals["fleetone_unit_id"] = vals["fleetone_unit_id"].strip().upper()
            clean_vals.append(vals)
        return super().create(clean_vals)

    def write(self, vals):
        vals = dict(vals)
        if "fleetone_unit_id" in vals and vals.get("fleetone_unit_id"):
            vals["fleetone_unit_id"] = vals["fleetone_unit_id"].strip().upper()
        return super().write(vals)

    @api.constrains("fleetone_unit_id")
    def _check_fleetone_unit_id_format(self):
        """FleetWise Unit ID is a short business key; reject silent overlength data."""
        for vehicle in self:
            unit_id = vehicle.fleetone_unit_id or ""
            if len(unit_id) > 12:
                raise ValidationError(_("FleetOne Unit ID cannot exceed 12 characters."))

    @api.constrains(
        "fleetone_gvw", "fleetone_empty_weight", "fleetone_length",
        "fleetone_width", "fleetone_height", "fleetone_axle_count",
        "fleetone_hour_meter", "fleetone_other_meter", "fleetone_tank_capacity",
        "fleetone_purchase_price", "fleetone_purchase_odometer",
        "fleetone_disposal_price", "fleetone_disposal_odometer",
        "fleetone_insured_value",
        "fleetone_standard_warranty_odometer_limit", "fleetone_standard_warranty_hour_limit",
        "fleetone_extended_warranty_odometer_limit", "fleetone_extended_warranty_hour_limit",
    )
    def _check_fleetone_nonnegative_values(self):
        """Prevent impossible negative physical, meter, and monetary baseline values."""
        field_names = (
            "fleetone_gvw", "fleetone_empty_weight", "fleetone_length",
            "fleetone_width", "fleetone_height", "fleetone_axle_count",
            "fleetone_hour_meter", "fleetone_other_meter", "fleetone_tank_capacity",
            "fleetone_purchase_price", "fleetone_purchase_odometer",
            "fleetone_disposal_price", "fleetone_disposal_odometer",
            "fleetone_insured_value",
        )
        for vehicle in self:
            invalid = [name for name in field_names if (vehicle[name] or 0) < 0]
            if invalid:
                labels = ", ".join(vehicle._fields[name].string for name in invalid)
                raise ValidationError(_("FleetOne values cannot be negative: %s") % labels)

    @api.constrains(
        "fleetone_warranty_start", "fleetone_warranty_end",
        "fleetone_standard_warranty_start", "fleetone_standard_warranty_end",
        "fleetone_extended_warranty_start", "fleetone_extended_warranty_end",
    )
    def _check_fleetone_warranty_dates(self):
        for vehicle in self:
            ranges = (
                (vehicle.fleetone_warranty_start, vehicle.fleetone_warranty_end, _("Legacy Warranty")),
                (vehicle.fleetone_standard_warranty_start, vehicle.fleetone_standard_warranty_end, _("Standard Warranty")),
                (vehicle.fleetone_extended_warranty_start, vehicle.fleetone_extended_warranty_end, _("Extended Warranty")),
            )
            for start, end, label in ranges:
                if start and end and end < start:
                    raise ValidationError(_("%s End cannot be earlier than Start.") % label)

    @api.constrains("fleetone_purchase_date", "fleetone_disposal_date")
    def _check_fleetone_lifecycle_dates(self):
        for vehicle in self:
            if (
                vehicle.fleetone_purchase_date
                and vehicle.fleetone_disposal_date
                and vehicle.fleetone_disposal_date < vehicle.fleetone_purchase_date
            ):
                raise ValidationError(_("Disposal Date cannot be earlier than Purchase Date."))
