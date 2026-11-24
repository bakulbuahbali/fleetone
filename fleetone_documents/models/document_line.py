# -*- coding: utf-8 -*-

from odoo import _, api, fields, models
from odoo.exceptions import AccessError, ValidationError


class FleetoneDocumentLine(models.Model):
    _name = "fleetone.document.line"
    _inherit = ["mail.thread"]
    _description = "FleetOne Document Line"
    _order = "sequence, id"
    _rec_name = "display_name"

    # =========================================================
    # SQL Constraints
    # =========================================================
    _fleetone_document_line_document_version_uniq = models.Constraint(
        "unique(document_id, version_no)",
        "Version Number must be unique per document.",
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
    def _default_version_no(self):
        return 1

    @api.model
    def _default_effective_date(self):
        return fields.Date.context_today(self)

    @api.model
    def _prepare_create_vals(self, vals):
        prepared_vals = dict(vals)

        document = False
        if prepared_vals.get("document_id"):
            document = self.env["fleetone.document"].browse(prepared_vals["document_id"])

        if document:
            prepared_vals.setdefault("company_id", document.company_id.id)
            prepared_vals.setdefault("name", document.name)
            prepared_vals.setdefault("effective_date", document.date_document or fields.Date.context_today(self))

            if not prepared_vals.get("version_label"):
                prepared_vals["version_label"] = self._build_version_label(
                    prepared_vals.get("version_no") or self._default_version_no()
                )

        if prepared_vals.get("attachment_id"):
            attachment = self.env["ir.attachment"].browse(prepared_vals["attachment_id"])
            if attachment:
                # prepared_vals.setdefault("name", attachment.name or attachment.datas_fname or _("Document File"))
                # prepared_vals.setdefault("file_name", attachment.datas_fname or attachment.name)
                prepared_vals.setdefault("name", attachment.name or _("Document File"))
                prepared_vals.setdefault("file_name", attachment.name or _("Document File"))                  
                prepared_vals.setdefault("mimetype", attachment.mimetype)
                prepared_vals.setdefault("file_size", attachment.file_size or 0)

        return prepared_vals

    @api.model
    def _build_version_label(self, version_no):
        return "v%s" % version_no

    # =========================================================
    # Core Fields
    # =========================================================
    active = fields.Boolean(
        string="Active",
        default=True,
        help="If unchecked, this document line is archived and hidden from normal searches.",
    )

    company_id = fields.Many2one(
        comodel_name="res.company",
        string="Company",
        required=True,
        default=lambda self: self._default_company_id(),
        index=True,
        help="Company that owns this document line.",
    )

    document_id = fields.Many2one(
        comodel_name="fleetone.document",
        string="Document",
        required=True,
        ondelete="cascade",
        index=True,
        help="Parent document record.",
    )

    name = fields.Char(
        string="Line Name",
        required=True,
        index=True,
        tracking=True,
        help="Name of this document line, file entry, or version.",
    )

    sequence = fields.Integer(
        string="Sequence",
        default=lambda self: self._default_sequence(),
        index=True,
        help="Controls the ordering of document lines.",
    )

    version_no = fields.Integer(
        string="Version Number",
        default=lambda self: self._default_version_no(),
        required=True,
        tracking=True,
        help="Numeric version number of this line within the parent document.",
    )

    version_label = fields.Char(
        string="Version Label",
        tracking=True,
        help="Business-friendly version label, such as v1, v2, rev-A, or final.",
    )

    is_current = fields.Boolean(
        string="Current Version",
        default=True,
        tracking=True,
        help="Indicates that this line is the currently active/latest version of the file.",
    )

    line_type = fields.Selection(
        selection=[
            ("file", "File"),
            ("scan", "Scan"),
            ("photo", "Photo"),
            ("pdf", "PDF"),
            ("image", "Image"),
            ("other", "Other"),
        ],
        string="Line Type",
        default="file",
        required=True,
        index=True,
        tracking=True,
        help="Classification of the line/file type.",
    )

    attachment_id = fields.Many2one(
        comodel_name="ir.attachment",
        string="Attachment",
        ondelete="restrict",
        index=True,
        help="Linked Odoo attachment record containing the actual file.",
    )

    file_name = fields.Char(
        string="File Name",
        compute="_compute_attachment_info",
        store=True,
        help="Technical/display filename from the linked attachment.",
    )

    mimetype = fields.Char(
        string="MIME Type",
        compute="_compute_attachment_info",
        store=True,
        help="MIME type of the linked file.",
    )

    file_size = fields.Integer(
        string="File Size",
        compute="_compute_attachment_info",
        store=True,
        help="File size in bytes of the linked attachment.",
    )

    checksum = fields.Char(
        string="Checksum",
        compute="_compute_attachment_info",
        store=True,
        help="Attachment checksum to help identify duplicate files.",
    )

    effective_date = fields.Date(
        string="Effective Date",
        default=lambda self: self._default_effective_date(),
        tracking=True,
        index=True,
        help="Date when this version/file becomes effective.",
    )

    expiry_date = fields.Date(
        string="Expiry Date",
        tracking=True,
        index=True,
        help="Optional expiry date specific to this file line or version.",
    )

    source = fields.Selection(
        selection=[
            ("upload", "Upload"),
            ("scan", "Scan"),
            ("email", "Email"),
            ("mobile", "Mobile"),
            ("integration", "Integration"),
            ("manual", "Manual"),
        ],
        string="Source",
        default="manual",
        tracking=True,
        index=True,
        help="How this file/version was added to the system.",
    )

    uploaded_by = fields.Many2one(
        comodel_name="res.users",
        string="Uploaded By",
        default=lambda self: self.env.user,
        index=True,
        tracking=True,
        help="User who uploaded or created this file/version line.",
    )

    uploaded_on = fields.Datetime(
        string="Uploaded On",
        default=lambda self: fields.Datetime.now(),
        tracking=True,
        help="Date and time when the line was uploaded or created.",
    )

    note = fields.Text(
        string="Internal Note",
        help="Internal note for this file/version line.",
    )

    description = fields.Text(
        string="Description",
        help="Business description of this file line or version.",
    )

    # =========================================================
    # Related Snapshot Fields
    # =========================================================
    document_name = fields.Char(
        string="Document Name",
        related="document_id.name",
        store=True,
        readonly=True,
    )

    document_no = fields.Char(
        string="Document Number",
        related="document_id.doc_no",
        store=True,
        readonly=True,
    )

    doc_type_id = fields.Many2one(
        comodel_name="fleetone.document.type",
        string="Document Type",
        related="document_id.doc_type_id",
        store=True,
        readonly=True,
    )

    vehicle_id = fields.Many2one(
        comodel_name="fleet.vehicle",
        string="Vehicle",
        related="document_id.vehicle_id",
        store=True,
        readonly=True,
    )

    driver_id = fields.Many2one(
        comodel_name="hr.employee",
        string="Driver / Employee",
        related="document_id.driver_id",
        store=True,
        readonly=True,
    )

    partner_id = fields.Many2one(
        comodel_name="res.partner",
        string="Related Partner",
        related="document_id.partner_id",
        store=True,
        readonly=True,
    )

    state = fields.Selection(
        string="Document Status",
        related="document_id.state",
        store=True,
        readonly=True,
    )

    # =========================================================
    # Computed / Display Fields
    # =========================================================
    display_name = fields.Char(
        string="Display Name",
        compute="_compute_display_name",
        store=False,
        help="Combined display name for line browsing and search.",
    )

    has_attachment = fields.Boolean(
        string="Has Attachment",
        compute="_compute_has_attachment",
        store=False,
        help="Technical flag indicating whether this line has a linked attachment.",
    )

    is_expired = fields.Boolean(
        string="Is Expired",
        compute="_compute_line_expiry",
        store=True,
        help="Indicates whether this specific file line has already expired.",
    )

    days_to_expire = fields.Integer(
        string="Days to Expire",
        compute="_compute_line_expiry",
        store=True,
        help="Days remaining until this line expires. Negative means expired.",
    )

    expiry_status = fields.Selection(
        selection=[
            ("no_expiry", "No Expiry"),
            ("valid", "Valid"),
            ("expired", "Expired"),
        ],
        string="Expiry Status",
        compute="_compute_line_expiry",
        store=True,
        index=True,
        help="Computed expiry state for the individual file line.",
    )

    # =========================================================
    # Compute Methods
    # =========================================================
    @api.depends(
        "attachment_id",
        # "attachment_id.datas_fname",
        "attachment_id.name",
        "attachment_id.mimetype",
        "attachment_id.file_size",
        "attachment_id.checksum",
    )
    def _compute_attachment_info(self):
        for record in self:
            attachment = record.attachment_id
            # record.file_name = attachment.datas_fname if attachment else False
            record.file_name = attachment.name if attachment else False             
            record.mimetype = attachment.mimetype if attachment else False
            record.file_size = attachment.file_size if attachment else 0
            record.checksum = attachment.checksum if attachment else False

    @api.depends("name", "version_label", "file_name", "document_no")
    def _compute_display_name(self):
        for record in self:
            if record.version_label and record.file_name:
                record.display_name = "%s - %s - %s" % (
                    record.document_no or "",
                    record.version_label,
                    record.file_name,
                )
            elif record.version_label:
                record.display_name = "%s - %s - %s" % (
                    record.document_no or "",
                    record.version_label,
                    record.name or "",
                )
            else:
                record.display_name = "%s - %s" % (
                    record.document_no or "",
                    record.name or "",
                )

    @api.depends("attachment_id")
    def _compute_has_attachment(self):
        for record in self:
            record.has_attachment = bool(record.attachment_id)

    @api.depends("expiry_date")
    def _compute_line_expiry(self):
        today = fields.Date.context_today(self)
        for record in self:
            record.is_expired = False
            record.days_to_expire = 0
            record.expiry_status = "no_expiry"

            if not record.expiry_date:
                continue

            delta_days = (record.expiry_date - today).days
            record.days_to_expire = delta_days

            if delta_days < 0:
                record.is_expired = True
                record.expiry_status = "expired"
            else:
                record.expiry_status = "valid"

    # =========================================================
    # Constraints
    # =========================================================
    @api.constrains("version_no")
    def _check_version_no(self):
        for record in self:
            if record.version_no < 1:
                raise ValidationError(_("Version Number must be greater than or equal to 1."))

    @api.constrains("sequence")
    def _check_sequence(self):
        for record in self:
            if record.sequence < 0:
                raise ValidationError(_("Sequence cannot be negative."))

    @api.constrains("effective_date", "expiry_date")
    def _check_effective_expiry_date(self):
        for record in self:
            if record.effective_date and record.expiry_date and record.expiry_date < record.effective_date:
                raise ValidationError(_("Expiry Date must be greater than or equal to Effective Date."))

    @api.constrains("attachment_id")
    def _check_attachment_required(self):
        for record in self:
            if not record.attachment_id:
                raise ValidationError(_("Attachment is required for every document line."))

    @api.constrains("company_id", "document_id")
    def _check_company_consistency(self):
        for record in self:
            if record.document_id and record.company_id != record.document_id.company_id:
                raise ValidationError(_("Document Line company must match the parent document company."))

    @api.constrains("is_current", "document_id")
    def _check_single_current_version(self):
        for record in self:
            if not record.is_current or not record.document_id:
                continue

            duplicate_current = self.search_count([
                ("id", "!=", record.id),
                ("document_id", "=", record.document_id.id),
                ("is_current", "=", True),
            ])
            if duplicate_current:
                raise ValidationError(
                    _("Only one document line can be marked as Current Version for the same document.")
                )

    # =========================================================
    # Onchange Helpers
    # =========================================================
    @api.onchange("attachment_id")
    def _onchange_attachment_id(self):
        for record in self:
            attachment = record.attachment_id
            if not attachment:
                continue

            if not record.name:
                # record.name = attachment.name or attachment.datas_fname
                record.name = attachment.name 

            if not record.file_name:
                # record.file_name = attachment.datas_fname or attachment.name
                record.file_name = attachment.name

            if not record.mimetype:
                record.mimetype = attachment.mimetype

            if attachment.mimetype:
                if "pdf" in attachment.mimetype:
                    record.line_type = "pdf"
                elif attachment.mimetype.startswith("image/"):
                    record.line_type = "image"

    @api.onchange("version_no")
    def _onchange_version_no(self):
        for record in self:
            if record.version_no and not record.version_label:
                record.version_label = record._build_version_label(record.version_no)

    # =========================================================
    # ORM Overrides
    # =========================================================
    @api.model_create_multi
    def create(self, vals_list):
        prepared_vals_list = [self._prepare_create_vals(vals) for vals in vals_list]
        records = super().create(prepared_vals_list)

        for record in records:
            if record.is_current:
                siblings = record.document_id.line_ids.filtered(lambda line: line.id != record.id and line.is_current)
                if siblings:
                    siblings.write({"is_current": False})

        return records

    def write(self, vals):
        vals = dict(vals)

        if "version_no" in vals and vals.get("version_no") and not vals.get("version_label"):
            vals["version_label"] = self._build_version_label(vals["version_no"])

        result = super().write(vals)

        if vals.get("is_current"):
            for record in self:
                siblings = record.document_id.line_ids.filtered(lambda line: line.id != record.id and line.is_current)
                if siblings:
                    siblings.write({"is_current": False})

        return result

    def unlink(self):
        for record in self:
            if record.document_id.state == "active" and record.is_current:
                raise ValidationError(
                    _("You cannot delete the current line of an active document. Set another line as current or archive the document first.")
                )
        return super().unlink()

    def copy(self, default=None):
        self.ensure_one()
        default = dict(default or {})
        default.setdefault("name", _("%s Copy") % (self.name or ""))
        default.setdefault("version_no", self.version_no + 1)
        default.setdefault("version_label", self._build_version_label(default["version_no"]))
        default.setdefault("is_current", False)
        return super().copy(default=default)

    # =========================================================
    # Search / Display
    # =========================================================
    def name_get(self):
        result = []
        for record in self:
            label = record.display_name or record.name or _("Document Line")
            result.append((record.id, label))
        return result

    @api.model
    def name_search(self, name="", domain=None, operator="ilike", limit=100):
        domain = list(domain or [])
        if name:
            search_domain = [
                "|",
                "|",
                "|",
                ("name", operator, name),
                ("file_name", operator, name),
                ("document_name", operator, name),
                ("document_no", operator, name),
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
    def action_open_attachment(self):
        self.ensure_one()
        if not self.attachment_id:
            raise ValidationError(_("There is no attachment to open."))

        return {
            "type": "ir.actions.act_url",
            "url": "/web/content/%s?download=false" % self.attachment_id.id,
            "target": "new",
        }

    def action_download_attachment(self):
        self.ensure_one()
        if not self.attachment_id:
            raise ValidationError(_("There is no attachment to download."))

        return {
            "type": "ir.actions.act_url",
            "url": "/web/content/%s?download=true" % self.attachment_id.id,
            "target": "self",
        }

    def action_view_attachment_record(self):
        self.ensure_one()
        if not self.attachment_id:
            raise ValidationError(_("There is no linked attachment record."))

        return {
            "type": "ir.actions.act_window",
            "name": _("Attachment"),
            "res_model": "ir.attachment",
            "res_id": self.attachment_id.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_set_as_current(self):
        for record in self:
            siblings = record.document_id.line_ids.filtered(lambda line: line.id != record.id and line.is_current)
            if siblings:
                siblings.write({"is_current": False})
            record.write({"is_current": True})

    def action_unlink_keep_attachment(self):
        """Remove only the document-version link; never delete the binary.

        FleetWise distinguishes removing a PDF reference from destroying the
        underlying file.  ``attachment_id`` is already ``ondelete=restrict``;
        this explicit action makes that business contract visible to users and
        keeps ordinary unlink safeguards (for example Current Version on an
        active document).
        """
        if not self.env.user.has_group("fleetone_documents.group_document_manager"):
            raise AccessError(_("Document Manager access is required to unlink a file reference."))
        attachments = self.mapped("attachment_id")
        line_count = len(self)
        attachment_count = len(attachments)
        self.unlink()
        # Intentionally do not call attachments.unlink(): only the FleetOne
        # document-version reference is removed.
        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "title": _("Document Reference Removed"),
                "message": _(
                    "%s document reference(s) were removed; %s attachment file(s) were preserved."
                ) % (line_count, attachment_count),
                "type": "success",
                "sticky": False,
            },
        }

    def action_archive_line(self):
        self.write({"active": False})

    def action_activate_line(self):
        self.write({"active": True})

    # =========================================================
    # Business Helpers
    # =========================================================
    def _prepare_attachment_values(self):
        self.ensure_one()
        attachment = self.attachment_id
        return {
            "attachment_id": attachment.id if attachment else False,
            "attachment_name": attachment.name if attachment else False,
            # "datas_fname": attachment.datas_fname if attachment else False,
            "datas_fname": attachment.name if attachment else False,           
            "mimetype": attachment.mimetype if attachment else False,
            "file_size": attachment.file_size if attachment else 0,
            "checksum": attachment.checksum if attachment else False,
        }

    def _get_line_summary(self):
        self.ensure_one()
        return {
            "line_id": self.id,
            "document_id": self.document_id.id if self.document_id else False,
            "document_no": self.document_no,
            "document_name": self.document_name,
            "version_no": self.version_no,
            "version_label": self.version_label,
            "line_type": self.line_type,
            "file_name": self.file_name,
            "mimetype": self.mimetype,
            "file_size": self.file_size,
            "is_current": self.is_current,
            "is_expired": self.is_expired,
            "expiry_status": self.expiry_status,
            "effective_date": self.effective_date,
            "expiry_date": self.expiry_date,
        }

