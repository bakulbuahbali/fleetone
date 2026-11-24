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
    require_outside_repair = fields.Boolean(string="Outside Repair", default=False)
    require_parts_supplier = fields.Boolean(string="Parts Supplier")
    require_vehicle_supplier = fields.Boolean(string="Vehicle Supplier")
    search_scope = fields.Selection([
        ("maintenance", "Vendors with Maintenance History"),
        ("all", "All Qualified Vendors"),
    ], default="maintenance", required=True)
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

        if self.company_id not in self.env.companies:
            raise ValidationError(_("Select one of your allowed companies."))
        evidence = self._maintenance_evidence()
        domain = self._vendor_domain()
        if self.search_scope == "maintenance":
            domain.append(("id", "in", list(evidence)))
        vendors = self.env["fleetone.vendor"].find_vendors_by_zip(
            query, limit=self.limit, domain=domain)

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
                    "maintenance_count": len(evidence.get(vendor.id, {}).get("keys", set())),
                    "last_service_date": evidence.get(vendor.id, {}).get("last_date", False),
                    "unit_summary": ", ".join(sorted(evidence.get(vendor.id, {}).get("units", set()))),
                })
            )
        self.write({"result_line_ids": lines})
        return self.action_open()

    def _maintenance_evidence(self):
        """Read owner evidence with the caller's ACLs; never bypass record rules.

        Count distinct ROs; a header and multiple labor lines are one repair.
        Confirmed standalone service history remains a separate evidence item.
        """
        self.ensure_one()
        result = {}

        def add(vendor_id, key, when, vehicle):
            item = result.setdefault(vendor_id, {"keys": set(), "last_date": False, "units": set()})
            item["keys"].add(key)
            day = fields.Date.to_date(when) if when else False
            if day and (not item["last_date"] or day > item["last_date"]):
                item["last_date"] = day
            if vehicle:
                item["units"].add(vehicle.display_name)

        History = self.env["fleetone.vendor.history"]
        for line in History.search([
            ("company_id", "=", self.company_id.id),
            ("event_type", "=", "service"), ("state", "=", "confirmed"),
        ]):
            key = ((line.source_model, line.source_res_id) if line.source_model and line.source_res_id
                   else (line._name, line.id))
            # Labor-linked events normalize to the same RO identity.
            if line.source_model == "fleetone.repair.labor" and line.source_res_id:
                Labor = self.env[line.source_model] if line.source_model in self.env.registry.models else False
                if Labor is not False and Labor.has_access("read"):
                    labor = Labor.search([("id", "=", line.source_res_id)], limit=1)
                    if labor:
                        key = ("fleetone.repair.order", labor.repair_order_id.id)
            add(line.vendor_id.id, key, line.date, line.vehicle_id)

        if "fleetone.repair.order" in self.env.registry.models:
            Order = self.env["fleetone.repair.order"]
            if Order.has_access("read"):
                for order in Order.search([
                    ("company_id", "=", self.company_id.id), ("state", "=", "closed"),
                    ("vendor_id", "!=", False),
                ]):
                    add(order.vendor_id.id, (Order._name, order.id), order.close_date or order.open_date, order.vehicle_id)
        if "fleetone.repair.labor" in self.env.registry.models:
            Labor = self.env["fleetone.repair.labor"]
            if Labor.has_access("read"):
                for line in Labor.search([
                    ("company_id", "=", self.company_id.id), ("vendor_id", "!=", False),
                    ("repair_order_id.state", "=", "closed"),
                ]):
                    order = line.repair_order_id
                    add(line.vendor_id.id, ("fleetone.repair.order", order.id), order.close_date or order.open_date, order.vehicle_id)
        return result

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
    maintenance_count = fields.Integer(readonly=True)
    last_service_date = fields.Date(readonly=True)
    unit_summary = fields.Char(readonly=True)

    def action_open_history(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window", "name": _("Vendor Service History"),
            "res_model": "fleetone.vendor.history", "view_mode": "list,form",
            "domain": [("vendor_id", "=", self.vendor_id.id), ("event_type", "=", "service"),
                       ("company_id", "=", self.wizard_id.company_id.id)],
            "context": {"create": False},
        }

    def action_open_repairs(self):
        self.ensure_one()
        if "fleetone.repair.order" not in self.env.registry.models:
            raise ValidationError(_("Install FleetOne Repair to open Repair Orders."))
        return {
            "type": "ir.actions.act_window", "name": _("Vendor Repair Orders"),
            "res_model": "fleetone.repair.order", "view_mode": "list,form",
            "domain": [("company_id", "=", self.wizard_id.company_id.id), ("state", "=", "closed"),
                       "|", ("vendor_id", "=", self.vendor_id.id),
                       ("labor_ids.vendor_id", "=", self.vendor_id.id)],
            "context": {"create": False},
        }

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

