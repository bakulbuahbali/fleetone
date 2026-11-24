# -*- coding: utf-8 -*-
# Part of FleetOne. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class FleetOneComponentTemplate(models.Model):
    _name = "fleetone.component.template"
    _description = "FleetOne Component Template"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "sequence, name, id"

    # -------------------------------------------------------------------------
    # Core
    # -------------------------------------------------------------------------
    active = fields.Boolean(
        default=True,
        tracking=True,
        help="Nonaktifkan template jika sudah tidak digunakan, tanpa menghapus data historis.",
    )

    sequence = fields.Integer(
        default=10,
        tracking=True,
        help="Urutan tampilan template pada menu dan dropdown.",
    )

    name = fields.Char(
        string="Template Name",
        required=True,
        index="trigram",
        tracking=True,
        translate=True,
        help="Nama template komponen. Contoh: Engine Assembly, Transmission Assy, Battery, Tire, dll.",
    )

    code = fields.Char(
        string="Template Code",
        required=True,
        index=True,
        tracking=True,
        copy=False,
        help="Kode template unik. Jika kosong saat dibuat, akan di-generate dari sequence.",
    )

    description = fields.Text(
        translate=True,
        help="Deskripsi singkat template komponen untuk standardisasi & reporting.",
    )

    note = fields.Html(
        string="Internal Note",
        sanitize=True,
        sanitize_overridable=True,
        help="Catatan internal (mis. standar inspeksi, aturan replacement, dsb.).",
    )

    color = fields.Integer(
        default=0,
        help="Warna label untuk tampilan kanban (opsional).",
    )

    image_1920 = fields.Image(
        string="Image",
        max_width=1920,
        max_height=1920,
        help="Gambar template komponen (opsional).",
    )

    # -------------------------------------------------------------------------
    # Multi-company
    # -------------------------------------------------------------------------
    company_id = fields.Many2one(
        "res.company",
        string="Company",
        default=lambda self: self.env.company,
        index=True,
        tracking=True,
        help="Company pemilik master template.",
    )

    # -------------------------------------------------------------------------
    # Classification
    # -------------------------------------------------------------------------
    category_id = fields.Many2one(
        "fleetone.component.category",
        string="Category",
        required=True,
        index=True,
        tracking=True,
        ondelete="restrict",
        help="Kategori komponen (Engine, Transmission, Axle, Electrical, dll.).",
    )

    assembly_code_id = fields.Many2one(
        "fleetone.assembly.code",
        string="Assembly Code",
        index=True,
        tracking=True,
        ondelete="restrict",
        domain="[('company_id', '=', company_id), ('active', '=', True)]",
        help=(
            "Canonical FleetWise-style Assembly represented by this physical component "
            "template (ENGINE, TRANSMISSION, AXLE, etc.). Category remains a separate classification."
        ),
    )

    brand_id = fields.Many2one(
        "fleetone.component.brand",
        string="Brand",
        index=True,
        tracking=True,
        ondelete="restrict",
        help="Brand/pabrikan komponen (opsional pada level template; wajib biasanya pada model).",
    )

    model_id = fields.Many2one(
        "fleetone.component.model",
        string="Model",
        index=True,
        tracking=True,
        ondelete="restrict",
        help="Model/tipe komponen (opsional). Jika dipilih, brand/category dapat mengikuti.",
    )

    # -------------------------------------------------------------------------
    # Product Bridge (opsional: untuk integrasi Inventory/Purchase/Cost)
    # -------------------------------------------------------------------------
    product_id = fields.Many2one(
        "product.product",
        string="Reference Product",
        index=True,
        tracking=True,
        ondelete="set null",
        help="Opsional: tautkan template komponen ke Product untuk integrasi Inventory/Purchase/Cost.",
    )

    uom_id = fields.Many2one(
        "uom.uom",
        string="UoM",
        default=lambda self: self.env.ref("uom.product_uom_unit", raise_if_not_found=False),
        help="Satuan default (umumnya Unit(s)).",
    )

    # -------------------------------------------------------------------------
    # Identification / Standard Part Info
    # -------------------------------------------------------------------------
    manufacturer_part_no = fields.Char(
        string="Manufacturer Part No.",
        index=True,
        tracking=True,
        help="Nomor part dari pabrikan (opsional).",
    )

    internal_part_no = fields.Char(
        string="Internal Part No.",
        index=True,
        tracking=True,
        help="Nomor part internal perusahaan (opsional).",
    )

    serial_required = fields.Boolean(
        string="Serial Required",
        default=True,
        tracking=True,
        help="Jika aktif, registry/unit component wajib mengisi serial number.",
    )

    track_installation = fields.Boolean(
        string="Track Installation Lifecycle",
        default=True,
        tracking=True,
        help="Jika aktif, instalasi/penggantian komponen akan dicatat sebagai event lifecycle.",
    )

    # -------------------------------------------------------------------------
    # Warranty Defaults
    # -------------------------------------------------------------------------
    warranty_policy_id = fields.Many2one(
        "fleetone.component.warranty",
        string="Warranty Policy",
        tracking=True,
        ondelete="set null",
        help="Opsional: policy garansi default untuk template ini.",
    )

    warranty_months = fields.Integer(
        string="Warranty Months",
        default=0,
        tracking=True,
        help="Default masa garansi (bulan). 0 berarti mengikuti policy/atau tidak ditentukan.",
    )

    warranty_km = fields.Integer(
        string="Warranty Limit (km)",
        default=0,
        tracking=True,
        help="Default batas garansi berbasis km. 0 berarti tidak ditentukan.",
    )

    warranty_hours = fields.Integer(
        string="Warranty Limit (hours)",
        default=0,
        tracking=True,
        help="Default batas garansi berbasis jam. 0 berarti tidak ditentukan.",
    )

    warranty_notes = fields.Text(
        string="Warranty Notes",
        help="Catatan garansi tambahan (opsional).",
    )

    # -------------------------------------------------------------------------
    # Preventive Maintenance Defaults (PM)
    # -------------------------------------------------------------------------
    pm_enabled = fields.Boolean(
        string="PM Enabled",
        default=True,
        tracking=True,
        help="Aktifkan jadwal PM default untuk komponen yang memakai template ini.",
    )

    pm_interval_type = fields.Selection(
        [
            ("km", "Kilometers"),
            ("hours", "Hours"),
            ("days", "Days"),
            ("mixed", "Mixed (km/hours/days)"),
        ],
        string="PM Interval Type",
        default="km",
        required=True,
        tracking=True,
        help="Jenis interval PM default untuk template ini.",
    )

    pm_interval_km = fields.Integer(
        string="PM Interval (km)",
        default=0,
        tracking=True,
        help="Interval PM berbasis km (opsional).",
    )

    pm_interval_hours = fields.Integer(
        string="PM Interval (hours)",
        default=0,
        tracking=True,
        help="Interval PM berbasis jam (opsional).",
    )

    pm_interval_days = fields.Integer(
        string="PM Interval (days)",
        default=0,
        tracking=True,
        help="Interval PM berbasis hari (opsional).",
    )

    pm_due_advance_days = fields.Integer(
        string="Advance Reminder (days)",
        default=14,
        tracking=True,
        help="Berapa hari sebelum due date sistem membuat reminder/activity (default 14 hari).",
    )

    pm_due_advance_km = fields.Integer(
        string="Advance Reminder (km)",
        default=500,
        tracking=True,
        help="Berapa km sebelum due km sistem membuat reminder/activity (default 500 km).",
    )

    pm_due_advance_hours = fields.Integer(
        string="Advance Reminder (hours)",
        default=20,
        tracking=True,
        help="Berapa jam sebelum due hours sistem membuat reminder/activity (default 20 jam).",
    )

    pm_notes = fields.Text(
        string="PM Notes",
        help="Catatan standar PM untuk template komponen ini (opsional).",
    )

    # -------------------------------------------------------------------------
    # Relations (prepared for module internal models)
    # -------------------------------------------------------------------------
    registry_ids = fields.One2many(
        "fleetone.component.registry",
        "template_id",
        string="Registries",
        help="Unit components (serial) yang menggunakan template ini.",
    )

    attachment_ids = fields.One2many(
        "fleetone.component.attachment",
        "template_id",
        string="Attachments",
        help="Dokumen/foto terkait template komponen ini.",
    )

    event_ids = fields.One2many(
        "fleetone.component.event",
        "template_id",
        string="Events",
        help="Lifecycle events terkait template ini (install/replace/overhaul/failure/recall).",
    )

    # -------------------------------------------------------------------------
    # KPIs / Counters
    # -------------------------------------------------------------------------
    registry_count = fields.Integer(
        string="Registry Count",
        compute="_compute_registry_count",
        help="Jumlah unit component (serial) yang terdaftar untuk template ini.",
    )

    attachment_count = fields.Integer(
        string='Linked Document Attachments',
        compute="_compute_attachment_count",
        help="Jumlah dokumen/lampiran untuk template ini.",
    )

    event_count = fields.Integer(
        string="Event Count",
        compute="_compute_event_count",
        help="Jumlah event lifecycle untuk template ini.",
    )

    # -------------------------------------------------------------------------
    # Constraints
    # -------------------------------------------------------------------------
    _fleetone_component_template_code_company_uniq = models.Constraint(
        'UNIQUE (company_id, code)',
        'Template Code harus unik per Company.',
    )
    _fleetone_component_template_name_company_uniq = models.Constraint(
        'UNIQUE (company_id, name)',
        'Template Name harus unik per Company.',
    )

    # -------------------------------------------------------------------------
    # Compute
    # -------------------------------------------------------------------------
    def _compute_registry_count(self):
        Registry = self.env["fleetone.component.registry"]
        for rec in self:
            rec.registry_count = Registry.search_count([("template_id", "=", rec.id)])

    def _compute_attachment_count(self):
        Attachment = self.env["fleetone.component.attachment"]
        for rec in self:
            rec.attachment_count = Attachment.search_count([("template_id", "=", rec.id)])

    def _compute_event_count(self):
        Event = self.env["fleetone.component.event"]
        for rec in self:
            rec.event_count = Event.search_count([("template_id", "=", rec.id)])

    # -------------------------------------------------------------------------
    # Display
    # -------------------------------------------------------------------------
    def name_get(self):
        res = []
        for rec in self:
            display = rec.name or ""
            if rec.code:
                display = f"[{rec.code}] {display}"
            if rec.model_id:
                # tampilkan model untuk mengurangi ambiguitas
                display = f"{display} - {rec.model_id.display_name_with_brand or rec.model_id.name}"
            res.append((rec.id, display))
        return res

    # -------------------------------------------------------------------------
    # Onchange
    # -------------------------------------------------------------------------
    @api.onchange("model_id")
    def _onchange_model_id(self):
        """
        Jika user memilih model, secara default ikuti brand & category dari model tersebut.
        """
        for rec in self:
            if rec.model_id:
                rec.brand_id = rec.model_id.brand_id
                rec.category_id = rec.model_id.category_id

    @api.onchange("product_id")
    def _onchange_product_id(self):
        """
        Jika user pilih product, ambil UoM dari product agar konsisten.
        """
        for rec in self:
            if rec.product_id and rec.product_id.uom_id:
                rec.uom_id = rec.product_id.uom_id

    # -------------------------------------------------------------------------
    # Python Constraints / Validations
    # -------------------------------------------------------------------------
    @api.constrains("assembly_code_id", "company_id")
    def _check_assembly_company(self):
        for rec in self:
            if rec.assembly_code_id and rec.assembly_code_id.company_id != rec.company_id:
                raise ValidationError(_("Assembly Code must belong to the same Company as the Component Template."))

    @api.constrains("code")
    def _check_code_format(self):
        for rec in self:
            if rec.code:
                cleaned = rec.code.strip()
                if rec.code != cleaned:
                    raise ValidationError(_("Template Code tidak boleh memiliki spasi di awal/akhir."))
                if " " in rec.code:
                    raise ValidationError(_("Template Code tidak boleh mengandung spasi."))

    @api.constrains(
        "warranty_months",
        "warranty_km",
        "warranty_hours",
        "pm_interval_km",
        "pm_interval_hours",
        "pm_interval_days",
        "pm_due_advance_days",
        "pm_due_advance_km",
        "pm_due_advance_hours",
    )
    def _check_non_negative_values(self):
        for rec in self:
            numeric_fields = [
                ("Warranty Months", rec.warranty_months),
                ("Warranty Limit (km)", rec.warranty_km),
                ("Warranty Limit (hours)", rec.warranty_hours),
                ("PM Interval (km)", rec.pm_interval_km),
                ("PM Interval (hours)", rec.pm_interval_hours),
                ("PM Interval (days)", rec.pm_interval_days),
                ("Advance Reminder (days)", rec.pm_due_advance_days),
                ("Advance Reminder (km)", rec.pm_due_advance_km),
                ("Advance Reminder (hours)", rec.pm_due_advance_hours),
            ]
            for label, val in numeric_fields:
                if val is not None and val < 0:
                    raise ValidationError(_("%s tidak boleh negatif.") % label)

    @api.constrains("pm_interval_type", "pm_enabled", "pm_interval_km", "pm_interval_hours", "pm_interval_days")
    def _check_pm_interval_logic(self):
        for rec in self:
            if not rec.pm_enabled:
                continue

            # For chosen type, ensure at least one interval is provided
            if rec.pm_interval_type == "km" and rec.pm_interval_km <= 0:
                raise ValidationError(_("PM Interval Type = Kilometers, maka PM Interval (km) harus > 0."))
            if rec.pm_interval_type == "hours" and rec.pm_interval_hours <= 0:
                raise ValidationError(_("PM Interval Type = Hours, maka PM Interval (hours) harus > 0."))
            if rec.pm_interval_type == "days" and rec.pm_interval_days <= 0:
                raise ValidationError(_("PM Interval Type = Days, maka PM Interval (days) harus > 0."))
            if rec.pm_interval_type == "mixed" and (rec.pm_interval_km <= 0 and rec.pm_interval_hours <= 0 and rec.pm_interval_days <= 0):
                raise ValidationError(_("PM Interval Type = Mixed, maka minimal salah satu interval (km/hours/days) harus > 0."))

    # -------------------------------------------------------------------------
    # CRUD
    # -------------------------------------------------------------------------
    @api.model_create_multi
    def create(self, vals_list):
        """
        Auto-generate code via sequence jika belum diberikan.
        Sequence code yang disarankan: fleetone.component.template
        """
        seq = self.env["ir.sequence"]
        for vals in vals_list:
            if vals.get("name"):
                vals["name"] = vals["name"].strip()

            if vals.get("code"):
                vals["code"] = vals["code"].strip()
            else:
                # Generate only if not provided
                company = self.env["res.company"].browse(vals.get("company_id") or self.env.company.id)
                number = seq.with_company(company).next_by_code("fleetone.component.template")
                if not number or number in (_("New"), "New"):
                    raise ValidationError(_("Sequence fleetone.component.template is missing, inactive or returned a placeholder. No record was created with a fallback New."))
                vals["code"] = number

            if vals.get("manufacturer_part_no"):
                vals["manufacturer_part_no"] = vals["manufacturer_part_no"].strip()
            if vals.get("internal_part_no"):
                vals["internal_part_no"] = vals["internal_part_no"].strip()

        return super().create(vals_list)

    def write(self, vals):
        if vals.get("name"):
            vals["name"] = vals["name"].strip()
        if vals.get("code"):
            vals["code"] = vals["code"].strip()
        if vals.get("manufacturer_part_no"):
            vals["manufacturer_part_no"] = vals["manufacturer_part_no"].strip()
        if vals.get("internal_part_no"):
            vals["internal_part_no"] = vals["internal_part_no"].strip()
        return super().write(vals)

    # -------------------------------------------------------------------------
    # Actions (Smart Buttons)
    # -------------------------------------------------------------------------
    def action_view_registries(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Component Registries"),
            "res_model": "fleetone.component.registry",
            "view_mode": "list,form",
            "domain": [("template_id", "=", self.id)],
            "context": {"default_template_id": self.id},
            "target": "current",
        }

    def action_view_attachments(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Attachments"),
            "res_model": "fleetone.component.attachment",
            "view_mode": "list,form",
            "domain": [("template_id", "=", self.id)],
            "context": {"default_template_id": self.id},
            "target": "current",
        }

    def action_view_events(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Component Events"),
            "res_model": "fleetone.component.event",
            "view_mode": "list,form",
            "domain": [("template_id", "=", self.id)],
            "context": {"default_template_id": self.id},
            "target": "current",
        }




