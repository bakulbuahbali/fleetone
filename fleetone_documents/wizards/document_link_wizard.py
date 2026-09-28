# -*- coding: utf-8 -*-
"""Link existing Odoo attachments without stealing their original ownership."""

from odoo import _, fields, models
from odoo.exceptions import UserError, ValidationError


class FleetoneDocumentLinkWizard(models.TransientModel):
    _name = "fleetone.document.link.wizard"
    _description = "FleetOne Link Existing Attachments Wizard"

    document_id = fields.Many2one(
        "fleetone.document",
        required=True,
        readonly=True,
    )
    attachment_ids = fields.Many2many(
        "ir.attachment",
        "fleetone_document_link_wizard_attachment_rel",
        "wizard_id",
        "attachment_id",
        string="Existing Attachments",
        required=True,
    )
    effective_date = fields.Date(
        default=fields.Date.context_today,
        required=True,
    )
    mark_last_as_current = fields.Boolean(default=True)
    note = fields.Text()

    def action_link(self):
        self.ensure_one()
        self.document_id.check_access("write")
        if not self.attachment_ids:
            raise UserError(_("Please select at least one existing attachment."))

        max_mb = self.document_id.company_id.fleetone_document_max_file_size_mb
        attachments = self.attachment_ids.sorted("id")
        for index, attachment in enumerate(attachments, start=1):
            if max_mb and attachment.file_size and attachment.file_size > max_mb * 1024 * 1024:
                raise ValidationError(
                    _("Attachment '%s' exceeds the company maximum file size of %s MB.")
                    % (attachment.name, max_mb)
                )
            self.env["fleetone.document.line"].create(
                {
                    "document_id": self.document_id.id,
                    "name": attachment.name or _("Linked File"),
                    "attachment_id": attachment.id,
                    "source": "manual",
                    "effective_date": self.effective_date,
                    "is_current": self.mark_last_as_current and index == len(attachments),
                    "note": self.note,
                }
            )

        return {
            "type": "ir.actions.act_window",
            "name": _("Document"),
            "res_model": "fleetone.document",
            "res_id": self.document_id.id,
            "view_mode": "form",
            "target": "current",
        }

