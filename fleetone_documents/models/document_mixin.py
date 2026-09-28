# -*- coding: utf-8 -*-

from datetime import date

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class FleetoneDocumentMixin(models.AbstractModel):
    _name = "fleetone.document.mixin"
    _description = "FleetOne Document Reusable Mixin"
    _order = "valid_to asc, date_document desc, id desc"

    # =========================================================
    # SQL Constraints
    # =========================================================
    _fleetone_document_mixin_doc_no_company_uniq = models.Constraint(
        "unique(company_id, doc_no)",
        "Document Number must be unique per company.",
    )

    # =========================================================
    # Default Helpers
    # =========================================================
    @api.model
    def _default_company_id(self):
        return self.env.company

    @api.model
    def _default_reminder_days(self):
        return 30

    @api.model
    def _default_date_document(self):
        return fields.Date.context_today(self)

    @api.model
    def _default_doc_no(self):
        return _("New")

    # =========================================================
    # Core Fields
    # =========================================================
    active = fields.Boolean(
        string="Active",
        default=True,
        help="If unchecked, the document is archived and hidden from normal searches.",
    )

    company_id = fields.Many2one(
        comodel_name="res.company",
        string="Company",
        required=True,
        default=lambda self: self._default_company_id(),
        index=True,
        help="Company that owns this document record.",
    )

    name = fields.Char(
        string="Document Name",
        required=True,
        index=True,
        tracking=True,
        help="Main title or label of the document.",
    )

    doc_no = fields.Char(
        string="Document Number",
        required=True,
        default=lambda self: self._default_doc_no(),
        copy=False,
        readonly=True,
        index=True,
        tracking=True,
        help="Unique running number of the document. Generated automatically from sequence.",
    )

    doc_type_id = fields.Many2one(
        comodel_name="fleetone.document.type",
        string="Document Type",
        index=True,
        tracking=True,
        help="Type/category of this document such as Registration, Insurance, Permit, Invoice, Photo, or PDF.",
    )

    partner_id = fields.Many2one(
        comodel_name="res.partner",
        string="Related Partner",
        index=True,
        tracking=True,
        help="Related partner such as vendor, insurer, authority, customer, or issuer.",
    )

    tag_ids = fields.Many2many(
        comodel_name="fleetone.document.tag",
        relation="fleetone_document_tag_rel",
        column1="document_id",
        column2="tag_id",
        string="Tags",
        help="Tags to classify and filter documents quickly.",
    )

    reference = fields.Char(
        string="Reference",
        index=True,
        tracking=True,
        help="Optional external reference, permit number, invoice number, policy number, or similar identifier.",
    )

    issuer = fields.Char(
        string="Issuer",
        tracking=True,
        help="Authority, company, or person that issued the document.",
    )

    description = fields.Text(
        string="Description",
        help="Additional description or remarks for this document.",
    )

    date_document = fields.Date(
        string="Document Date",
        default=lambda self: self._default_date_document(),
        tracking=True,
        index=True,
        help="Main date associated with the document.",
    )

    valid_from = fields.Date(
        string="Valid From",
        tracking=True,
        index=True,
        help="Start date when this document becomes valid.",
    )

    valid_to = fields.Date(
        string="Valid Until",
        tracking=True,
        index=True,
        help="Expiry date of this document. Used for reminders and expiration monitoring.",
    )

    reminder_days = fields.Integer(
        string="Reminder Days",
        default=lambda self: self._default_reminder_days(),
        help="How many days before expiration the system should consider this document near expiry.",
    )

    state = fields.Selection(
        selection=[
            ("draft", "Draft"),
            ("active", "Active"),
            ("expired", "Expired"),
            ("archived", "Archived"),
            ("cancel", "Cancelled"),
        ],
        string="Status",
        default="draft",
        required=True,
        tracking=True,
        index=True,
        help="Lifecycle status of the document.",
    )

    # =========================================================
    # Computed Informational Fields
    # =========================================================
    is_expired = fields.Boolean(
        string="Is Expired",
        compute="_compute_expiry_info",
        store=True,
        help="Technical flag indicating whether the document has already expired.",
    )

    is_expiring_soon = fields.Boolean(
        string="Expiring Soon",
        compute="_compute_expiry_info",
        store=True,
        help="Technical flag indicating whether the document is approaching expiry based on Reminder Days.",
    )

    days_to_expire = fields.Integer(
        string="Days to Expire",
        compute="_compute_expiry_info",
        store=True,
        help="Number of days remaining until the document expires. Negative means already expired.",
    )

    expiry_status = fields.Selection(
        selection=[
            ("no_expiry", "No Expiry"),
            ("valid", "Valid"),
            ("expiring", "Expiring Soon"),
            ("expired", "Expired"),
        ],
        string="Expiry Status",
        compute="_compute_expiry_info",
        store=True,
        index=True,
        help="Computed expiry classification for filtering and dashboard usage.",
    )

    can_expire = fields.Boolean(
        string="Can Expire",
        compute="_compute_can_expire",
        store=True,
        help="Technical field that indicates whether expiry logic applies to this document.",
    )

    # =========================================================
    # Display / Search Helpers
    # =========================================================
    def name_get(self):
        result = []
        for record in self:
            if record.doc_no and record.doc_no != _("New"):
                display_name = "%s - %s" % (record.doc_no, record.name or "")
            else:
                display_name = record.name or _("Document")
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
                ("doc_no", operator, name),
                ("reference", operator, name),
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
    # Compute Methods
    # =========================================================
    @api.depends("valid_from", "valid_to")
    def _compute_can_expire(self):
        for record in self:
            record.can_expire = bool(record.valid_from or record.valid_to)

    @api.depends("valid_to", "reminder_days")
    def _compute_expiry_info(self):
        today = fields.Date.context_today(self)

        for record in self:
            record.is_expired = False
            record.is_expiring_soon = False
            record.days_to_expire = 0
            record.expiry_status = "no_expiry"

            if not record.valid_to:
                continue

            delta_days = (record.valid_to - today).days
            reminder_days = record.reminder_days if record.reminder_days and record.reminder_days > 0 else 0

            record.days_to_expire = delta_days

            if delta_days < 0:
                record.is_expired = True
                record.expiry_status = "expired"
            elif delta_days <= reminder_days:
                record.is_expiring_soon = True
                record.expiry_status = "expiring"
            else:
                record.expiry_status = "valid"

    # =========================================================
    # Constraints
    # =========================================================
    @api.constrains("valid_from", "valid_to")
    def _check_validity_range(self):
        for record in self:
            if record.valid_from and record.valid_to and record.valid_to < record.valid_from:
                raise ValidationError(
                    _("Valid Until must be greater than or equal to Valid From.")
                )

    @api.constrains("reminder_days")
    def _check_reminder_days(self):
        for record in self:
            if record.reminder_days < 0:
                raise ValidationError(
                    _("Reminder Days cannot be negative.")
                )

    @api.constrains("state", "active")
    def _check_state_active_consistency(self):
        for record in self:
            if not record.active and record.state not in ("archived", "cancel"):
                raise ValidationError(
                    _("Inactive documents must use status Archived or Cancelled.")
                )

    # =========================================================
    # Onchange Helpers
    # =========================================================
    @api.onchange("valid_to")
    def _onchange_valid_to(self):
        for record in self:
            if record.valid_to and not record.valid_from:
                record.valid_from = record.date_document or fields.Date.context_today(record)

    @api.onchange("state")
    def _onchange_state(self):
        for record in self:
            if record.state == "archived":
                record.active = False
            elif record.state in ("draft", "active", "expired"):
                record.active = True

    # =========================================================
    # Sequence Helpers
    # =========================================================
    @api.model
    def _get_doc_no_sequence_code(self):
        """
        Override this in concrete models if a different sequence code is needed.
        """
        return "fleetone.document"

    @api.model
    def _generate_doc_no(self):
        seq_code = self._get_doc_no_sequence_code()
        next_number = self.env["ir.sequence"].next_by_code(seq_code)
        return next_number or _("New")

    @api.model
    def _prepare_create_vals(self, vals):
        prepared_vals = dict(vals)

        if not prepared_vals.get("company_id"):
            prepared_vals["company_id"] = self.env.company.id

        doc_no = prepared_vals.get("doc_no")
        if not doc_no or doc_no == _("New"):
            prepared_vals["doc_no"] = self._generate_doc_no()

        if not prepared_vals.get("date_document"):
            prepared_vals["date_document"] = fields.Date.context_today(self)

        if prepared_vals.get("state") == "archived":
            prepared_vals["active"] = False

        return prepared_vals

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

        if vals.get("state") == "archived":
            vals["active"] = False
        elif vals.get("state") in ("draft", "active", "expired"):
            vals["active"] = True

        if "doc_no" in vals:
            new_doc_no = vals.get("doc_no")
            if not new_doc_no or new_doc_no == _("New"):
                vals["doc_no"] = self._generate_doc_no()

        return super().write(vals)

    # =========================================================
    # Business Helpers
    # =========================================================
    def action_set_draft(self):
        self.write({"state": "draft"})

    def action_set_active(self):
        self.write({"state": "active", "active": True})

    def action_set_expired(self):
        self.write({"state": "expired", "active": True})

    def action_archive_document(self):
        self.write({"state": "archived", "active": False})

    def action_cancel_document(self):
        self.write({"state": "cancel", "active": False})

    def action_reactivate_document(self):
        self.write({"state": "active", "active": True})

    def _is_due_for_reminder(self):
        self.ensure_one()
        if not self.valid_to:
            return False
        if self.state in ("cancel", "archived"):
            return False

        today = fields.Date.context_today(self)
        delta_days = (self.valid_to - today).days
        reminder_days = self.reminder_days if self.reminder_days and self.reminder_days > 0 else 0
        return delta_days <= reminder_days

    def _get_expiry_bucket(self):
        self.ensure_one()
        if not self.valid_to:
            return "no_expiry"

        today = fields.Date.context_today(self)
        delta_days = (self.valid_to - today).days
        reminder_days = self.reminder_days if self.reminder_days and self.reminder_days > 0 else 0

        if delta_days < 0:
            return "expired"
        if delta_days <= reminder_days:
            return "expiring"
        return "valid"

    def _prepare_expiry_activity_summary(self):
        self.ensure_one()
        if self.valid_to:
            return _("Document %(doc)s will expire on %(date)s") % {
                "doc": self.display_name,
                "date": self.valid_to,
            }
        return _("Document %(doc)s requires review") % {
            "doc": self.display_name,
        }

    def _prepare_expiry_activity_note(self):
        self.ensure_one()

        lines = [
            _("Document: %s") % (self.display_name or "-"),
            _("Type: %s") % (self.doc_type_id.display_name or "-"),
            _("Reference: %s") % (self.reference or "-"),
            _("Partner: %s") % (self.partner_id.display_name or "-"),
            _("Valid Until: %s") % (self.valid_to or "-"),
            _("Days to Expire: %s") % (self.days_to_expire if self.valid_to else "-"),
            _("Status: %s") % dict(self._fields["expiry_status"].selection).get(self.expiry_status, "-"),
        ]
        return "\n".join(lines)

    # =========================================================
    # Utility
    # =========================================================
    @api.model
    def _today(self):
        return fields.Date.context_today(self)

    @api.model
    def _python_today(self):
        return date.today()

