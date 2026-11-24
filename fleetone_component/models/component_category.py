# -*- coding: utf-8 -*-
# Part of FleetOne. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class FleetOneComponentCategory(models.Model):
    _name = "fleetone.component.category"
    _description = "FleetOne Component Category"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "sequence, complete_name, id"

    # Enable hierarchical categories (parent/child) with fast path search
    _parent_name = "parent_id"
    _parent_store = True

    # -------------------------------------------------------------------------
    # Core Fields
    # -------------------------------------------------------------------------
    active = fields.Boolean(
        default=True,
        tracking=True,
        help="Nonaktifkan kategori jika sudah tidak digunakan, tanpa menghapus data historis.",
    )

    sequence = fields.Integer(
        default=10,
        tracking=True,
        help="Urutan tampilan kategori pada menu, dropdown, dan laporan.",
    )

    name = fields.Char(
        string="Category Name",
        required=True,
        index="trigram",
        tracking=True,
        translate=True,
        help="Nama kategori komponen. Contoh: Engine, Transmission, Differential, Electrical, dll.",
    )

    code = fields.Char(
        string="Category Code",
        index=True,
        tracking=True,
        help="Kode singkat kategori (opsional). Contoh: ENG, TRN, DIF, ELEC.",
    )

    description = fields.Text(
        tracking=False,
        translate=True,
        help="Deskripsi kategori untuk membantu standardisasi klasifikasi komponen.",
    )

    note = fields.Html(
        string="Internal Note",
        sanitize=True,
        sanitize_overridable=True,
        help="Catatan internal kategori (mis. standar inspeksi/PM, aturan penamaan, dll.).",
    )

    color = fields.Integer(
        default=0,
        help="Warna label untuk tampilan kanban (opsional).",
    )

    # -------------------------------------------------------------------------
    # Company / Multi-company
    # -------------------------------------------------------------------------
    company_id = fields.Many2one(
        "res.company",
        string="Company",
        default=lambda self: self.env.company,
        index=True,
        tracking=True,
        help="Company pemilik kategori. Setiap company bisa punya katalog kategori sendiri.",
    )

    # -------------------------------------------------------------------------
    # Hierarchy
    # -------------------------------------------------------------------------
    parent_id = fields.Many2one(
        "fleetone.component.category",
        string="Parent Category",
        index=True,
        tracking=True,
        ondelete="restrict",
        help="Kategori induk untuk membentuk hirarki (mis. Powertrain > Engine).",
    )

    parent_path = fields.Char(index=True)

    child_ids = fields.One2many(
        "fleetone.component.category",
        "parent_id",
        string="Child Categories",
        help="Daftar kategori turunan dari kategori ini.",
    )

    complete_name = fields.Char(
        string="Complete Name",
        compute="_compute_complete_name",
        store=True,
        recursive=True,
        index=True,
        help="Nama lengkap dalam format hirarki (mis. Powertrain / Engine).",
    )

    child_count = fields.Integer(
        string="Child Count",
        compute="_compute_child_count",
        help="Jumlah kategori turunan (langsung).",
    )

    # -------------------------------------------------------------------------
    # Stats / Relations (disiapkan untuk integrasi model lain)
    # -------------------------------------------------------------------------
    template_count = fields.Integer(
        string="Templates",
        compute="_compute_template_count",
        help="Jumlah component template yang memakai kategori ini.",
    )

    # -------------------------------------------------------------------------
    # SQL Constraints
    # -------------------------------------------------------------------------
    _fleetone_component_category_code_company_uniq = models.Constraint(
        'UNIQUE (company_id, code)',
        'Category Code harus unik per Company.',
    )

    # -------------------------------------------------------------------------
    # Compute Methods
    # -------------------------------------------------------------------------
    @api.depends("name", "parent_id.complete_name")
    def _compute_complete_name(self):
        """
        Compute name with hierarchy path.
        Store=True so it can be searched/sorted efficiently.
        """
        for rec in self:
            if rec.parent_id:
                # Use parent's complete_name so it naturally cascades
                parent_name = rec.parent_id.complete_name or rec.parent_id.name or ""
                if parent_name:
                    rec.complete_name = f"{parent_name} / {rec.name or ''}".strip()
                else:
                    rec.complete_name = rec.name or ""
            else:
                rec.complete_name = rec.name or ""

    def _compute_child_count(self):
        for rec in self:
            rec.child_count = len(rec.child_ids)

    def _compute_template_count(self):
        """
        Menghitung jumlah template komponen yang memakai kategori ini.
        Model template akan dibuat di modul yang sama: fleetone.component.template
        """
        Template = self.env["fleetone.component.template"]
        for rec in self:
            rec.template_count = Template.search_count([("category_id", "=", rec.id)])

    # -------------------------------------------------------------------------
    # Display Helpers
    # -------------------------------------------------------------------------
    def name_get(self):
        """
        Gunakan complete_name agar dropdown jelas untuk kategori bertingkat.
        """
        res = []
        for rec in self:
            display = rec.complete_name or rec.name or ""
            # Tambahkan code jika ada (opsional)
            if rec.code:
                display = f"[{rec.code}] {display}"
            res.append((rec.id, display))
        return res

    # -------------------------------------------------------------------------
    # Constraints / Validations
    # -------------------------------------------------------------------------
    @api.constrains("parent_id")
    def _check_parent_recursion(self):
        """
        Mencegah recursion loop: A -> B -> A
        Odoo menyediakan helper _check_recursion()
        """
        if not self._check_recursion():
            raise ValidationError(_("Hierarki kategori tidak valid (recursion terdeteksi)."))

    @api.constrains("code")
    def _check_code_format(self):
        """
        Code harus sederhana (tanpa spasi depan/belakang), dan disarankan uppercase.
        Kita tidak memaksa uppercase total karena beberapa user perlu variasi,
        tapi kita rapikan whitespace.
        """
        for rec in self:
            if rec.code:
                cleaned = rec.code.strip()
                if rec.code != cleaned:
                    raise ValidationError(_("Category Code tidak boleh memiliki spasi di awal/akhir."))

    # -------------------------------------------------------------------------
    # CRUD Overrides
    # -------------------------------------------------------------------------
    @api.model_create_multi
    def create(self, vals_list):
        """
        Normalisasi nilai sebelum create.
        """
        for vals in vals_list:
            if vals.get("code"):
                vals["code"] = vals["code"].strip()
            if vals.get("name"):
                vals["name"] = vals["name"].strip()
        return super().create(vals_list)

    def write(self, vals):
        """
        Normalisasi nilai sebelum write.
        """
        if vals.get("code"):
            vals["code"] = vals["code"].strip()
        if vals.get("name"):
            vals["name"] = vals["name"].strip()
        return super().write(vals)

    # -------------------------------------------------------------------------
    # Actions (Smart Buttons)
    # -------------------------------------------------------------------------
    def action_view_templates(self):
        """
        Smart button: buka daftar component templates dalam kategori ini.
        """
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Component Templates"),
            "res_model": "fleetone.component.template",
            "view_mode": "list,form",
            "domain": [("category_id", "=", self.id)],
            "context": {
                "default_category_id": self.id,
            },
            "target": "current",
        }




