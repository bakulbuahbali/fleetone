# -*- coding: utf-8 -*-

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class FleetoneDocument(models.Model):
    _name = "fleetone.document"
    _description = "FleetOne Document"
    _inherit = ["fleetone.document.mixin", "mail.thread", "mail.activity.mixin"]
    _order = "date_document desc, id desc"

    # =========================================================
    # SQL Constraints
    # =========================================================
    _fleetone_document_name_company_uniq = models.Constraint(
        "unique(company_id, doc_no)",
        "Document Number must be unique per company.",
    )

    # =========================================================
    # Core Ownership / Relationship Fields
    # =========================================================
    vehicle_id = fields.Many2one(
        comodel_name="fleet.vehicle",
        string="Vehicle",
        index=True,
        tracking=True,
        help="Vehicle related to this document.",
    )

    driver_id = fields.Many2one(
        comodel_name="hr.employee",
        string="Driver / Employee",
        index=True,
        tracking=True,
        help="Driver or employee related to this document.",
    )

    responsible_id = fields.Many2one(
        comodel_name="res.users",
        string='Document Owner',
        default=lambda self: self.env.user,
        index=True,
        tracking=True,
        help="User responsible for maintaining this document.",
    )

    owner_department_id = fields.Many2one(
        comodel_name="hr.department",
        string="Department",
        index=True,
        tracking=True,
        help="Department that owns or manages this document.",
    )

    # =========================================================
    # Business Classification
    # =========================================================
    document_scope = fields.Selection(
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
        string="Document Scope",
        default="global",
        required=True,
        tracking=True,
        index=True,
        help="Main business scope of this document.",
    )

    priority = fields.Selection(
        selection=[
            ("0", "Low"),
            ("1", "Normal"),
            ("2", "High"),
            ("3", "Very High"),
        ],
        string="Priority",
        default="1",
        tracking=True,
        index=True,
        help="Priority level for operational follow-up.",
    )

    confidentiality = fields.Selection(
        selection=[
            ("public", "Public"),
            ("internal", "Internal"),
            ("restricted", "Restricted"),
            ("confidential", "Confidential"),
        ],
        string="Confidentiality",
        default="internal",
        required=True,
        tracking=True,
        index=True,
        help="Confidentiality level of the document.",
    )

    version = fields.Char(
        string="Current Version",
        default="1.0",
        tracking=True,
        help="Current business version label of this document.",
    )

    issue_date = fields.Date(
        string="Issue Date",
        tracking=True,
        index=True,
        help="Date when the document was issued.",
    )

    received_date = fields.Date(
        string="Received Date",
        tracking=True,
        index=True,
        help="Date when this document was received by the company.",
    )

    review_date = fields.Date(
        string="Review Date",
        tracking=True,
        index=True,
        help="Next review date for this document.",
    )

    is_mandatory = fields.Boolean(
        string="Mandatory",
        default=False,
        tracking=True,
        help="Marks whether this document is mandatory for operations or compliance.",
    )

    is_confidential = fields.Boolean(
        string="Confidential",
        default=False,
        tracking=True,
        help="Marks whether the document contains confidential information.",
    )

    is_latest_version = fields.Boolean(
        string="Latest Version",
        default=True,
        tracking=True,
        help="Technical/business flag indicating this document is the currently valid version.",
    )

    note = fields.Text(
        string="Internal Note",
        help="Internal operational note for document controllers.",
    )

    # =========================================================
    # Attachment / Line Fields
    # =========================================================
    line_ids = fields.One2many(
        comodel_name="fleetone.document.line",
        inverse_name="document_id",
        string="Document Lines",
        help="All files, versions, and attachment lines related to this document.",
    )

    line_count = fields.Integer(
        string="Line Count",
        compute="_compute_line_statistics",
        store=False,
        help="Number of attachment/document lines.",
    )

    attachment_count = fields.Integer(
        string='Linked Document Attachments',
        compute="_compute_line_statistics",
        store=False,
        help="Number of linked attachments/files.",
    )

    latest_line_id = fields.Many2one(
        comodel_name="fleetone.document.line",
        string="Latest Line",
        compute="_compute_latest_line",
        store=False,
        help="Latest attachment line for quick preview and opening.",
    )

    latest_attachment_id = fields.Many2one(
        comodel_name="ir.attachment",
        string="Latest Attachment",
        compute="_compute_latest_line",
        store=False,
        help="Latest file attachment related to this document.",
    )

    latest_file_name = fields.Char(
        string="Latest File Name",
        compute="_compute_latest_line",
        store=False,
        help="Filename of the latest attachment line.",
    )

    has_attachments = fields.Boolean(
        string="Has Attachments",
        compute="_compute_has_attachments",
        store=False,
        help="Technical flag indicating whether this document has any linked attachment line.",
    )

    # =========================================================
    # Status / KPI Fields
    # =========================================================
    needs_attention = fields.Boolean(
        string="Needs Attention",
        compute="_compute_needs_attention",
        store=True,
        help="Technical flag indicating this document needs operational follow-up.",
    )

    is_compliant = fields.Boolean(
        string="Compliant",
        compute="_compute_compliance_status",
        store=True,
        help="Indicates whether this document is currently compliant based on status, expiry, and mandatory requirements.",
    )

    compliance_state = fields.Selection(
        selection=[
            ("unknown", "Unknown"),
            ("compliant", "Compliant"),
            ("warning", "Warning"),
            ("non_compliant", "Non-Compliant"),
        ],
        string="Compliance State",
        compute="_compute_compliance_status",
        store=True,
        index=True,
        help="Computed compliance evaluation for the document.",
    )

    # =========================================================
    # Display Helpers
    # =========================================================
    full_reference = fields.Char(
        string="Full Reference",
        compute="_compute_full_reference",
        store=False,
        help="Combined display helper for number, name, and optional external reference.",
    )

    stock_picking_id = fields.Many2one(
        comodel_name="stock.picking",
        string="Stock Picking",
        index=True,
        tracking=True,
        help="Stock picking related to this document.",
    )

    # =========================================================
    # Compute Methods
    # =========================================================
    @api.depends("line_ids", "line_ids.attachment_id")
    def _compute_line_statistics(self):
        for record in self:
            record.line_count = len(record.line_ids)
            record.attachment_count = len(record.line_ids.filtered(lambda line: bool(line.attachment_id)))

    @api.depends("line_ids", "line_ids.sequence", "line_ids.create_date", "line_ids.attachment_id", "line_ids.name")
    def _compute_latest_line(self):
        for record in self:
            latest_line = False
            if record.line_ids:
                latest_line = record.line_ids.sorted(
                    key=lambda line: (
                        line.sequence or 0,
                        line.create_date or fields.Datetime.now(),
                        line.id,
                    ),
                    reverse=True,
                )[:1]

            latest_line = latest_line[0] if latest_line else False
            record.latest_line_id = latest_line
            record.latest_attachment_id = latest_line.attachment_id if latest_line else False
            record.latest_file_name = latest_line.name if latest_line else False

    @api.depends("line_ids", "line_ids.attachment_id")
    def _compute_has_attachments(self):
        for record in self:
            record.has_attachments = any(bool(line.attachment_id) for line in record.line_ids)

    @api.depends("state", "is_expired", "is_expiring_soon", "is_mandatory", "has_attachments")
    def _compute_needs_attention(self):
        for record in self:
            record.needs_attention = bool(
                record.state in ("draft", "cancel")
                or record.is_expired
                or record.is_expiring_soon
                or (record.is_mandatory and not record.has_attachments)
            )

    @api.depends("state", "is_expired", "is_expiring_soon", "is_mandatory", "has_attachments")
    def _compute_compliance_status(self):
        for record in self:
            if record.state in ("cancel", "archived"):
                record.is_compliant = False
                record.compliance_state = "non_compliant"
            elif record.is_mandatory and not record.has_attachments:
                record.is_compliant = False
                record.compliance_state = "non_compliant"
            elif record.is_expired:
                record.is_compliant = False
                record.compliance_state = "non_compliant"
            elif record.is_expiring_soon or record.state == "draft":
                record.is_compliant = False
                record.compliance_state = "warning"
            elif record.state == "active":
                record.is_compliant = True
                record.compliance_state = "compliant"
            else:
                record.is_compliant = False
                record.compliance_state = "unknown"

    @api.depends("doc_no", "name", "reference")
    def _compute_full_reference(self):
        for record in self:
            if record.reference:
                record.full_reference = "%s - %s - %s" % (
                    record.doc_no or "",
                    record.name or "",
                    record.reference,
                )
            else:
                record.full_reference = "%s - %s" % (
                    record.doc_no or "",
                    record.name or "",
                )

    # =========================================================
    # Constraints
    # =========================================================
    # @api.constrains("doc_type_id", "partner_id", "reference", "valid_to", "line_ids")
    @api.constrains("doc_type_id", "partner_id", "reference", "valid_to", "line_ids", "stock_picking_id")
    def _check_doc_type_requirements(self):
        for record in self:
            doc_type = record.doc_type_id
            if not doc_type:
                continue

            if doc_type.requires_partner and not record.partner_id:
                raise ValidationError(
                    _("Related Partner is required for documents of type %s.") % (doc_type.display_name,)
                )

            if doc_type.requires_reference and not (record.reference or "").strip():
                raise ValidationError(
                    _("Reference is required for documents of type %s.") % (doc_type.display_name,)
                )

            if doc_type.requires_expiry and not record.valid_to:
                raise ValidationError(
                    _("Valid Until is required for documents of type %s.") % (doc_type.display_name,)
                )

            if doc_type.requires_attachment and not record.line_ids:
                raise ValidationError(
                    _("At least one document line is required for documents of type %s.") % (doc_type.display_name,)
                )

            if not doc_type.allow_multiple_versions and len(record.line_ids) > 1:
                raise ValidationError(
                    _("Document type %s does not allow multiple versions or multiple document lines.") % (
                        doc_type.display_name,
                    )
                )

    @api.constrains("vehicle_id", "driver_id", "partner_id")
    def _check_related_company_consistency(self):
        for record in self:
            if record.vehicle_id and record.vehicle_id.company_id and record.vehicle_id.company_id != record.company_id:
                raise ValidationError(_("Vehicle company must match the document company."))

            if record.driver_id and record.driver_id.company_id and record.driver_id.company_id != record.company_id:
                raise ValidationError(_("Driver/Employee company must match the document company."))

            if record.partner_id and record.partner_id.company_id and record.partner_id.company_id != record.company_id:
                raise ValidationError(_("Related Partner company must match the document company."))

            if record.stock_picking_id and record.stock_picking_id.company_id and record.stock_picking_id.company_id != record.company_id:
                raise ValidationError(_("Stock Picking company must match the document company."))

    # @api.constrains("document_scope", "vehicle_id", "driver_id")
    @api.constrains("document_scope", "vehicle_id", "driver_id", "stock_picking_id")  
    def _check_scope_relations(self):
        for record in self:
            if record.document_scope == "vehicle" and not record.vehicle_id:
                raise ValidationError(_("Vehicle must be set when Document Scope is Vehicle."))

            if record.document_scope == "driver" and not record.driver_id:
                raise ValidationError(_("Driver / Employee must be set when Document Scope is Driver."))

            # Inventory scope
            if record.document_scope == "inventory" and not record.stock_picking_id:
                raise ValidationError(_("Stock Picking must be set when Document Scope is Inventory."))

    # =========================================================
    # Onchange Helpers
    # =========================================================
    @api.onchange("doc_type_id")
    def _onchange_doc_type_id(self):
        for record in self:
            doc_type = record.doc_type_id
            if not doc_type:
                continue

            if doc_type.default_reminder_days and not record.reminder_days:
                record.reminder_days = doc_type.default_reminder_days

            if doc_type.default_tag_ids and not record.tag_ids:
                record.tag_ids = [(6, 0, doc_type.default_tag_ids.ids)]

            if doc_type.requires_expiry and not record.valid_to:
                record.valid_from = record.valid_from or record.date_document

            if doc_type.is_confidential:
                record.is_confidential = True
                record.confidentiality = "confidential"

            if doc_type.applies_to and record.document_scope == "global":
                record.document_scope = doc_type.applies_to

    @api.onchange("vehicle_id")
    def _onchange_vehicle_id(self):
        for record in self:
            if record.vehicle_id and record.document_scope == "global":
                record.document_scope = "vehicle"

            if record.vehicle_id and record.vehicle_id.company_id:
                record.company_id = record.vehicle_id.company_id

    @api.onchange("driver_id")
    def _onchange_driver_id(self):
        for record in self:
            if record.driver_id and record.document_scope == "global":
                record.document_scope = "driver"

            if record.driver_id and record.driver_id.company_id:
                record.company_id = record.driver_id.company_id

            if record.driver_id and record.driver_id.department_id:
                record.owner_department_id = record.driver_id.department_id

    @api.onchange("is_confidential")
    def _onchange_is_confidential(self):
        for record in self:
            if record.is_confidential and record.confidentiality in ("public", "internal"):
                record.confidentiality = "confidential"

    # =========================================================
    # ORM Helpers
    # =========================================================
    @api.model
    def _prepare_create_vals(self, vals):
        vals = super()._prepare_create_vals(vals)

        doc_type = False
        if vals.get("doc_type_id"):
            doc_type = self.env["fleetone.document.type"].browse(vals["doc_type_id"])

        if doc_type:
            if doc_type.default_reminder_days and not vals.get("reminder_days"):
                vals["reminder_days"] = doc_type.default_reminder_days

            if doc_type.default_tag_ids and not vals.get("tag_ids"):
                vals["tag_ids"] = [(6, 0, doc_type.default_tag_ids.ids)]

            if doc_type.is_confidential and not vals.get("is_confidential"):
                vals["is_confidential"] = True

            if doc_type.is_confidential and not vals.get("confidentiality"):
                vals["confidentiality"] = "confidential"

            if doc_type.applies_to and vals.get("document_scope") in (False, "global"):
                vals["document_scope"] = doc_type.applies_to

        # if vals.get("vehicle_id") and not vals.get("document_scope"):
        if vals.get("vehicle_id") and vals.get("document_scope") in (False, "global"):     
            vals["document_scope"] = "vehicle"

        # if vals.get("driver_id") and not vals.get("document_scope"):
        if vals.get("driver_id") and vals.get("document_scope") in (False, "global"):         
            vals["document_scope"] = "driver"

        if vals.get("stock_picking_id") and vals.get("document_scope") in (False, "global"):
            vals["document_scope"] = "inventory"

        if vals.get("stock_picking_id"):
            picking = self.env["stock.picking"].browse(vals["stock_picking_id"])
            vals.setdefault("partner_id", picking.partner_id.id if picking.partner_id else False)
            vals.setdefault("reference", picking.name or False)
 
        return vals

    @api.onchange("stock_picking_id")
    def _onchange_stock_picking_id(self):
        for record in self:
            if record.stock_picking_id and record.document_scope == "global":
                record.document_scope = "inventory"

            if record.stock_picking_id and record.stock_picking_id.company_id:
                record.company_id = record.stock_picking_id.company_id

            if record.stock_picking_id and record.stock_picking_id.partner_id and not record.partner_id:
                record.partner_id = record.stock_picking_id.partner_id

            if record.stock_picking_id and record.stock_picking_id.name and not record.reference:
                record.reference = record.stock_picking_id.name

    @api.model_create_multi
    def create(self, vals_list):
        prepared_vals_list = [self._prepare_create_vals(vals) for vals in vals_list]
        records = super().create(prepared_vals_list)
        return records

    def write(self, vals):
        vals = dict(vals)

        doc_type = False
        if vals.get("doc_type_id"):
            doc_type = self.env["fleetone.document.type"].browse(vals["doc_type_id"])

        if doc_type:
            if doc_type.default_reminder_days and not vals.get("reminder_days"):
                vals["reminder_days"] = doc_type.default_reminder_days

            if doc_type.is_confidential and "is_confidential" not in vals:
                vals["is_confidential"] = True

            if doc_type.is_confidential and not vals.get("confidentiality"):
                vals["confidentiality"] = "confidential"

        # if vals.get("vehicle_id") and not vals.get("document_scope"):
        if vals.get("vehicle_id") and vals.get("document_scope") in (False, "global"):    
            vals["document_scope"] = "vehicle"

        # if vals.get("driver_id") and not vals.get("document_scope"):
        if vals.get("driver_id") and vals.get("document_scope") in (False, "global"):           
            vals["document_scope"] = "driver"

        if vals.get("stock_picking_id") and vals.get("document_scope") in (False, "global"):
            vals["document_scope"] = "inventory"

        if vals.get("stock_picking_id"):
            picking = self.env["stock.picking"].browse(vals["stock_picking_id"])
            vals.setdefault("partner_id", picking.partner_id.id if picking.partner_id else False)
            vals.setdefault("reference", picking.name or False)
 
        return super().write(vals)

    def copy(self, default=None):
        self.ensure_one()
        default = dict(default or {})
        default.setdefault("name", _("%s Copy") % (self.name or ""))
        default.setdefault("state", "draft")
        default.setdefault("is_latest_version", True)
        return super().copy(default=default)

    def unlink(self):
        for record in self:
            if record.state == "active":
                raise ValidationError(
                    _("You cannot delete an active document. Please archive or cancel it first.")
                )
        return super().unlink()

    # =========================================================
    # Name Search / Display
    # =========================================================
    @api.model
    def name_search(self, name="", domain=None, operator="ilike", limit=100):
        domain = list(domain or [])
        if name:
            search_domain = [
                "|",
                "|",
                "|",
                ("name", operator, name),
                ("doc_no", operator, name),
                ("reference", operator, name),
                ("vehicle_id.license_plate", operator, name),
            ]
            records = self.search(search_domain + domain, limit=limit)
            return records.name_get()
        if name:
            domain = ["|", ("stock_picking_id.name", operator, name)] + domain
 

        return super().name_search(
            name=name,
            domain=domain,
            operator=operator,
            limit=limit,
        )

    # =========================================================
    # Workflow Actions
    # =========================================================
    def action_confirm_document(self):
        for record in self:
            if record.doc_type_id and record.doc_type_id.requires_attachment and not record.line_ids:
                raise ValidationError(_("Please add at least one document line before activating the document."))

            if record.doc_type_id and record.doc_type_id.requires_expiry and not record.valid_to:
                raise ValidationError(_("Please set Valid Until before activating this document."))

        self.write({"state": "active", "active": True})

    def action_mark_expired(self):
        self.write({"state": "expired", "active": True})

    def action_archive_document(self):
        super().action_archive_document()

    def action_cancel_document(self):
        super().action_cancel_document()

    def action_reactivate_document(self):
        self.write({"state": "draft", "active": True})

    def action_set_latest_version(self):
        self.write({"is_latest_version": True})

    def action_unset_latest_version(self):
        self.write({"is_latest_version": False})

    # =========================================================
    # Attachment / Line Actions
    # =========================================================
    def action_view_document_lines(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Document Lines"),
            "res_model": "fleetone.document.line",
            "view_mode": "list,form",
            "domain": [("document_id", "=", self.id)],
            "context": {
                "default_document_id": self.id,
                "default_company_id": self.company_id.id,
            },
        }

    def action_open_latest_attachment(self):
        self.ensure_one()
        if not self.latest_attachment_id:
            raise ValidationError(_("There is no latest attachment to open."))

        return {
            "type": "ir.actions.act_url",
            "url": "/web/content/%s?download=false" % self.latest_attachment_id.id,
            "target": "new",
        }

    def action_download_latest_attachment(self):
        self.ensure_one()
        if not self.latest_attachment_id:
            raise ValidationError(_("There is no latest attachment to download."))

        return {
            "type": "ir.actions.act_url",
            "url": "/web/content/%s?download=true" % self.latest_attachment_id.id,
            "target": "self",
        }

    # =========================================================
    # Smart Button Actions
    # =========================================================
    def action_view_vehicle(self):
        self.ensure_one()
        if not self.vehicle_id:
            raise ValidationError(_("This document is not linked to a vehicle."))

        return {
            "type": "ir.actions.act_window",
            "name": _("Vehicle"),
            "res_model": "fleet.vehicle",
            "res_id": self.vehicle_id.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_view_driver(self):
        self.ensure_one()
        if not self.driver_id:
            raise ValidationError(_("This document is not linked to a driver / employee."))

        return {
            "type": "ir.actions.act_window",
            "name": _("Driver / Employee"),
            "res_model": "hr.employee",
            "res_id": self.driver_id.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_view_partner(self):
        self.ensure_one()
        if not self.partner_id:
            raise ValidationError(_("This document is not linked to a partner."))

        return {
            "type": "ir.actions.act_window",
            "name": _("Related Partner"),
            "res_model": "res.partner",
            "res_id": self.partner_id.id,
            "view_mode": "form",
            "target": "current",
        }

    # =========================================================
    # Expiry / Activity Helpers
    # =========================================================
    def action_schedule_expiry_activity(self):
        activity_type = self.env.ref(
            "fleetone_documents.mail_activity_type_document_expiry",
            raise_if_not_found=False,
        )
        if not activity_type:
            raise ValidationError(
                _("Document expiry activity type is not configured yet.")
            )

        for record in self:
            if not record.responsible_id:
                continue

            summary = record._prepare_expiry_activity_summary()
            note = record._prepare_expiry_activity_note()

            existing_activity = self.env["mail.activity"].search([
                ("res_model", "=", record._name),
                ("res_id", "=", record.id),
                ("activity_type_id", "=", activity_type.id),
                ("user_id", "=", record.responsible_id.id),
            ], limit=1)

            if existing_activity:
                existing_activity.write({
                    "summary": summary,
                    "note": note,
                    "date_deadline": record.valid_to or fields.Date.context_today(record),
                })
            else:
                record.activity_schedule(
                    activity_type_id=activity_type.id,
                    summary=summary,
                    note=note,
                    user_id=record.responsible_id.id,
                    date_deadline=record.valid_to or fields.Date.context_today(record),
                )

    # =========================================================
    # Business Helpers
    # =========================================================
    def _prepare_document_line_vals(self, attachment, sequence=10):
        self.ensure_one()
        return {
            "document_id": self.id,
            "company_id": self.company_id.id,
            "name": attachment.name or self.name,
            "sequence": sequence,
            "attachment_id": attachment.id,
        }

    def action_view_stock_picking(self):
        self.ensure_one()
        if not self.stock_picking_id:
            raise ValidationError(_("This document is not linked to a stock picking."))

        return {
            "type": "ir.actions.act_window",
            "name": _("Stock Picking"),
            "res_model": "stock.picking",
            "res_id": self.stock_picking_id.id,
            "view_mode": "form",
            "target": "current",
        }

    def _get_related_summary(self):
        self.ensure_one()
        return {
            "document_id": self.id,
            "doc_no": self.doc_no,
            "name": self.name,
            "doc_type": self.doc_type_id.display_name if self.doc_type_id else False,
            "partner": self.partner_id.display_name if self.partner_id else False,
            "vehicle": self.vehicle_id.display_name if self.vehicle_id else False,
            "stock_picking": self.stock_picking_id.display_name if self.stock_picking_id else False,      
            "driver": self.driver_id.display_name if self.driver_id else False,
            "scope": self.document_scope,
            "state": self.state,
            "compliance_state": self.compliance_state,
            "attachment_count": self.attachment_count,
            "is_expired": self.is_expired,
            "is_expiring_soon": self.is_expiring_soon,
            "valid_to": self.valid_to,
        }

