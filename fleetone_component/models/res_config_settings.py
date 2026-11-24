# -*- coding: utf-8 -*-
# Part of FleetOne. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    # -------------------------------------------------------------------------
    # FleetOne Component - General
    # -------------------------------------------------------------------------
    fleetone_component_enable_stock_integration = fields.Boolean(
        string="Enable Stock Integration (Components)",
        config_parameter="fleetone_component.enable_stock_integration",
        help=(
            "Jika aktif, FleetOne Component akan mengaktifkan integrasi dengan Inventory (stock). "
            "Contoh: tagging stock move/picking untuk membuat event komponen sederhana."
        ),
    )

    fleetone_component_enable_maintenance_integration = fields.Boolean(
        string="Enable Maintenance Integration (Components)",
        config_parameter="fleetone_component.enable_maintenance_integration",
        help=(
            "Jika aktif, FleetOne Component akan mengaktifkan integrasi dengan Maintenance (maintenance.request) "
            "untuk mencatat event/meter komponen dari maintenance request."
        ),
    )

    # -------------------------------------------------------------------------
    # Registry Defaults
    # -------------------------------------------------------------------------
    fleetone_component_registry_auto_sequence = fields.Boolean(
        string="Auto-generate Component Registry No.",
        config_parameter="fleetone_component.registry_auto_sequence",
        default=True,
        help="Jika aktif, registry no (name) akan selalu di-generate dari sequence saat create.",
    )

    fleetone_component_registry_serial_unique_company = fields.Boolean(
        string="Enforce Serial Uniqueness per Company",
        config_parameter="fleetone_component.registry_serial_unique_company",
        default=True,
        help=(
            "Jika aktif, serial number dipaksa unik per company. "
            "Jika kamu punya kasus serial bisa sama lintas vendor/tipe, matikan ini."
        ),
    )

    fleetone_component_registry_default_state = fields.Selection(
        [
            ("draft", "Draft"),
            ("in_stock", "In Stock"),
        ],
        string="Default Registry State",
        config_parameter="fleetone_component.registry_default_state",
        default="draft",
        help="Default state saat registry dibuat sebelum ada event receive/install.",
    )

    # -------------------------------------------------------------------------
    # Warranty Defaults
    # -------------------------------------------------------------------------
    fleetone_component_warranty_default_months = fields.Integer(
        string="Default Warranty (Months)",
        config_parameter="fleetone_component.warranty_default_months",
        default=0,
        help="Default masa garansi (bulan) jika template/policy tidak mengisi.",
    )

    fleetone_component_warranty_default_km = fields.Integer(
        string="Default Warranty Limit (km)",
        config_parameter="fleetone_component.warranty_default_km",
        default=0,
        help="Default batas km garansi jika template/policy tidak mengisi.",
    )

    fleetone_component_warranty_default_hours = fields.Integer(
        string="Default Warranty Limit (hours)",
        config_parameter="fleetone_component.warranty_default_hours",
        default=0,
        help="Default batas jam garansi jika template/policy tidak mengisi.",
    )

    fleetone_component_warranty_expiry_rule = fields.Selection(
        [
            ("any", "Expire if ANY limit exceeded"),
            ("all", "Expire if ALL limits exceeded"),
        ],
        string="Warranty Expiry Rule (Global)",
        config_parameter="fleetone_component.warranty_expiry_rule",
        default="any",
        help=(
            "Aturan global perhitungan expired jika ada multiple limit (tanggal/km/jam). "
            "Catatan: policy warranty masih bisa override lewat field expiry_rule di policy."
        ),
    )

    # -------------------------------------------------------------------------
    # Meter Defaults
    # -------------------------------------------------------------------------
    fleetone_component_meter_default_type = fields.Selection(
        [
            ("hours", "Hours"),
            ("km", "Kilometers"),
            ("cycles", "Cycles"),
            ("other", "Other"),
        ],
        string="Default Component Meter Type",
        config_parameter="fleetone_component.meter_default_type",
        default="hours",
        help="Default jenis meter ketika input meter reading komponen.",
    )

    fleetone_component_meter_enforce_monotonic = fields.Boolean(
        string="Enforce Monotonic Meter Reading",
        config_parameter="fleetone_component.meter_enforce_monotonic",
        default=True,
        help=(
            "Jika aktif, meter reading tidak boleh turun dibanding reading sebelumnya, "
            "kecuali user menandai 'Meter Reset'."
        ),
    )

    # -------------------------------------------------------------------------
    # Event Defaults
    # -------------------------------------------------------------------------
    fleetone_component_event_auto_sync_registry = fields.Boolean(
        string="Legacy Event-to-Registry Sync (Compatibility)",
        config_parameter="fleetone_component.event_auto_sync_registry",
        default=False,
        help=(
            "Compatibility setting retained from the original source. Enterprise lifecycle state is now "
            "changed only by controlled Receive/Install/Remove/Replace/Scrap operations; historical events never drive state backward."
        ),
    )

    fleetone_component_event_default_timezone_note = fields.Boolean(
        string="Store Event Date in User TZ (Note)",
        config_parameter="fleetone_component.event_default_timezone_note",
        default=False,
        help=(
            "Odoo menyimpan datetime di UTC. Opsi ini hanya untuk catatan UI/komentar jika kamu ingin "
            "menampilkan informasi timezone pengguna pada summary. (Tidak mengubah storage.)"
        ),
    )

    # -------------------------------------------------------------------------
    # Attachment Defaults
    # -------------------------------------------------------------------------
    fleetone_component_attachment_sync_ir_attachment = fields.Boolean(
        string="Sync ir.attachment res_model/res_id",
        config_parameter="fleetone_component.attachment_sync_ir_attachment",
        default=True,
        help=(
            "Jika aktif, record fleetone.component.attachment akan mensinkronkan ir.attachment "
            "res_model/res_id ke target terbaik (registry/template/event/vehicle)."
        ),
    )

    fleetone_component_attachment_default_public = fields.Boolean(
        string="Default Attachment Public",
        config_parameter="fleetone_component.attachment_default_public",
        default=False,
        help=(
            "Jika aktif, default field 'Public' pada attachment menjadi True. "
            "Hati-hati, karena public attachment bisa diakses via URL."
        ),
    )

    # -------------------------------------------------------------------------
    # Company defaults
    # -------------------------------------------------------------------------
    fleetone_component_default_company_policy = fields.Selection(
        [
            ("company", "Company Only"),
            ("multi_company", "Multi-company (Shared)"),
        ],
        string="Data Policy",
        config_parameter="fleetone_component.data_policy",
        default="company",
        help=(
            "Company Only: semua master data (warranty/template/registry) dipisah per company.\n"
            "Multi-company: master data bisa dibagi lintas company (tetap tergantung record rules di fleetone_security)."
        ),
    )

    # -------------------------------------------------------------------------
    # Helpers (Optional): Provide some computed labels in settings UI
    # -------------------------------------------------------------------------
    fleetone_component_settings_hint = fields.Html(
        string="Hint",
        compute="_compute_fleetone_component_settings_hint",
        help="Petunjuk singkat yang ditampilkan di Settings.",
    )

    def _compute_fleetone_component_settings_hint(self):
        """
        Hanya info UI, tidak menyimpan parameter.
        """
        for rec in self:
            rec.fleetone_component_settings_hint = _(
                "<p>"
                "<b>FleetOne Component</b> menyimpan data unit komponen (registry), event lifecycle, "
                "meter reading, warranty policy, dan attachments. "
                "Integrasi dengan Inventory & Maintenance bisa diaktifkan lewat opsi di atas."
                "</p>"
            )

    # -------------------------------------------------------------------------
    # Optional overrides - keep settings safe & consistent
    # -------------------------------------------------------------------------
    @api.model
    def get_values(self):
        """
        Kita tetap memanggil super. Field config_parameter sudah otomatis di-handle Odoo,
        tapi override ini kita simpan sebagai tempat aman jika nanti perlu pre/post processing.
        """
        res = super().get_values()
        return res

    def set_values(self):
        """
        Sama: field config_parameter sudah otomatis disimpan.
        Override ini disiapkan jika nanti perlu side-effect (mis. enable/disable cron).
        """
        super().set_values()
        # NOTE: Jangan menulis side-effect agresif di sini tanpa kebutuhan,
        # karena settings dapat dipanggil berulang & bisa memicu perilaku tak terduga.




