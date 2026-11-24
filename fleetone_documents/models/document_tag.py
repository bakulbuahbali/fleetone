# -*- coding: utf-8 -*-

import re

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class FleetoneDocumentTag(models.Model):
    _name = "fleetone.document.tag"
    _inherit = ["mail.thread"]
    _description = "FleetOne Document Tag"
    _order = "sequence, name, id"
    _rec_name = "display_name"

    # =========================================================
    # SQL Constraints
    # =========================================================
    _fleetone_document_tag_code_company_uniq = models.Constraint(
        "unique(company_id, code)",
        "Tag Code must be unique per company.",
    )

    _fleetone_document_tag_name_company_uniq = models.Constraint(
        "unique(company_id, name)",
        "Tag Name must be unique per company.",
    )

    # =========================================================
    # Default Helpers
    # =========================================================
    @api.model
    def _default_company_id(self):
        return self.env.company

    @api.model
    def _default_sequence(self):
        return 10

    @api.model
    def _default_color(self):
        return 0

    @api.model
    def _sanitize_code(self, value):
        value = (value or "").strip().upper()
        value = re.sub(r"[^A-Z0-9]+", "_", value)
        value = re.sub(r"_+", "_", value)
        return value.strip("_")

    @api.model
    def _generate_code(self, name):
        return self._sanitize_code(name)

    @api.model
    def _prepare_create_vals(self, vals):
        prepared_vals = dict(vals)

        if not prepared_vals.get("company_id"):
            prepared_vals["company_id"] = self.env.company.id

        if not prepared_vals.get("code") and prepared_vals.get("name"):
            prepared_vals["code"] = self._generate_code(prepared_vals["name"])

        return prepared_vals

    # =========================================================
    # Core Fields
    # =========================================================
    active = fields.Boolean(
        string="Active",
        default=True,
        help="If unchecked, this tag is archived and hidden from normal searches.",
    )

    company_id = fields.Many2one(
        comodel_name="res.company",
        string="Company",
        required=True,
        default=lambda self: self._default_company_id(),
        index=True,
        help="Company that owns this document tag.",
    )

    name = fields.Char(
        string="Tag Name",
        required=True,
        index=True,
        tracking=True,
        help="Human-readable document tag name, such as Legal, Insurance, Permit, Urgent, Vendor, or Confidential.",
    )

    code = fields.Char(
        string="Tag Code",
        required=True,
        copy=False,
        index=True,
        tracking=True,
        help="Technical code for this tag. Automatically generated from the tag name if left empty.",
    )

    sequence = fields.Integer(
        string="Sequence",
        default=lambda self: self._default_sequence(),
        index=True,
        help="Controls the display order of tags.",
    )

    color = fields.Integer(
        string="Color Index",
        default=lambda self: self._default_color(),
        help="Kanban/list color index for visual identification.",
    )

    category = fields.Selection(
        selection=[
            ("general", "General"),
            ("legal", "Legal"),
            ("compliance", "Compliance"),
            ("insurance", "Insurance"),
            ("finance", "Finance"),
            ("vendor", "Vendor"),
            ("asset", "Asset"),
            ("driver", "Driver"),
            ("vehicle", "Vehicle"),
            ("maintenance", "Maintenance"),
            ("safety", "Safety"),
            ("incident", "Incident"),
            ("confidential", "Confidential"),
            ("archive", "Archive"),
        ],
        string="Category",
        default="general",
        required=True,
        index=True,
        tracking=True,
        help="Functional grouping of the tag for enterprise classification and filtering.",
    )

    tag_scope = fields.Selection(
        selection=[
            ("global", "Global"),
            ("vehicle", "Vehicle"),
            ("driver", "Driver"),
            ("license", "License"),
            ("repair", "Repair"),
            ("trip", "Trip"),
            ("inventory", "Inventory"),
            ("vendor", "Vendor"),
            ("contract", "Contract"),
            ("insurance", "Insurance"),
            ("compliance", "Compliance"),
            ("other", "Other"),
        ],
        string="Scope",
        default="global",
        required=True,
        index=True,
        tracking=True,
        help="Business scope where this tag is most commonly used.",
    )

    is_system = fields.Boolean(
        string="System Tag",
        default=False,
        tracking=True,
        help="Technical flag for seed/system tags. Functional users should not rename or delete these tags carelessly.",
    )

    is_confidential = fields.Boolean(
        string="Confidential",
        default=False,
        tracking=True,
        help="Marks the tag as sensitive or confidential.",
    )

    is_expiry_related = fields.Boolean(
        string="Expiry Related",
        default=False,
        tracking=True,
        help="Indicates that this tag is usually used for documents with expiry monitoring.",
    )

    description = fields.Text(
        string="Description",
        help="Internal explanation, usage note, or business purpose of this tag.",
    )

    note = fields.Text(
        string="Internal Note",
        help="Extra internal notes for administrators or document controllers.",
    )

    # =========================================================
    # Statistics / Computed Fields
    # =========================================================
    document_count = fields.Integer(
        string="Documents",
        compute="_compute_document_count",
        store=False,
        help="Number of document records currently linked to this tag.",
    )

    active_document_count = fields.Integer(
        string="Active Documents",
        compute="_compute_document_count",
        store=False,
        help="Number of active document records currently linked to this tag.",
    )

    expired_document_count = fields.Integer(
        string="Expired Documents",
        compute="_compute_document_count",
        store=False,
        help="Number of expired document records currently linked to this tag.",
    )

    display_name = fields.Char(
        string="Display Name",
        compute="_compute_display_name",
        store=False,
        help="Computed display label combining code and name.",
    )

    # =========================================================
    # Compute Methods
    # =========================================================
    @api.depends("code", "name")
    def _compute_display_name(self):
        for record in self:
            if record.code:
                record.display_name = "[%s] %s" % (record.code, record.name or "")
            else:
                record.display_name = record.name or ""

    def _compute_document_count(self):
        document_model = self.env["fleetone.document"]

        for record in self:
            all_docs = document_model.search_count([
                ("tag_ids", "in", record.id),
            ])
            active_docs = document_model.search_count([
                ("tag_ids", "in", record.id),
                ("active", "=", True),
            ])
            expired_docs = document_model.search_count([
                ("tag_ids", "in", record.id),
                ("expiry_status", "=", "expired"),
            ])

            record.document_count = all_docs
            record.active_document_count = active_docs
            record.expired_document_count = expired_docs

    # =========================================================
    # Constraints
    # =========================================================
    @api.constrains("name")
    def _check_name_not_empty(self):
        for record in self:
            if not (record.name or "").strip():
                raise ValidationError(_("Tag Name cannot be empty."))

    @api.constrains("code")
    def _check_code(self):
        for record in self:
            code = (record.code or "").strip()
            if not code:
                raise ValidationError(_("Tag Code cannot be empty."))

            sanitized = record._sanitize_code(code)
            if code != sanitized:
                raise ValidationError(
                    _(
                        "Tag Code must use only letters, numbers, and underscores. "
                        "Suggested value: %s"
                    ) % sanitized
                )

    @api.constrains("sequence")
    def _check_sequence(self):
        for record in self:
            if record.sequence < 0:
                raise ValidationError(_("Sequence cannot be negative."))

    # =========================================================
    # ORM Overrides
    # =========================================================
    @api.model_create_multi
    def create(self, vals_list):
        prepared_vals_list = [self._prepare_create_vals(vals) for vals in vals_list]
        records = super().create(prepared_vals_list)
        return records

    def write(self, vals):
        vals = dict(vals)

        if "name" in vals and vals.get("name") and not vals.get("code"):
            vals["code"] = self._generate_code(vals["name"])

        if "code" in vals and vals.get("code"):
            vals["code"] = self._sanitize_code(vals["code"])

        return super().write(vals)

    def unlink(self):
        for record in self:
            if record.is_system:
                raise ValidationError(
                    _("You cannot delete a system tag. Please archive it instead.")
                )
            if record.document_count:
                raise ValidationError(
                    _("You cannot delete a tag that is already used by documents. Please archive it instead.")
                )
        return super().unlink()

    # =========================================================
    # Display / Search Helpers
    # =========================================================
    def name_get(self):
        result = []
        for record in self:
            if record.code:
                display_name = "[%s] %s" % (record.code, record.name or "")
            else:
                display_name = record.name or _("Document Tag")
            result.append((record.id, display_name))
        return result

    @api.model
    def name_search(self, name="", domain=None, operator="ilike", limit=100):
        domain = list(domain or [])
        if name:
            search_domain = [
                "|",
                "|",
                ("name", operator, name),
                ("code", operator, name),
                ("category", operator, name),
            ]
            records = self.search(search_domain + domain, limit=limit)
            return records.name_get()

        return super().name_search(
            name=name,
            domain=domain,
            operator=operator,
            limit=limit,
        )

    # =========================================================
    # Actions
    # =========================================================
    def action_view_documents(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Documents"),
            "res_model": "fleetone.document",
            "view_mode": "list,form,kanban",
            "domain": [("tag_ids", "in", self.id)],
            "context": {
                "default_tag_ids": [(6, 0, [self.id])],
                "search_default_tag_ids": [self.id],
            },
        }

    def action_archive_tag(self):
        self.write({"active": False})

    def action_activate_tag(self):
        self.write({"active": True})

    # =========================================================
    # Business Helpers
    # =========================================================
    def _get_usage_summary(self):
        self.ensure_one()
        return {
            "tag_id": self.id,
            "tag_name": self.name,
            "tag_code": self.code,
            "category": self.category,
            "tag_scope": self.tag_scope,
            "document_count": self.document_count,
            "active_document_count": self.active_document_count,
            "expired_document_count": self.expired_document_count,
            "is_confidential": self.is_confidential,
            "is_expiry_related": self.is_expiry_related,
        }

    def _prepare_copy_vals(self, default=None):
        self.ensure_one()
        default = dict(default or {})
        default.setdefault("name", _("%s Copy") % (self.name or ""))
        default.setdefault("code", self._generate_code(default["name"]))
        default.setdefault("is_system", False)
        return default

    def copy(self, default=None):
        self.ensure_one()
        return super().copy(default=self._prepare_copy_vals(default))

    # =========================================================
    # Onchange
    # =========================================================
    @api.onchange("name")
    def _onchange_name(self):
        for record in self:
            if record.name and not record.code:
                record.code = record._generate_code(record.name)

    @api.onchange("category")
    def _onchange_category(self):
        for record in self:
            if record.category == "confidential":
                record.is_confidential = True
            elif record.category == "archive":
                record.active = False

