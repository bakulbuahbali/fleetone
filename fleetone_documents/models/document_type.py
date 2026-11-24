# -*- coding: utf-8 -*-

import re

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class FleetoneDocumentType(models.Model):
    _name = "fleetone.document.type"
    _inherit = ["mail.thread"]
    _description = "FleetOne Document Type"
    _order = "sequence, name, id"
    _rec_name = "display_name"

    # =========================================================
    # SQL Constraints
    # =========================================================
    _fleetone_document_type_code_company_uniq = models.Constraint(
        "unique(company_id, code)",
        "Document Type Code must be unique per company.",
    )

    _fleetone_document_type_name_company_uniq = models.Constraint(
        "unique(company_id, name)",
        "Document Type Name must be unique per company.",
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
    def _default_reminder_days(self):
        return 30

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

        if "default_reminder_days" not in prepared_vals:
            prepared_vals["default_reminder_days"] = self._default_reminder_days()

        return prepared_vals

    # =========================================================
    # Core Fields
    # =========================================================
    active = fields.Boolean(
        string="Active",
        default=True,
        help="If unchecked, this document type is archived and hidden from normal searches.",
    )

    company_id = fields.Many2one(
        comodel_name="res.company",
        string="Company",
        required=True,
        default=lambda self: self._default_company_id(),
        index=True,
        help="Company that owns this document type.",
    )

    name = fields.Char(
        string="Document Type Name",
        required=True,
        index=True,
        tracking=True,
        help="Human-readable name such as Registration, Insurance, Permit, Invoice, Photo, or Contract.",
    )

    code = fields.Char(
        string="Type Code",
        required=True,
        copy=False,
        index=True,
        tracking=True,
        help="Technical code for the document type. Automatically generated from the name if left empty.",
    )

    sequence = fields.Integer(
        string="Sequence",
        default=lambda self: self._default_sequence(),
        index=True,
        help="Controls the display order of document types.",
    )

    color = fields.Integer(
        string="Color Index",
        default=0,
        help="Kanban/list color index for visual identification.",
    )

    category = fields.Selection(
        selection=[
            ("general", "General"),
            ("legal", "Legal"),
            ("compliance", "Compliance"),
            ("insurance", "Insurance"),
            ("finance", "Finance"),
            ("asset", "Asset"),
            ("driver", "Driver"),
            ("vehicle", "Vehicle"),
            ("maintenance", "Maintenance"),
            ("safety", "Safety"),
            ("incident", "Incident"),
            ("image", "Image"),
            ("contract", "Contract"),
            ("license", "License"),
            ("certificate", "Certificate"),
            ("other", "Other"),
        ],
        string="Category",
        default="general",
        required=True,
        index=True,
        tracking=True,
        help="Functional grouping of the document type for enterprise classification and filtering.",
    )

    applies_to = fields.Selection(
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
            ("component", "Component"),
            ("other", "Other"),
        ],
        string="Applies To",
        default="global",
        required=True,
        index=True,
        tracking=True,
        help="Primary business object where this document type is usually applied.",
    )

    description = fields.Text(
        string="Description",
        help="Internal explanation or business note for this document type.",
    )

    note = fields.Text(
        string="Internal Note",
        help="Extra internal notes for administrators or document controllers.",
    )

    is_system = fields.Boolean(
        string="System Type",
        default=False,
        tracking=True,
        help="Technical flag for seed/system document types. Functional users should not rename or delete these types carelessly.",
    )

    requires_expiry = fields.Boolean(
        string="Requires Expiry Monitoring",
        default=False,
        tracking=True,
        help="Enable expiry monitoring for documents using this type.",
    )

    default_reminder_days = fields.Integer(
        string="Default Reminder Days",
        default=lambda self: self._default_reminder_days(),
        tracking=True,
        help="Default number of days before expiry when a reminder should be triggered for documents of this type.",
    )

    requires_partner = fields.Boolean(
        string="Requires Related Partner",
        default=False,
        tracking=True,
        help="Indicates whether documents of this type should normally specify a related partner.",
    )

    requires_reference = fields.Boolean(
        string="Requires Reference",
        default=False,
        tracking=True,
        help="Indicates whether documents of this type should normally specify a reference number.",
    )

    requires_attachment = fields.Boolean(
        string="Requires Attachment",
        default=True,
        tracking=True,
        help="Indicates whether documents of this type are expected to have at least one attachment/file line.",
    )

    is_confidential = fields.Boolean(
        string="Confidential by Default",
        default=False,
        tracking=True,
        help="Indicates whether documents of this type are usually sensitive or restricted.",
    )

    allow_multiple_versions = fields.Boolean(
        string="Allow Multiple Versions",
        default=True,
        tracking=True,
        help="Allows multiple document lines or file versions for documents of this type.",
    )

    auto_activate_on_create = fields.Boolean(
        string="Auto Activate on Create",
        default=False,
        tracking=True,
        help="If enabled, documents created with this type can be initialized as active by business logic in concrete models.",
    )

    default_tag_ids = fields.Many2many(
        comodel_name="fleetone.document.tag",
        relation="fleetone_document_type_tag_rel",
        column1="document_type_id",
        column2="tag_id",
        string="Default Tags",
        help="Default tags commonly used for this document type.",
    )

    # =========================================================
    # Statistics / Computed Fields
    # =========================================================
    document_count = fields.Integer(
        string="Documents",
        compute="_compute_document_count",
        store=False,
        help="Number of document records currently using this type.",
    )

    active_document_count = fields.Integer(
        string="Active Documents",
        compute="_compute_document_count",
        store=False,
        help="Number of active document records currently using this type.",
    )

    expired_document_count = fields.Integer(
        string="Expired Documents",
        compute="_compute_document_count",
        store=False,
        help="Number of expired document records currently using this type.",
    )

    expiring_document_count = fields.Integer(
        string="Expiring Soon",
        compute="_compute_document_count",
        store=False,
        help="Number of documents using this type that are expiring soon.",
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
                ("doc_type_id", "=", record.id),
            ])
            active_docs = document_model.search_count([
                ("doc_type_id", "=", record.id),
                ("active", "=", True),
            ])
            expired_docs = document_model.search_count([
                ("doc_type_id", "=", record.id),
                ("expiry_status", "=", "expired"),
            ])
            expiring_docs = document_model.search_count([
                ("doc_type_id", "=", record.id),
                ("expiry_status", "=", "expiring"),
            ])

            record.document_count = all_docs
            record.active_document_count = active_docs
            record.expired_document_count = expired_docs
            record.expiring_document_count = expiring_docs

    # =========================================================
    # Constraints
    # =========================================================
    @api.constrains("name")
    def _check_name_not_empty(self):
        for record in self:
            if not (record.name or "").strip():
                raise ValidationError(_("Document Type Name cannot be empty."))

    @api.constrains("code")
    def _check_code(self):
        for record in self:
            code = (record.code or "").strip()
            if not code:
                raise ValidationError(_("Type Code cannot be empty."))

            sanitized = record._sanitize_code(code)
            if code != sanitized:
                raise ValidationError(
                    _(
                        "Type Code must use only letters, numbers, and underscores. "
                        "Suggested value: %s"
                    ) % sanitized
                )

    @api.constrains("sequence")
    def _check_sequence(self):
        for record in self:
            if record.sequence < 0:
                raise ValidationError(_("Sequence cannot be negative."))

    @api.constrains("default_reminder_days")
    def _check_default_reminder_days(self):
        for record in self:
            if record.default_reminder_days < 0:
                raise ValidationError(_("Default Reminder Days cannot be negative."))

    @api.constrains("requires_expiry", "default_reminder_days")
    def _check_expiry_settings(self):
        for record in self:
            if not record.requires_expiry and record.default_reminder_days < 0:
                raise ValidationError(_("Default Reminder Days configuration is invalid."))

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
                    _("You cannot delete a system document type. Please archive it instead.")
                )
            if record.document_count:
                raise ValidationError(
                    _("You cannot delete a document type that is already used by documents. Please archive it instead.")
                )
        return super().unlink()

    def copy(self, default=None):
        self.ensure_one()
        default = dict(default or {})
        default.setdefault("name", _("%s Copy") % (self.name or ""))
        default.setdefault("code", self._generate_code(default["name"]))
        default.setdefault("is_system", False)
        return super().copy(default=default)

    # =========================================================
    # Display / Search Helpers
    # =========================================================
    def name_get(self):
        result = []
        for record in self:
            if record.code:
                display_name = "[%s] %s" % (record.code, record.name or "")
            else:
                display_name = record.name or _("Document Type")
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
            "domain": [("doc_type_id", "=", self.id)],
            "context": {
                "default_doc_type_id": self.id,
                "default_tag_ids": [(6, 0, self.default_tag_ids.ids)],
                "search_default_doc_type_id": self.id,
            },
        }

    def action_archive_type(self):
        self.write({"active": False})

    def action_activate_type(self):
        self.write({"active": True})

    # =========================================================
    # Business Helpers
    # =========================================================
    def _prepare_document_defaults(self):
        self.ensure_one()
        return {
            "doc_type_id": self.id,
            "reminder_days": self.default_reminder_days,
            "tag_ids": [(6, 0, self.default_tag_ids.ids)],
        }

    def _get_usage_summary(self):
        self.ensure_one()
        return {
            "document_type_id": self.id,
            "document_type_name": self.name,
            "document_type_code": self.code,
            "category": self.category,
            "applies_to": self.applies_to,
            "requires_expiry": self.requires_expiry,
            "default_reminder_days": self.default_reminder_days,
            "requires_partner": self.requires_partner,
            "requires_reference": self.requires_reference,
            "requires_attachment": self.requires_attachment,
            "is_confidential": self.is_confidential,
            "allow_multiple_versions": self.allow_multiple_versions,
            "document_count": self.document_count,
            "active_document_count": self.active_document_count,
            "expired_document_count": self.expired_document_count,
            "expiring_document_count": self.expiring_document_count,
        }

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
            if record.category in ("insurance", "license", "certificate", "compliance"):
                record.requires_expiry = True

            if record.category == "insurance":
                record.requires_partner = True
                record.requires_reference = True

            if record.category == "image":
                record.requires_attachment = True

            if record.category == "contract":
                record.requires_partner = True

    @api.onchange("requires_expiry")
    def _onchange_requires_expiry(self):
        for record in self:
            if not record.requires_expiry:
                record.default_reminder_days = 0
            elif record.default_reminder_days < 1:
                record.default_reminder_days = 30

