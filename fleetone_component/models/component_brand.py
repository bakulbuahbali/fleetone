# -*- coding: utf-8 -*-
# Part of FleetOne. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class FleetOneComponentBrand(models.Model):
    _name = "fleetone.component.brand"
    _description = "FleetOne Component Brand"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "sequence, name, id"

    # -------------------------------------------------------------------------
    # Core Fields
    # -------------------------------------------------------------------------
    active = fields.Boolean(
        default=True,
        tracking=True,
        help="Nonaktifkan brand jika sudah tidak digunakan, tanpa menghapus data historis.",
    )

    sequence = fields.Integer(
        default=10,
        tracking=True,
        help="Urutan tampilan brand pada menu, dropdown, dan laporan.",
    )

    name = fields.Char(
        string="Brand Name",
        required=True,
        index="trigram",
        tracking=True,
        translate=True,
        help="Nama brand/pabrikan komponen. Contoh: Cummins, Allison, ZF, Bridgestone, Bosch, dll.",
    )

    code = fields.Char(
        string="Brand Code",
        index=True,
        tracking=True,
        help="Kode singkat brand (opsional). Contoh: CUM, ALL, ZF, BRI, BOS.",
    )

    description = fields.Text(
        translate=True,
        help="Deskripsi singkat brand/pabrikan komponen.",
    )

    note = fields.Html(
        string="Internal Note",
        sanitize=True,
        sanitize_overridable=True,
        help="Catatan internal (mis. standar klaim garansi, preferensi vendor, dsb.).",
    )

    logo = fields.Image(
        string="Logo",
        max_width=512,
        max_height=512,
        help="Logo brand (opsional). Disarankan PNG transparan.",
    )

    website = fields.Char(
        string="Website",
        tracking=False,
        help="URL website resmi brand (opsional).",
    )

    support_email = fields.Char(
        string="Support Email",
        tracking=False,
        help="Email support brand (opsional).",
    )

    support_phone = fields.Char(
        string="Support Phone",
        tracking=False,
        help="Telepon support brand (opsional).",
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
        help="Company pemilik master brand. Kosongkan jika ingin dipakai lintas company "
             "(opsional; untuk FleetOne biasanya per company).",
    )

    # -------------------------------------------------------------------------
    # Relations / Stats (terhubung ke model lain di modul ini)
    # -------------------------------------------------------------------------
    model_count = fields.Integer(
        string="Models",
        compute="_compute_model_count",
        help="Jumlah model/tipe komponen yang berada di bawah brand ini.",
    )

    template_count = fields.Integer(
        string="Templates",
        compute="_compute_template_count",
        help="Jumlah component template yang memakai brand ini.",
    )

    registry_count = fields.Integer(
        string="Registries",
        compute="_compute_registry_count",
        help="Jumlah unit component (serial) yang terkait brand ini.",
    )

    # -------------------------------------------------------------------------
    # SQL Constraints
    # -------------------------------------------------------------------------
    _fleetone_component_brand_name_company_uniq = models.Constraint(
        'UNIQUE (company_id, name)',
        'Brand Name harus unik per Company.',
    )
    _fleetone_component_brand_code_company_uniq = models.Constraint(
        'UNIQUE (company_id, code)',
        'Brand Code harus unik per Company.',
    )

    # -------------------------------------------------------------------------
    # Compute Methods
    # -------------------------------------------------------------------------
    def _compute_model_count(self):
        Model = self.env["fleetone.component.model"]
        for rec in self:
            rec.model_count = Model.search_count([("brand_id", "=", rec.id)])

    def _compute_template_count(self):
        Template = self.env["fleetone.component.template"]
        for rec in self:
            rec.template_count = Template.search_count([("brand_id", "=", rec.id)])

    def _compute_registry_count(self):
        Registry = self.env["fleetone.component.registry"]
        for rec in self:
            rec.registry_count = Registry.search_count([("brand_id", "=", rec.id)])

    # -------------------------------------------------------------------------
    # Display Helpers
    # -------------------------------------------------------------------------
    def name_get(self):
        """
        Jika code ada, tampilkan agar user cepat mengenali.
        """
        res = []
        for rec in self:
            display = rec.name or ""
            if rec.code:
                display = f"[{rec.code}] {display}"
            res.append((rec.id, display))
        return res

    # -------------------------------------------------------------------------
    # Constraints / Validations
    # -------------------------------------------------------------------------
    @api.constrains("code")
    def _check_code_format(self):
        """
        Code harus rapi (tanpa spasi), dan disarankan uppercase.
        Kita rapikan whitespace dan validasi minimal.
        """
        for rec in self:
            if rec.code:
                cleaned = rec.code.strip()
                if rec.code != cleaned:
                    raise ValidationError(_("Brand Code tidak boleh memiliki spasi di awal/akhir."))
                if " " in rec.code:
                    raise ValidationError(_("Brand Code tidak boleh mengandung spasi."))

    @api.constrains("website")
    def _check_website(self):
        """
        Validasi sederhana; tidak memaksa format URL ketat agar tidak mengganggu input user.
        """
        for rec in self:
            if rec.website and len(rec.website.strip()) < 4:
                raise ValidationError(_("Website terlihat tidak valid."))

    # -------------------------------------------------------------------------
    # CRUD Overrides
    # -------------------------------------------------------------------------
    @api.model_create_multi
    def create(self, vals_list):
        """
        Normalisasi sebelum create.
        """
        for vals in vals_list:
            if vals.get("code"):
                vals["code"] = vals["code"].strip()
            if vals.get("name"):
                vals["name"] = vals["name"].strip()
            if vals.get("website"):
                vals["website"] = vals["website"].strip()
        return super().create(vals_list)

    def write(self, vals):
        """
        Normalisasi sebelum write.
        """
        if vals.get("code"):
            vals["code"] = vals["code"].strip()
        if vals.get("name"):
            vals["name"] = vals["name"].strip()
        if vals.get("website"):
            vals["website"] = vals["website"].strip()
        return super().write(vals)

    # -------------------------------------------------------------------------
    # Actions (Smart Buttons)
    # -------------------------------------------------------------------------
    def action_view_models(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Component Models"),
            "res_model": "fleetone.component.model",
            "view_mode": "list,form",
            "domain": [("brand_id", "=", self.id)],
            "context": {"default_brand_id": self.id},
            "target": "current",
        }

    def action_view_templates(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Component Templates"),
            "res_model": "fleetone.component.template",
            "view_mode": "list,form",
            "domain": [("brand_id", "=", self.id)],
            "context": {"default_brand_id": self.id},
            "target": "current",
        }

    def action_view_registries(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Component Registries"),
            "res_model": "fleetone.component.registry",
            "view_mode": "list,form",
            "domain": [("brand_id", "=", self.id)],
            "context": {"search_default_brand_id": self.id},
            "target": "current",
        }




