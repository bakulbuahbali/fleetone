# -*- coding: utf-8 -*-
# Part of FleetOne. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class FleetOneComponentModel(models.Model):
    _name = "fleetone.component.model"
    _description = "FleetOne Component Model"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "sequence, name, id"

    # -------------------------------------------------------------------------
    # Core Fields
    # -------------------------------------------------------------------------
    active = fields.Boolean(
        default=True,
        tracking=True,
        help="Nonaktifkan model/tipe jika sudah tidak digunakan, tanpa menghapus data historis.",
    )

    sequence = fields.Integer(
        default=10,
        tracking=True,
        help="Urutan tampilan model pada menu dan dropdown.",
    )

    name = fields.Char(
        string="Model Name",
        required=True,
        index="trigram",
        tracking=True,
        translate=True,
        help="Nama model/tipe komponen. Contoh: ISX15 500HP, Allison 4500, ZF EcoLife 6AP, dll.",
    )

    code = fields.Char(
        string="Model Code",
        index=True,
        tracking=True,
        help="Kode singkat model (opsional). Contoh: ISX15-500, ALL-4500.",
    )

    description = fields.Text(
        translate=True,
        help="Deskripsi model/tipe komponen untuk kebutuhan standardisasi & reporting.",
    )

    note = fields.Html(
        string="Internal Note",
        sanitize=True,
        sanitize_overridable=True,
        help="Catatan internal (mis. issue umum, rekomendasi perawatan, dsb.).",
    )

    image_1920 = fields.Image(
        string="Image",
        max_width=1920,
        max_height=1920,
        help="Gambar model komponen (opsional).",
    )

    # -------------------------------------------------------------------------
    # Classification / Relations
    # -------------------------------------------------------------------------
    category_id = fields.Many2one(
        "fleetone.component.category",
        string="Category",
        required=True,
        index=True,
        tracking=True,
        ondelete="restrict",
        help="Kategori komponen (Engine, Transmission, Axle, dll.).",
    )

    brand_id = fields.Many2one(
        "fleetone.component.brand",
        string="Brand",
        required=True,
        index=True,
        tracking=True,
        ondelete="restrict",
        help="Brand/pabrikan komponen (Cummins, Allison, ZF, dll.).",
    )

    # Produk referensi (opsional): jika nanti kita ingin mengikat model komponen ke product.product
    # untuk integrasi inventory/purchase/sparepart.
    product_id = fields.Many2one(
        "product.product",
        string="Reference Product",
        index=True,
        tracking=True,
        ondelete="set null",
        help="Opsional: tautkan ke Product untuk integrasi Inventory/Purchase/Costing "
             "sebagai sparepart atau komponen unit.",
    )

    uom_id = fields.Many2one(
        "uom.uom",
        string="UoM",
        default=lambda self: self.env.ref("uom.product_uom_unit", raise_if_not_found=False),
        help="Satuan default untuk kebutuhan integrasi product/sparepart (umumnya Unit(s)).",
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
        help="Company pemilik master model komponen. Untuk katalog global lintas company, "
             "bisa dikosongkan jika kebijakan perusahaan mengizinkan.",
    )

    # -------------------------------------------------------------------------
    # Specs / Technical Data (opsional, tapi sering dibutuhkan)
    # -------------------------------------------------------------------------
    spec_power = fields.Float(
        string="Power (HP)",
        tracking=True,
        help="Spesifikasi tenaga untuk model tertentu (opsional).",
    )

    spec_capacity = fields.Float(
        string="Capacity",
        tracking=True,
        help="Kapasitas (opsional) sesuai kategori (mis. liter, cc, ton rating, dll.).",
    )

    spec_capacity_uom = fields.Char(
        string="Capacity UoM",
        help="Satuan kapasitas (opsional). Contoh: L, cc, ton, Nm, kW, dll.",
    )

    spec_weight_kg = fields.Float(
        string="Weight (kg)",
        tracking=True,
        help="Berat komponen (opsional).",
    )

    spec_serial_pattern = fields.Char(
        string="Serial Pattern",
        help="Pola serial number (opsional) sebagai panduan input. Contoh: 'ABC-######'.",
    )

    spec_life_km = fields.Integer(
        string="Expected Life (km)",
        tracking=True,
        help="Estimasi umur pakai (km) untuk kebutuhan analitik & pengingat (opsional).",
    )

    spec_life_hours = fields.Integer(
        string="Expected Life (hours)",
        tracking=True,
        help="Estimasi umur pakai (jam) untuk komponen berbasis hour meter (opsional).",
    )

    # -------------------------------------------------------------------------
    # Derived / Display
    # -------------------------------------------------------------------------
    display_name_with_brand = fields.Char(
        string='Component Model Reference',
        compute="_compute_display_name_with_brand",
        store=True,
        index=True,
        help="Nama tampilan gabungan: [CODE] Brand - Model (Category).",
    )

    # -------------------------------------------------------------------------
    # Stats / Relations
    # -------------------------------------------------------------------------
    template_count = fields.Integer(
        string="Templates",
        compute="_compute_template_count",
        help="Jumlah component template yang menggunakan model ini.",
    )

    registry_count = fields.Integer(
        string="Registries",
        compute="_compute_registry_count",
        help="Jumlah unit component (serial) yang menggunakan model ini.",
    )

    # -------------------------------------------------------------------------
    # SQL Constraints
    # -------------------------------------------------------------------------
    _fleetone_component_model_name_brand_company_uniq = models.Constraint(
        'UNIQUE (company_id, brand_id, name)',
        'Model Name harus unik per Brand dan Company.',
    )
    _fleetone_component_model_code_brand_company_uniq = models.Constraint(
        'UNIQUE (company_id, brand_id, code)',
        'Model Code harus unik per Brand dan Company.',
    )

    # -------------------------------------------------------------------------
    # Compute Methods
    # -------------------------------------------------------------------------
    @api.depends("code", "name", "brand_id.name", "category_id.complete_name")
    def _compute_display_name_with_brand(self):
        for rec in self:
            parts = []
            if rec.code:
                parts.append(f"[{rec.code}]")
            if rec.brand_id and rec.brand_id.name:
                parts.append(rec.brand_id.name)
            if rec.name:
                # Brand - Model
                if rec.brand_id and rec.brand_id.name:
                    parts.append(f"- {rec.name}")
                else:
                    parts.append(rec.name)
            display = " ".join([p for p in parts if p]).strip()
            if rec.category_id:
                cat = rec.category_id.complete_name or rec.category_id.name
                if cat:
                    display = f"{display} ({cat})" if display else f"({cat})"
            rec.display_name_with_brand = display

    def _compute_template_count(self):
        Template = self.env["fleetone.component.template"]
        for rec in self:
            rec.template_count = Template.search_count([("model_id", "=", rec.id)])

    def _compute_registry_count(self):
        Registry = self.env["fleetone.component.registry"]
        for rec in self:
            rec.registry_count = Registry.search_count([("model_id", "=", rec.id)])

    # -------------------------------------------------------------------------
    # Display Helpers
    # -------------------------------------------------------------------------
    def name_get(self):
        """
        Dropdown akan memakai nama gabungan agar tidak ambigu antar brand.
        """
        res = []
        for rec in self:
            res.append((rec.id, rec.display_name_with_brand or rec.name or ""))
        return res

    # -------------------------------------------------------------------------
    # Constraints / Validations
    # -------------------------------------------------------------------------
    @api.constrains("code")
    def _check_code_format(self):
        for rec in self:
            if rec.code:
                cleaned = rec.code.strip()
                if rec.code != cleaned:
                    raise ValidationError(_("Model Code tidak boleh memiliki spasi di awal/akhir."))
                if " " in rec.code:
                    raise ValidationError(_("Model Code tidak boleh mengandung spasi."))

    @api.constrains("spec_power", "spec_capacity", "spec_weight_kg")
    def _check_positive_specs(self):
        for rec in self:
            if rec.spec_power and rec.spec_power < 0:
                raise ValidationError(_("Power (HP) tidak boleh negatif."))
            if rec.spec_capacity and rec.spec_capacity < 0:
                raise ValidationError(_("Capacity tidak boleh negatif."))
            if rec.spec_weight_kg and rec.spec_weight_kg < 0:
                raise ValidationError(_("Weight (kg) tidak boleh negatif."))

    @api.constrains("spec_life_km", "spec_life_hours")
    def _check_life_values(self):
        for rec in self:
            if rec.spec_life_km and rec.spec_life_km < 0:
                raise ValidationError(_("Expected Life (km) tidak boleh negatif."))
            if rec.spec_life_hours and rec.spec_life_hours < 0:
                raise ValidationError(_("Expected Life (hours) tidak boleh negatif."))

    # -------------------------------------------------------------------------
    # CRUD Overrides
    # -------------------------------------------------------------------------
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get("code"):
                vals["code"] = vals["code"].strip()
            if vals.get("name"):
                vals["name"] = vals["name"].strip()
            if vals.get("spec_capacity_uom"):
                vals["spec_capacity_uom"] = vals["spec_capacity_uom"].strip()
            if vals.get("spec_serial_pattern"):
                vals["spec_serial_pattern"] = vals["spec_serial_pattern"].strip()
        return super().create(vals_list)

    def write(self, vals):
        if vals.get("code"):
            vals["code"] = vals["code"].strip()
        if vals.get("name"):
            vals["name"] = vals["name"].strip()
        if vals.get("spec_capacity_uom"):
            vals["spec_capacity_uom"] = vals["spec_capacity_uom"].strip()
        if vals.get("spec_serial_pattern"):
            vals["spec_serial_pattern"] = vals["spec_serial_pattern"].strip()
        return super().write(vals)

    # -------------------------------------------------------------------------
    # Actions (Smart Buttons)
    # -------------------------------------------------------------------------
    def action_view_templates(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Component Templates"),
            "res_model": "fleetone.component.template",
            "view_mode": "list,form",
            "domain": [("model_id", "=", self.id)],
            "context": {"default_model_id": self.id},
            "target": "current",
        }

    def action_view_registries(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Component Registries"),
            "res_model": "fleetone.component.registry",
            "view_mode": "list,form",
            "domain": [("model_id", "=", self.id)],
            "context": {"search_default_model_id": self.id},
            "target": "current",
        }

    # -------------------------------------------------------------------------
    # Onchange Helpers
    # -------------------------------------------------------------------------
    @api.onchange("product_id")
    def _onchange_product_id(self):
        """
        Jika user pilih product, ambil UoM default dari product agar konsisten.
        """
        for rec in self:
            if rec.product_id and rec.product_id.uom_id:
                rec.uom_id = rec.product_id.uom_id




