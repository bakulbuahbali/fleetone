
# -*- coding: utf-8 -*-
# File: models/res_config_settings.py
# Target: Odoo 19 CE
# Addon: fleetone_base

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    # -------------------------------------------------------------------------
    # Global switches & reminders (mirrors "Reminders / System Control")
    # -------------------------------------------------------------------------
    fleetone_show_reminders_on_startup = fields.Boolean(
        string="Show FleetOne Reminders on Startup",
        help="Tampilkan jendela pengingat (PM due, Tickler due, lisensi akan habis, dsb.) saat pengguna masuk.",
        config_parameter="fleetone_base.show_reminders_on_startup",
    )

    # Buffer agar PM/Tickler muncul sebelum benar-benar jatuh tempo
    fleetone_pm_buffer_days = fields.Integer(
        string="PM Buffer (Days)",
        default=5,
        help="Jumlah hari sebelum jatuh tempo agar PM dianggap due.",
        config_parameter="fleetone_base.pm_buffer_days",
    )
    fleetone_pm_buffer_miles = fields.Integer(
        string="PM Buffer (Miles)",
        default=500,
        help="Jumlah mil sebelum jatuh tempo agar PM dianggap due.",
        config_parameter="fleetone_base.pm_buffer_miles",
    )
    fleetone_pm_buffer_hours = fields.Integer(
        string="PM Buffer (Hours)",
        default=20,
        help="Jumlah jam mesin sebelum jatuh tempo agar PM dianggap due.",
        config_parameter="fleetone_base.pm_buffer_hours",
    )
    fleetone_tickler_buffer_days = fields.Integer(
        string="Tickler Buffer (Days)",
        default=7,
        help="Jumlah hari sebelum due agar Tickler muncul di pengingat.",
        config_parameter="fleetone_base.tickler_buffer_days",
    )

    # Peringatan masa berlaku lisensi/sertifikasi kendaraan & driver
    fleetone_driver_license_warn_days = fields.Integer(
        string="Driver License Warn (Days)",
        default=30,
        help="Berapa hari sebelum kadaluarsa untuk memberi peringatan lisensi/sertifikasi pengemudi.",
        config_parameter="fleetone_base.driver_license_warn_days",
    )
    fleetone_vehicle_license_warn_days = fields.Integer(
        string="Vehicle License Warn (Days)",
        default=30,
        help="Berapa hari sebelum kadaluarsa untuk memberi peringatan lisensi/permit kendaraan.",
        config_parameter="fleetone_base.vehicle_license_warn_days",
    )

    # -------------------------------------------------------------------------
    # Defaults & validation untuk Fluid/Fuel Ticket (mirrors Fluid defaults)
    # -------------------------------------------------------------------------
    fleetone_enforce_meter_increase = fields.Boolean(
        string="Enforce Increasing Meters",
        help="Cegah input pembacaan meter baru yang lebih kecil dari pembacaan tertinggi sebelumnya.",
        config_parameter="fleetone_base.enforce_meter_increase",
    )
    fleetone_max_meter_jump = fields.Integer(
        string="Max Allowed Meter Jump",
        default=1500,
        help="Lompatan pembacaan meter maksimum antara dua tiket sebelum ditandai abnormal.",
        config_parameter="fleetone_base.max_meter_jump",
    )

    # Validasi range konsumsi (MPG/GPH) untuk model (dipakai modul fluid/fuel)
    fleetone_validate_mpg_range = fields.Boolean(
        string="Validate MPG Range",
        default=True,
        help="Validasi MPG tiket terhadap rentang yang ditetapkan.",
        config_parameter="fleetone_base.validate_mpg_range",
    )
    fleetone_mpg_min = fields.Float(
        string="MPG Min",
        digits=(16, 2),
        default=2.00,
        config_parameter="fleetone_base.mpg_min",
    )
    fleetone_mpg_max = fields.Float(
        string="MPG Max",
        digits=(16, 2),
        default=35.00,
        config_parameter="fleetone_base.mpg_max",
    )
    fleetone_validate_gph_range = fields.Boolean(
        string="Validate GPH Range",
        help="Validasi GPH terhadap rentang yang ditetapkan.",
        config_parameter="fleetone_base.validate_gph_range",
    )
    fleetone_gph_min = fields.Float(
        string="GPH Min",
        digits=(16, 2),
        default=0.50,
        config_parameter="fleetone_base.gph_min",
    )
    fleetone_gph_max = fields.Float(
        string="GPH Max",
        digits=(16, 2),
        default=20.00,
        config_parameter="fleetone_base.gph_max",
    )
    fleetone_check_tank_capacity = fields.Boolean(
        string="Validate Tank Capacity",
        help="Tandai tiket jika quantity > kapasitas tangki unit.",
        config_parameter="fleetone_base.check_tank_capacity",
    )

    # -------------------------------------------------------------------------
    # FleetOne default master codes (Class, Status, Dept, Location, dsb.)
    # Disimpan sebagai config_parameter supaya per-company & tidak perlu
    # override get_values/set_values.
    # -------------------------------------------------------------------------

    fleetone_default_class_id = fields.Many2one(
        "fleetone.class.code",
        string="Default Class Code",
        related="company_id.fleetone_default_class_id",
        readonly=False,
        domain=[("active", "=", True)],
    )

    fleetone_default_unit_status_id = fields.Many2one(
        "fleetone.unit.status",
        string="Default Unit Status",
        related="company_id.fleetone_default_unit_status_id",
        readonly=False,
        domain=[("active", "=", True)],
    )

    fleetone_default_department_id = fields.Many2one(
        "fleetone.department",
        string="Default Department",
        related="company_id.fleetone_default_department_id",
        readonly=False,
        domain=[("active", "=", True)],
    )

    fleetone_default_location_id = fields.Many2one(
        "fleetone.location",
        string="Default Location",
        related="company_id.fleetone_default_location_id",
        readonly=False,
        domain=[("active", "=", True)],
    )

    fleetone_default_pm_group_id = fields.Many2one(
        "fleetone.pm.group",
        string="Default PM Group",
        related="company_id.fleetone_default_pm_group_id",
        readonly=False,
        domain=[("active", "=", True)],
    )

    fleetone_default_highway_tax_code_id = fields.Many2one(
        "fleetone.highway.tax.code",
        string="Default Highway Tax Code",
        related="company_id.fleetone_default_highway_tax_code_id",
        readonly=False,
        domain=[("active", "=", True)],
    )

    fleetone_default_cost_code_id = fields.Many2one(
        "fleetone.cost.code",
        string="Default Cost Code",
        related="company_id.fleetone_default_cost_code_id",
        readonly=False,
        domain=[("active", "=", True)],
    )

    fleetone_default_tax_code_id = fields.Many2one(
        "fleetone.tax.code",
        string="Default Tax Code",
        related="company_id.fleetone_default_tax_code_id",
        readonly=False,
        domain=[("active", "=", True)],
    )

    fleetone_default_terms_code_id = fields.Many2one(
        "fleetone.terms.code",
        string="Default Terms Code",
        related="company_id.fleetone_default_terms_code_id",
        readonly=False,
        domain=[("active", "=", True)],
    )

    fleetone_default_price_level_id = fields.Many2one(
        "fleetone.price.level",
        string="Default Price Level",
        related="company_id.fleetone_default_price_level_id",
        readonly=False,
        domain=[("active", "=", True)],
    )

    # -------------------------------------------------------------------------
    # Repair Order / PM defaults (digunakan modul PM/Repair/Workshop)
    # -------------------------------------------------------------------------
    fleetone_ro_default_inside = fields.Boolean(
        string="Default RO as Inside Maintenance",
        help="Secara bawaan, perbaikan dilakukan di bengkel internal (bukan vendor).",
        config_parameter="fleetone_base.ro_default_inside",
    )
    fleetone_ro_default_location_code = fields.Char(
        string="Default Repair Location Code",
        help="Kode lokasi/perbengkelan default untuk mengambil spare part (sinkronisasi dengan modul inventory bila aktif).",
        config_parameter="fleetone_base.ro_default_location_code",
    )
    fleetone_pm_reschedule_type = fields.Selection(
        [
            ("floating", "Floating (based on actual completion)"),
            ("regular", "Regular (based on due date)"),
        ],
        string="Default PM Reschedule Type",
        default="floating",
        help="Tipe penjadwalan ulang PM saat selesai.",
        config_parameter="fleetone_base.pm_reschedule_type",
    )

    # -------------------------------------------------------------------------
    # Numbering/Sequences (dipakai lintas domain FleetOne)
    # -------------------------------------------------------------------------
    seq_vehicle_code_id = fields.Many2one(
        "ir.sequence",
        string="Vehicle Code Sequence",
        config_parameter="fleetone_base.seq_vehicle_code_id",
        domain=[("code", "=", "fleetone.vehicle.code")],
    )
    seq_driver_code_id = fields.Many2one(
        "ir.sequence",
        string="Driver Code Sequence",
        config_parameter="fleetone_base.seq_driver_code_id",
        domain=[("code", "=", "fleetone.driver.code")],
    )
    seq_ro_code_id = fields.Many2one(
        "ir.sequence",
        string="Repair Order Sequence",
        config_parameter="fleetone_base.seq_ro_code_id",
        domain=[("code", "=", "fleetone.ro.code")],
    )
    seq_pm_code_id = fields.Many2one(
        "ir.sequence",
        string="PM Schedule Sequence",
        config_parameter="fleetone_base.seq_pm_code_id",
        domain=[("code", "=", "fleetone.pm.code")],
    )
    seq_ticket_code_id = fields.Many2one(
        "ir.sequence",
        string="Fluid/Fuel Ticket Sequence",
        config_parameter="fleetone_base.seq_ticket_code_id",
        domain=[("code", "=", "fleetone.ticket.code")],
    )
    seq_component_code_id = fields.Many2one(
        "ir.sequence",
        string="Component Sequence",
        config_parameter="fleetone_base.seq_component_code_id",
        domain=[("code", "=", "fleetone.component.code")],
    )
    seq_tire_code_id = fields.Many2one(
        "ir.sequence",
        string="Tire ID Sequence",
        config_parameter="fleetone_base.seq_tire_code_id",
        domain=[("code", "=", "fleetone.tire.code")],
    )
    seq_tool_code_id = fields.Many2one(
        "ir.sequence",
        string="Tool ID Sequence",
        config_parameter="fleetone_base.seq_tool_code_id",
        domain=[("code", "=", "fleetone.tool.code")],
    )

    # -------------------------------------------------------------------------
    # Company-scope options
    # -------------------------------------------------------------------------
    fleetone_enable_multicompany_isolation = fields.Boolean(
        string="Enable Multi-Company Isolation",
        help="Aktifkan isolasi data FleetOne antar perusahaan.",
        config_parameter="fleetone_base.enable_multicompany_isolation",
    )

    # -------------------------------------------------------------------------
    # Constraints & helpers
    # -------------------------------------------------------------------------
    @api.constrains("fleetone_mpg_min", "fleetone_mpg_max")
    def _check_mpg_range(self):
        for rec in self:
            if rec.fleetone_validate_mpg_range and rec.fleetone_mpg_min and rec.fleetone_mpg_max:
                if rec.fleetone_mpg_min >= rec.fleetone_mpg_max:
                    raise ValidationError(_("MPG Min must be less than MPG Max."))

    @api.constrains("fleetone_gph_min", "fleetone_gph_max")
    def _check_gph_range(self):
        for rec in self:
            if rec.fleetone_validate_gph_range and rec.fleetone_gph_min and rec.fleetone_gph_max:
                if rec.fleetone_gph_min >= rec.fleetone_gph_max:
                    raise ValidationError(_("GPH Min must be less than GPH Max."))

    @api.constrains("fleetone_pm_buffer_days", "fleetone_pm_buffer_miles", "fleetone_pm_buffer_hours")
    def _check_non_negative_buffers(self):
        for rec in self:
            if any(
                v is not None and v < 0
                for v in [
                    rec.fleetone_pm_buffer_days,
                    rec.fleetone_pm_buffer_miles,
                    rec.fleetone_pm_buffer_hours,
                ]
            ):
                raise ValidationError(_("PM buffers must be zero or positive."))

    @api.model
    def action_open_fleetone_sequences(self):
        """Shortcut button (optional smart button) to open all FleetOne sequences."""
        return {
            "type": "ir.actions.act_window",
            "name": _("FleetOne Sequences"),
            "res_model": "ir.sequence",
            "view_mode": "list,form",
            "domain": [("code", "ilike", "fleetone.")],
            "target": "current",
        }
