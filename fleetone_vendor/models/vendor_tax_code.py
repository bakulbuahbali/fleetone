
# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class FleetOneVendorTaxCode(models.Model):
    _name = "fleetone.vendor.tax.code"
    _description = "FleetOne Vendor Tax Code"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "code, name, id"

    # =========================
    # Core Identity
    # =========================
    active = fields.Boolean(default=True, tracking=True)

    company_id = fields.Many2one(
        "res.company",
        string="Company",
        default=lambda self: self.env.company,
        index=True,
        tracking=True,
        help="Multi-company scope. Tax codes can be unique per company.",
    )

    code = fields.Char(
        string="Tax Code",
        required=True,
        index=True,
        tracking=True,
        copy=False,
        help="Kode pajak (mis. FL, TX, VAT10, dst). Mengacu konsep Tax Code di master table.",
    )

    name = fields.Char(
        string="Description",
        required=True,
        tracking=True,
        help="Nama/Deskripsi Tax Code (mis. Florida Sales Tax, VAT 10%, dll).",
    )

    # =========================
    # Rates (Percent)
    # - FleetWise: Part Tax Rate & Labor Rate (lihat Tax Code Form)
    # =========================
    part_tax_rate = fields.Float(
        string="Part Tax Rate (%)",
        digits=(16, 4),
        default=0.0,
        tracking=True,
        help="Persentase pajak untuk pembelian parts/material.",
    )

    labor_tax_rate = fields.Float(
        string="Labor Tax Rate (%)",
        digits=(16, 4),
        default=0.0,
        tracking=True,
        help="Persentase pajak untuk jasa/labor bila diperlukan (opsional tergantung kebijakan).",
    )

    # Optional: dipakai jika ada kebutuhan cost calculation yang sama (parts + labor)
    default_tax_rate = fields.Float(
        string="Default Tax Rate (%)",
        digits=(16, 4),
        compute="_compute_default_tax_rate",
        store=True,
        help="Nilai default untuk pemakaian umum. Jika labor_tax_rate diisi, gunakan labor_tax_rate; "
             "jika tidak, fallback ke part_tax_rate.",
    )

    # =========================
    # Audit / Notes
    # =========================
    note = fields.Text(string="Internal Notes")

    # =========================
    # SQL Constraints
    # =========================
    _tax_code_company_unique = models.Constraint(
        "UNIQUE (company_id, code)",
        "Tax Code must be unique per company.",
    )

    # =========================
    # Compute
    # =========================
    @api.depends("part_tax_rate", "labor_tax_rate")
    def _compute_default_tax_rate(self):
        for rec in self:
            rec.default_tax_rate = rec.labor_tax_rate if rec.labor_tax_rate else rec.part_tax_rate

    # =========================
    # Validations
    # =========================
    @api.constrains("part_tax_rate", "labor_tax_rate")
    def _check_tax_rates_range(self):
        for rec in self:
            for field_name, label in [
                ("part_tax_rate", _("Part Tax Rate")),
                ("labor_tax_rate", _("Labor Tax Rate")),
            ]:
                rate = rec[field_name] or 0.0
                if rate < 0.0 or rate > 100.0:
                    raise ValidationError(_("%s must be between 0 and 100.") % label)

    @api.constrains("code")
    def _check_code_normalized(self):
        """
        Guardrail kecil agar kode stabil:
        - Trim whitespace
        - Disallow empty after trim
        """
        for rec in self:
            if rec.code:
                normalized = rec.code.strip()
                if not normalized:
                    raise ValidationError(_("Tax Code cannot be empty."))
                # Auto-normalize
                if rec.code != normalized:
                    rec.code = normalized

    # =========================
    # Display Helpers
    # =========================
    def name_get(self):
        result = []
        for rec in self:
            display = f"[{rec.code}] {rec.name}"
            result.append((rec.id, display))
        return result

