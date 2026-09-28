
# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class FleetOneVendorLookupWizard(models.TransientModel):
    _name = "fleetone.vendor.lookup.wizard"
    _description = "FleetOne Vendor ZIP Locator"

    company_id = fields.Many2one(
        "res.company",
        required=True,
        default=lambda self: self.env.company,
    )
    zip_query = fields.Char(
        string="ZIP / Postal Prefix",
        required=True,
        help="Enter all or part of a ZIP/postal code, matching FleetWise Vendor History behavior.",
    )
    require_outside_repair = fields.Boolean(string="Outside Repair", default=True)
    require_parts_supplier = fields.Boolean(string="Parts Supplier")
    require_vehicle_supplier = fields.Boolean(string="Vehicle Supplier")
    limit = fields.Integer(default=50)
    result_count = fields.Integer(compute="_compute_result_count")
    result_line_ids = fields.One2many(
        "fleetone.vendor.lookup.result",
        "wizard_id",
        string="Matching Vendors",
        readonly=True,
    )

    @api.depends("result_line_ids")
    def _compute_result_count(self):
        for rec in self:
            rec.result_count = len(rec.result_line_ids)

    def _vendor_domain(self):
        self.ensure_one()
        domain = [("company_id", "=", self.company_id.id), ("active", "=", True)]
        if self.require_outside_repair:
            domain.append(("is_outside_repair_vendor", "=", True))
        if self.require_parts_supplier:
            domain.append(("is_parts_supplier", "=", True))
        if self.require_vehicle_supplier:
            domain.append(("is_vehicle_supplier", "=", True))
        return domain

    def action_search(self):
        self.ensure_one()
        query = (self.zip_query or "").strip()
        if not query:
            raise ValidationError(_("Enter all or part of a ZIP/postal code."))
        if self.limit <= 0 or self.limit > 500:
            raise ValidationError(_("Result limit must be between 1 and 500."))

        vendors = self.env["fleetone.vendor"].find_vendors_by_zip(query, limit=self.limit)
        vendors = vendors.filtered_domain(self._vendor_domain())

        self.result_line_ids.unlink()
        lines = []
        for vendor in vendors[: self.limit]:
            lines.append(
                (0, 0, {
                    "vendor_id": vendor.id,
                    "vendor_code": vendor.code,
                    "vendor_name": vendor.name,
                    "zip": vendor.zip,
                    "city": vendor.city,
                    "phone": vendor.phone,
                    "compliance_status": vendor.compliance_status,
                    "rating_avg": vendor.rating_avg,
                })
            )
        self.write({"result_line_ids": lines})
        return self.action_open()

    def action_open(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Locate Vendor by ZIP"),
            "res_model": self._name,
            "res_id": self.id,
            "view_mode": "form",
            "target": "new",
        }


class FleetOneVendorLookupResult(models.TransientModel):
    _name = "fleetone.vendor.lookup.result"
    _description = "FleetOne Vendor ZIP Locator Result"
    _order = "vendor_code, vendor_name"

    wizard_id = fields.Many2one(
        "fleetone.vendor.lookup.wizard",
        required=True,
        ondelete="cascade",
    )
    vendor_id = fields.Many2one("fleetone.vendor", required=True, readonly=True)
    vendor_code = fields.Char(readonly=True)
    vendor_name = fields.Char(readonly=True)
    zip = fields.Char(readonly=True)
    city = fields.Char(readonly=True)
    phone = fields.Char(readonly=True)
    compliance_status = fields.Selection(
        related="vendor_id.compliance_status",
        readonly=True,
    )
    rating_avg = fields.Float(readonly=True)

    def action_open_vendor(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Vendor"),
            "res_model": "fleetone.vendor",
            "res_id": self.vendor_id.id,
            "view_mode": "form",
            "target": "current",
        }

