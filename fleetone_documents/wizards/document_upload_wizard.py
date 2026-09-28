# -*- coding: utf-8 -*-
"""Upload one or more new attachments as version lines of a document."""

from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError


class FleetoneDocumentUploadWizard(models.TransientModel):
    _name = "fleetone.document.upload.wizard"
    _description = "FleetOne Document Upload Wizard"

    document_id = fields.Many2one(
        "fleetone.document",
        string="Document",
        required=True,
        readonly=True,
    )
    attachment_ids = fields.Many2many(
        "ir.attachment",
        "fleetone_document_upload_wizard_attachment_rel",
        "wizard_id",
        "attachment_id",
        string="Files",
        required=True,
        help="Select or upload one or more files. Each file becomes a separate version line.",
    )
    line_type = fields.Selection(
        [
            ("file", "File"),
            ("scan", "Scan"),
            ("photo", "Photo"),
            ("pdf", "PDF"),
            ("image", "Image"),
            ("other", "Other"),
        ],
        default="file",
        required=True,
    )
    effective_date = fields.Date(
        default=fields.Date.context_today,
        required=True,
    )
    mark_last_as_current = fields.Boolean(
        string="Last File Is Current Version",
        default=True,
    )
    note = fields.Text()

    def _require_document_user(self):
        if self.env.su:
            return True
        if not (
            self.env.user.has_group("fleetone_documents.group_document_user")
            or self.env.user.has_group("fleetone_documents.group_document_officer")
            or self.env.user.has_group("fleetone_documents.group_document_manager")
        ):
            raise UserError(_("FleetOne Document User access is required to upload files."))
        return True

    def action_upload(self):
        self.ensure_one()
        self._require_document_user()
        self.document_id.check_access("write")

        if not self.attachment_ids:
            raise UserError(_("Please select at least one file."))

        company = self.document_id.company_id
        max_mb = company.fleetone_document_max_file_size_mb
        created_lines = self.env["fleetone.document.line"]

        for index, attachment in enumerate(self.attachment_ids.sorted("id"), start=1):
            if max_mb and attachment.file_size and attachment.file_size > max_mb * 1024 * 1024:
                raise ValidationError(
                    _("Attachment '%s' exceeds the company maximum file size of %s MB.")
                    % (attachment.name, max_mb)
                )

            is_current = self.mark_last_as_current and index == len(self.attachment_ids)
            line = self.env["fleetone.document.line"].create(
                {
                    "document_id": self.document_id.id,
                    "name": attachment.name or _("Document File"),
                    "attachment_id": attachment.id,
                    "line_type": self.line_type,
                    "source": "upload",
                    "effective_date": self.effective_date,
                    "is_current": is_current,
                    "note": self.note,
                }
            )
            created_lines |= line

            # Attachments uploaded by the binary widget normally belong to this
            # transient wizard. Re-point only those temporary attachments so
            # standard ir.attachment access follows the permanent document line.
            if attachment.res_model in (False, self._name) and attachment.res_id in (0, self.id):
                attachment.write(
                    {
                        "res_model": "fleetone.document.line",
                        "res_id": line.id,
                    }
                )

        if created_lines and not self.mark_last_as_current and not self.document_id.latest_line_id:
            created_lines[-1].action_set_as_current()

        return {
            "type": "ir.actions.act_window",
            "name": _("Document"),
            "res_model": "fleetone.document",
            "res_id": self.document_id.id,
            "view_mode": "form",
            "target": "current",
        }

