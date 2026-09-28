# -*- coding: utf-8 -*-
# Part of FleetOne (Odoo 19 CE). See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class FleetoneTrackerLocation(models.Model):
    _name = "fleetone.tracker.location"
    _description = "FleetOne Tracker Location"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "sequence, code, name, id"
    _rec_name = "display_name"

    _fleetone_tracker_location_company_code_uniq = models.Constraint(
        "unique(company_id, code)",
        "Tracker Location Code must be unique per company."
    )

    # =========================================================
    # Core Fields
    # =========================================================

    active = fields.Boolean(
        string="Active",
        default=True,
        tracking=True,
    )
    sequence = fields.Integer(
        string="Sequence",
        default=10,
        help="Controls the display order of tracker locations.",
    )
    company_id = fields.Many2one(
        comodel_name="res.company",
        string="Company",
        default=lambda self: self.env.company,
        required=True,
        index=True,
        tracking=True,
    )
    currency_id = fields.Many2one(
        comodel_name="res.currency",
        string="Currency",
        related="company_id.currency_id",
        store=True,
        readonly=True,
    )

    code = fields.Char(
        string="Location Code",
        required=True,
        index=True,
        tracking=True,
        help="Technical and business code of the tracker location.",
    )
    name = fields.Char(
        string="Location Name",
        required=True,
        tracking=True,
    )
    display_name = fields.Char(
        string="Display Name",
        compute="_compute_display_name",
        store=True,
        index=True,
    )

    location_type = fields.Selection(
        selection=[
            ("customer", "Customer"),
            ("vendor", "Vendor"),
            ("location", "Location"),
            ("shop", "Shop"),
            ("yard", "Yard"),
            ("other", "Other"),
        ],
        string="Location Type",
        required=True,
        default="location",
        tracking=True,
        help=(
            "Used by the tracker module to classify where a vehicle or equipment "
            "is currently assigned or parked."
        ),
    )

    # =========================================================
    # Partner / Physical Reference
    # =========================================================

    partner_id = fields.Many2one(
        comodel_name="res.partner",
        string="Related Partner",
        tracking=True,
        help="Optional partner linked to this location, typically for customer or vendor locations.",
    )
    street = fields.Char(
        string="Street",
        help="Optional location street address.",
    )
    street2 = fields.Char(
        string="Street2",
        help="Optional location address continuation.",
    )
    city = fields.Char(
        string="City",
    )
    state_id = fields.Many2one(
        comodel_name="res.country.state",
        string="State",
    )
    zip = fields.Char(
        string="ZIP",
    )
    country_id = fields.Many2one(
        comodel_name="res.country",
        string="Country",
    )
    phone = fields.Char(
        string="Phone",
    )
    mobile = fields.Char(
        string="Mobile",
    )
    email = fields.Char(
        string="Email",
    )
    contact_person = fields.Char(
        string="Contact Person",
        help="Main operational contact for this location.",
    )

    # =========================================================
    # Operational Flags
    # =========================================================

    is_inventory_location = fields.Boolean(
        string="Inventory Location",
        default=False,
        tracking=True,
        help=(
            "Enable this when the location is also used for inventory tracking. "
            "This mirrors the original concept where certain locations track inventory."
        ),
    )
    is_billing_location = fields.Boolean(
        string="Billing Location",
        default=False,
        tracking=True,
        help="Enable this if units assigned here may generate billable revenue.",
    )
    is_repair_location = fields.Boolean(
        string="Repair / Service Location",
        default=False,
        tracking=True,
        help="Enable this if the location is commonly used for vendor repair or workshop staging.",
    )
    is_default_tracker_location = fields.Boolean(
        string="Default Tracker Location",
        default=False,
        tracking=True,
        help="Mark this location as the default tracker location for the company.",
    )

    # =========================================================
    # Optional Billing Defaults
    # =========================================================

    default_billing_enabled = fields.Boolean(
        string="Default Billing Enabled",
        default=False,
        help="When enabled, new transfers/history at this location may default to billable mode.",
    )
    default_billing_cycle = fields.Selection(
        selection=[
            ("hour", "Per Hour"),
            ("day", "Per Day"),
            ("week", "Per Week"),
            ("month", "Per Month"),
            ("fixed", "Fixed"),
        ],
        string="Default Billing Cycle",
        default="day",
        help="Default billing cycle suggested when a unit is transferred here.",
    )
    default_billing_rate = fields.Monetary(
        string="Default Billing Rate",
        currency_field="currency_id",
        help="Default billing rate suggested when a unit is transferred here.",
    )
    default_minimum_amount = fields.Monetary(
        string="Default Minimum Amount",
        currency_field="currency_id",
        help="Optional minimum amount suggested for billing at this location.",
    )

    # =========================================================
    # Notes
    # =========================================================

    note = fields.Text(
        string="Internal Notes",
        help="Internal operational notes for this tracker location.",
    )

    # =========================================================
    # Relations
    # =========================================================

    tracker_unit_ids = fields.One2many(
        comodel_name="fleetone.tracker.unit",
        inverse_name="current_location_id",
        string="Current Units",
    )
    tracker_unit_count = fields.Integer(
        string="Current Unit Count",
        compute="_compute_tracker_unit_count",
    )

    history_ids = fields.One2many(
        comodel_name="fleetone.tracker.history",
        inverse_name="location_id",
        string="Tracker History",
    )
    history_count = fields.Integer(
        string="History Count",
        compute="_compute_history_count",
    )

    # =========================================================
    # Compute
    # =========================================================

    @api.depends("code", "name")
    def _compute_display_name(self):
        for record in self:
            if record.code and record.name:
                record.display_name = "[%s] %s" % (record.code, record.name)
            else:
                record.display_name = record.code or record.name or False

    def _compute_tracker_unit_count(self):
        grouped = self.env["fleetone.tracker.unit"].read_group(
            domain=[("current_location_id", "in", self.ids)],
            fields=["current_location_id"],
            groupby=["current_location_id"],
        )
        count_map = {
            item["current_location_id"][0]: item["current_location_id_count"]
            for item in grouped
            if item.get("current_location_id")
        }
        for record in self:
            record.tracker_unit_count = count_map.get(record.id, 0)

    def _compute_history_count(self):
        grouped = self.env["fleetone.tracker.history"].read_group(
            domain=[("location_id", "in", self.ids)],
            fields=["location_id"],
            groupby=["location_id"],
        )
        count_map = {
            item["location_id"][0]: item["location_id_count"]
            for item in grouped
            if item.get("location_id")
        }
        for record in self:
            record.history_count = count_map.get(record.id, 0)

    # =========================================================
    # Onchange
    # =========================================================

    @api.onchange("partner_id")
    def _onchange_partner_id(self):
        for record in self:
            partner = record.partner_id
            if not partner:
                continue

            if not record.name:
                record.name = partner.name
            if not record.street:
                record.street = partner.street
            if not record.street2:
                record.street2 = partner.street2
            if not record.city:
                record.city = partner.city
            if not record.state_id:
                record.state_id = partner.state_id
            if not record.zip:
                record.zip = partner.zip
            if not record.country_id:
                record.country_id = partner.country_id
            if not record.phone:
                record.phone = partner.phone
            if not record.mobile:
                record.mobile = partner.mobile
            if not record.email:
                record.email = partner.email

    @api.onchange("location_type")
    def _onchange_location_type(self):
        for record in self:
            if record.location_type in ("customer", "vendor"):
                if record.partner_id and not record.name:
                    record.name = record.partner_id.name

            if record.location_type == "shop":
                record.is_repair_location = True

    # =========================================================
    # Constraints
    # =========================================================

    @api.constrains("code")
    def _check_code(self):
        for record in self:
            if not record.code:
                continue

            normalized = record.code.strip()
            if not normalized:
                raise ValidationError(_("Location Code cannot be empty or whitespace only."))

            record_code = normalized.upper()
            invalid_chars = set('<>"\'`')
            if any(char in invalid_chars for char in record_code):
                raise ValidationError(
                    _("Location Code contains invalid characters: < > \" ' `")
                )

    @api.constrains("default_billing_rate", "default_minimum_amount")
    def _check_billing_defaults(self):
        for record in self:
            if record.default_billing_rate < 0:
                raise ValidationError(_("Default Billing Rate cannot be negative."))
            if record.default_minimum_amount < 0:
                raise ValidationError(_("Default Minimum Amount cannot be negative."))

    @api.constrains("location_type", "partner_id")
    def _check_partner_relevance(self):
        for record in self:
            if record.location_type in ("customer", "vendor") and not record.partner_id:
                # tidak dibuat required mutlak di field level supaya XML/data migration tetap fleksibel,
                # tapi tetap dijaga secara bisnis.
                raise ValidationError(
                    _("Customer and Vendor tracker locations must have a Related Partner.")
                )

    @api.constrains("is_default_tracker_location", "company_id", "active")
    def _check_single_default_location(self):
        for record in self.filtered(lambda r: r.is_default_tracker_location and r.active):
            others = self.search_count([
                ("id", "!=", record.id),
                ("company_id", "=", record.company_id.id),
                ("is_default_tracker_location", "=", True),
                ("active", "=", True),
            ])
            if others:
                raise ValidationError(
                    _("Only one active Default Tracker Location is allowed per company.")
                )

    # =========================================================
    # ORM Overrides
    # =========================================================

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            code = (vals.get("code") or "").strip()
            if code:
                vals["code"] = code.upper()

            if vals.get("location_type") == "shop" and "is_repair_location" not in vals:
                vals["is_repair_location"] = True

        records = super().create(vals_list)
        return records

    def write(self, vals):
        vals = dict(vals)

        if "code" in vals and vals.get("code"):
            vals["code"] = vals["code"].strip().upper()

        if vals.get("location_type") == "shop" and "is_repair_location" not in vals:
            vals["is_repair_location"] = True

        return super().write(vals)

    # =========================================================
    # Name Search / Display
    # =========================================================

    @api.model
    def name_search(self, name="", domain=None, operator="ilike", limit=100):
        domain = list(domain or [])

        if name:
            domain = [
                "|",
                "|",
                ("code", operator, name),
                ("name", operator, name),
                ("partner_id.name", operator, name),
            ] + domain

        return super().name_search(
            name=name,
            domain=domain,
            operator=operator,
            limit=limit,
        )

    # =========================================================
    # Helpers
    # =========================================================

    def _prepare_location_snapshot_vals(self):
        self.ensure_one()
        return {
            "current_location_id": self.id,
            "current_location_type": self.location_type,
            "current_location_code": self.code,
            "current_location_name": self.name,
            "current_partner_id": self.partner_id.id or False,
        }

    def action_set_as_default(self):
        for record in self:
            existing_defaults = self.search([
                ("company_id", "=", record.company_id.id),
                ("is_default_tracker_location", "=", True),
                ("id", "!=", record.id),
            ])
            if existing_defaults:
                existing_defaults.write({"is_default_tracker_location": False})
            record.write({"is_default_tracker_location": True})
        return True

    # =========================================================
    # Smart Buttons / Actions
    # =========================================================

    def action_open_current_units(self):
        self.ensure_one()
        action = self.env.ref(
            "fleetone_tracker.action_fleetone_tracker_unit",
            raise_if_not_found=False,
        )
        if not action:
            return True

        result = action.read()[0]
        result["domain"] = [("current_location_id", "=", self.id)]
        result["context"] = {
            "search_default_current_location_id": self.id,
            "default_current_location_id": self.id,
        }
        return result

    def action_open_history(self):
        self.ensure_one()
        action = self.env.ref(
            "fleetone_tracker.action_fleetone_tracker_history",
            raise_if_not_found=False,
        )
        if not action:
            return True

        result = action.read()[0]
        result["domain"] = [("location_id", "=", self.id)]
        result["context"] = {
            "default_location_id": self.id,
            "search_default_location_id": self.id,
        }
        return result

    def action_open_partner(self):
        self.ensure_one()
        if not self.partner_id:
            return True

        return {
            "type": "ir.actions.act_window",
            "name": _("Related Partner"),
            "res_model": "res.partner",
            "view_mode": "form",
            "res_id": self.partner_id.id,
            "target": "current",
        }

