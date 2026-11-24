# -*- coding: utf-8 -*-
"""Company-specific FleetOne Documents settings."""

from odoo import fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    fleetone_document_enabled = fields.Boolean(
        related="company_id.fleetone_document_enabled", readonly=False
    )
    fleetone_document_default_reminder_days = fields.Integer(
        related="company_id.fleetone_document_default_reminder_days", readonly=False
    , string='FleetOne Document Reminder Days')
    fleetone_document_warning_days = fields.Integer(
        related="company_id.fleetone_document_warning_days", readonly=False
    )
    fleetone_document_critical_days = fields.Integer(
        related="company_id.fleetone_document_critical_days", readonly=False
    )
    fleetone_document_retention_days = fields.Integer(
        related="company_id.fleetone_document_retention_days", readonly=False
    )
    fleetone_document_review_cycle_days = fields.Integer(
        related="company_id.fleetone_document_review_cycle_days", readonly=False
    )
    fleetone_document_review_notice_days = fields.Integer(
        related="company_id.fleetone_document_review_notice_days", readonly=False
    )
    fleetone_document_max_file_size_mb = fields.Integer(
        related="company_id.fleetone_document_max_file_size_mb", readonly=False
    )

    fleetone_document_auto_schedule_activity = fields.Boolean(
        related="company_id.fleetone_document_auto_schedule_activity", readonly=False
    )
    fleetone_document_activity_type_id = fields.Many2one(
        related="company_id.fleetone_document_activity_type_id", readonly=False
    )
    fleetone_document_default_owner_user_id = fields.Many2one(
        related="company_id.fleetone_document_default_owner_user_id", readonly=False
    )
    fleetone_document_manager_user_id = fields.Many2one(
        related="company_id.fleetone_document_manager_user_id", readonly=False
    )
    fleetone_document_escalate_critical = fields.Boolean(
        related="company_id.fleetone_document_escalate_critical", readonly=False
    )
    fleetone_document_notify_responsible_user = fields.Boolean(
        related="company_id.fleetone_document_notify_responsible_user", readonly=False
    )
    fleetone_document_notify_manager = fields.Boolean(
        related="company_id.fleetone_document_notify_manager", readonly=False
    )

    fleetone_document_default_scope = fields.Selection(
        related="company_id.fleetone_document_default_scope", readonly=False
    )
    fleetone_document_default_priority = fields.Selection(
        related="company_id.fleetone_document_default_priority", readonly=False
    , string='FleetOne Document Default Priority')
    fleetone_document_default_confidentiality = fields.Selection(
        related="company_id.fleetone_document_default_confidentiality", readonly=False
    )
    fleetone_document_default_is_mandatory = fields.Boolean(
        related="company_id.fleetone_document_default_is_mandatory", readonly=False
    )
    fleetone_document_force_attachment = fields.Boolean(
        related="company_id.fleetone_document_force_attachment", readonly=False
    , string='Require FleetOne Document Attachment')
    fleetone_document_force_responsible_user = fields.Boolean(
        related="company_id.fleetone_document_force_responsible_user", readonly=False
    )
    fleetone_document_restrict_confidential_download = fields.Boolean(
        related="company_id.fleetone_document_restrict_confidential_download", readonly=False
    )

    fleetone_document_auto_archive_expired = fields.Boolean(
        related="company_id.fleetone_document_auto_archive_expired", readonly=False
    , string='Auto Archive Expired FleetOne Documents')
    fleetone_document_auto_archive_cancelled = fields.Boolean(
        related="company_id.fleetone_document_auto_archive_cancelled", readonly=False
    , string='Auto Archive Cancelled FleetOne Documents')
    fleetone_document_archive_only_if_attachment_exists = fields.Boolean(
        related="company_id.fleetone_document_archive_only_if_attachment_exists", readonly=False
    )
    fleetone_document_keep_latest_version_only = fields.Boolean(
        related="company_id.fleetone_document_keep_latest_version_only", readonly=False
    )
    fleetone_document_allow_delete_archived = fields.Boolean(
        related="company_id.fleetone_document_allow_delete_archived", readonly=False
    )

