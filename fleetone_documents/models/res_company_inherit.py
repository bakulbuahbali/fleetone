# -*- coding: utf-8 -*-

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class ResCompany(models.Model):
    _inherit = "res.company"

    # =========================================================
    # Document Management Policy
    # =========================================================
    fleetone_document_enabled = fields.Boolean(
        string="Enable FleetOne Documents",
        default=True,
        help="Enable company-level document management features for FleetOne.",
    )

    fleetone_document_default_reminder_days = fields.Integer(
        string="Default Reminder Days",
        default=30,
        help="Default number of days before expiry when FleetOne documents should start triggering reminders.",
    )

    fleetone_document_warning_days = fields.Integer(
        string="Warning Days",
        default=14,
        help="Number of days before expiry to classify a document as warning/expiring soon at company level.",
    )

    fleetone_document_critical_days = fields.Integer(
        string="Critical Days",
        default=7,
        help="Number of days before expiry to classify a document as critical at company level.",
    )

    fleetone_document_retention_days = fields.Integer(
        string="Retention Days",
        default=365,
        help="Number of days archived/cancelled documents should be retained before being considered for cleanup or long-term archival.",
    )

    fleetone_document_review_cycle_days = fields.Integer(
        string="Default Review Cycle Days",
        default=180,
        help="Default number of days between document review cycles.",
    )

    # =========================================================
    # Archive / Cleanup Policy
    # =========================================================
    fleetone_document_auto_archive_expired = fields.Boolean(
        string="Auto Archive Expired Documents",
        default=False,
        help="Automatically archive expired documents after company-defined rules are met.",
    )

    fleetone_document_auto_archive_cancelled = fields.Boolean(
        string="Auto Archive Cancelled Documents",
        default=True,
        help="Automatically archive cancelled documents for this company.",
    )

    fleetone_document_archive_only_if_attachment_exists = fields.Boolean(
        string="Archive Only If Attachment Exists",
        default=False,
        help="If enabled, automatic archive actions will only apply to documents that already have at least one attachment line.",
    )

    fleetone_document_keep_latest_version_only = fields.Boolean(
        string="Keep Latest Version as Current",
        default=True,
        help="If enabled, document workflows and business logic should keep only one latest/current version active for each document.",
    )

    fleetone_document_allow_delete_archived = fields.Boolean(
        string="Allow Deletion of Archived Documents",
        default=False,
        help="Allow archived documents to be deleted by authorized users after retention rules are met.",
    )

    # =========================================================
    # Reminder / Activity Policy
    # =========================================================
    fleetone_document_auto_schedule_activity = fields.Boolean(
        string="Auto Schedule Expiry Activity",
        default=True,
        help="Automatically schedule activities for documents that are nearing expiry.",
    )

    fleetone_document_escalate_critical = fields.Boolean(
        string="Escalate Critical Expiry",
        default=True,
        help="Escalate document reminders when expiry reaches the company critical threshold.",
    )

    fleetone_document_notify_responsible_user = fields.Boolean(
        string="Notify Responsible User",
        default=True,
        help="Notify the responsible user for expiring or non-compliant documents.",
    )

    fleetone_document_notify_manager = fields.Boolean(
        string="Notify Manager",
        default=False,
        help="Also notify a manager or administrator for critical expiring documents.",
    )

    fleetone_document_notify_before_review = fields.Boolean(
        string="Notify Before Review Date",
        default=False,
        help="Notify responsible users before a document reaches its next review date.",
    )

    fleetone_document_review_notice_days = fields.Integer(
        string="Review Notice Days",
        default=7,
        help="Number of days before the review date to trigger a notification.",
    )

    fleetone_document_activity_type_id = fields.Many2one(
        comodel_name="mail.activity.type",
        string="Default Document Activity Type",
        help="Default activity type used for FleetOne document reminders and follow-up tasks.",
    )

    fleetone_document_manager_user_id = fields.Many2one(
        comodel_name="res.users",
        string="Document Escalation Manager",
        help="Default manager to notify for critical document situations in this company.",
    )

    # =========================================================
    # Security / Confidentiality Policy
    # =========================================================
    fleetone_document_default_confidentiality = fields.Selection(
        selection=[
            ("public", "Public"),
            ("internal", "Internal"),
            ("restricted", "Restricted"),
            ("confidential", "Confidential"),
        ],
        string="Default Confidentiality",
        default="internal",
        required=True,
        help="Default confidentiality level for new FleetOne documents in this company.",
    )

    fleetone_document_restrict_confidential_download = fields.Boolean(
        string="Restrict Confidential Downloads",
        default=False,
        help="Restrict download of confidential documents to authorized users only.",
    )

    fleetone_document_force_responsible_user = fields.Boolean(
        string="Require Responsible User",
        default=True,
        help="Require every FleetOne document in this company to have a responsible user.",
    )

    fleetone_document_force_attachment = fields.Boolean(
        string="Require Attachment by Default",
        default=False,
        help="Require at least one attachment line by default for new company documents unless business logic overrides it by document type.",
    )

    # =========================================================
    # Defaults for New Documents
    # =========================================================
    fleetone_document_default_scope = fields.Selection(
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
        string="Default Document Scope",
        default="global",
        required=True,
        help="Default scope for new FleetOne documents created for this company.",
    )

    fleetone_document_default_priority = fields.Selection(
        selection=[
            ("0", "Low"),
            ("1", "Normal"),
            ("2", "High"),
            ("3", "Very High"),
        ],
        string="Default Document Priority",
        default="1",
        required=True,
        help="Default priority for new FleetOne documents created for this company.",
    )

    fleetone_document_default_is_mandatory = fields.Boolean(
        string="Mandatory by Default",
        default=False,
        help="Mark new FleetOne documents as mandatory by default for this company.",
    )

    fleetone_document_default_is_confidential = fields.Boolean(
        string="Confidential by Default",
        default=False,
        help="Mark new FleetOne documents as confidential by default for this company.",
    )

    fleetone_document_default_owner_user_id = fields.Many2one(
        comodel_name="res.users",
        string="Default Document Owner",
        help="Default responsible owner for newly created FleetOne documents in this company.",
    )

    # =========================================================
    # Storage / Operational Settings
    # =========================================================
    fleetone_document_max_file_size_mb = fields.Integer(
        string="Maximum File Size (MB)",
        default=25,
        help="Maximum recommended attachment file size in MB for FleetOne documents.",
    )

    fleetone_document_allow_multiple_versions = fields.Boolean(
        string="Allow Multiple Versions by Default",
        default=True,
        help="Allow multiple document lines/versions by default unless the document type overrides this behavior.",
    )

    fleetone_document_auto_fill_review_date = fields.Boolean(
        string="Auto Fill Review Date",
        default=False,
        help="Automatically fill the review date for documents based on the company default review cycle.",
    )

    # =========================================================
    # KPI Fields
    # =========================================================
    fleetone_document_count = fields.Integer(
        string="Document Count",
        compute="_compute_fleetone_document_statistics",
        store=False,
        help="Number of FleetOne documents belonging to this company.",
    )

    fleetone_document_expired_count = fields.Integer(
        string="Expired Documents",
        compute="_compute_fleetone_document_statistics",
        store=False,
        help="Number of expired FleetOne documents in this company.",
    )

    fleetone_document_expiring_count = fields.Integer(
        string="Expiring Soon Documents",
        compute="_compute_fleetone_document_statistics",
        store=False,
        help="Number of FleetOne documents that are nearing expiry in this company.",
    )

    fleetone_document_non_compliant_count = fields.Integer(
        string="Non-Compliant Documents",
        compute="_compute_fleetone_document_statistics",
        store=False,
        help="Number of non-compliant FleetOne documents in this company.",
    )

    # =========================================================
    # Compute Methods
    # =========================================================
    def _compute_fleetone_document_statistics(self):
        document_model = self.env["fleetone.document"]

        for company in self:
            document_count = document_model.search_count([
                ("company_id", "=", company.id),
            ])
            expired_count = document_model.search_count([
                ("company_id", "=", company.id),
                ("expiry_status", "=", "expired"),
            ])
            expiring_count = document_model.search_count([
                ("company_id", "=", company.id),
                ("expiry_status", "=", "expiring"),
            ])
            non_compliant_count = document_model.search_count([
                ("company_id", "=", company.id),
                ("compliance_state", "=", "non_compliant"),
            ])

            company.fleetone_document_count = document_count
            company.fleetone_document_expired_count = expired_count
            company.fleetone_document_expiring_count = expiring_count
            company.fleetone_document_non_compliant_count = non_compliant_count

    # =========================================================
    # Constraints
    # =========================================================
    @api.constrains(
        "fleetone_document_default_reminder_days",
        "fleetone_document_warning_days",
        "fleetone_document_critical_days",
        "fleetone_document_retention_days",
        "fleetone_document_review_cycle_days",
        "fleetone_document_review_notice_days",
        "fleetone_document_max_file_size_mb",
    )
    def _check_fleetone_document_positive_numbers(self):
        for company in self:
            if company.fleetone_document_default_reminder_days < 0:
                raise ValidationError(_("Default Reminder Days cannot be negative."))

            if company.fleetone_document_warning_days < 0:
                raise ValidationError(_("Warning Days cannot be negative."))

            if company.fleetone_document_critical_days < 0:
                raise ValidationError(_("Critical Days cannot be negative."))

            if company.fleetone_document_retention_days < 0:
                raise ValidationError(_("Retention Days cannot be negative."))

            if company.fleetone_document_review_cycle_days < 0:
                raise ValidationError(_("Default Review Cycle Days cannot be negative."))

            if company.fleetone_document_review_notice_days < 0:
                raise ValidationError(_("Review Notice Days cannot be negative."))

            if company.fleetone_document_max_file_size_mb < 1:
                raise ValidationError(_("Maximum File Size (MB) must be at least 1."))

    @api.constrains(
        "fleetone_document_default_reminder_days",
        "fleetone_document_warning_days",
        "fleetone_document_critical_days",
    )
    def _check_fleetone_document_reminder_hierarchy(self):
        for company in self:
            if company.fleetone_document_warning_days > company.fleetone_document_default_reminder_days:
                raise ValidationError(
                    _("Warning Days cannot be greater than Default Reminder Days.")
                )

            if company.fleetone_document_critical_days > company.fleetone_document_warning_days:
                raise ValidationError(
                    _("Critical Days cannot be greater than Warning Days.")
                )

    @api.constrains(
        "fleetone_document_auto_schedule_activity",
        "fleetone_document_activity_type_id",
    )
    def _check_fleetone_document_activity_type(self):
        for company in self:
            if company.fleetone_document_auto_schedule_activity and not company.fleetone_document_activity_type_id:
                continue

    @api.constrains(
        "fleetone_document_notify_manager",
        "fleetone_document_manager_user_id",
    )
    def _check_fleetone_document_manager(self):
        for company in self:
            if company.fleetone_document_notify_manager and not company.fleetone_document_manager_user_id:
                raise ValidationError(
                    _("Document Escalation Manager must be set when Notify Manager is enabled.")
                )

    # =========================================================
    # Onchange Helpers
    # =========================================================
    @api.onchange("fleetone_document_default_is_confidential")
    def _onchange_fleetone_document_default_is_confidential(self):
        for company in self:
            if company.fleetone_document_default_is_confidential and company.fleetone_document_default_confidentiality in (
                "public",
                "internal",
            ):
                company.fleetone_document_default_confidentiality = "confidential"

    @api.onchange("fleetone_document_default_confidentiality")
    def _onchange_fleetone_document_default_confidentiality(self):
        for company in self:
            if company.fleetone_document_default_confidentiality == "confidential":
                company.fleetone_document_default_is_confidential = True

    @api.onchange("fleetone_document_auto_schedule_activity")
    def _onchange_fleetone_document_auto_schedule_activity(self):
        for company in self:
            if not company.fleetone_document_auto_schedule_activity:
                company.fleetone_document_notify_manager = False

    @api.onchange("fleetone_document_warning_days")
    def _onchange_fleetone_document_warning_days(self):
        for company in self:
            if company.fleetone_document_warning_days < company.fleetone_document_critical_days:
                company.fleetone_document_critical_days = company.fleetone_document_warning_days

    @api.onchange("fleetone_document_default_reminder_days")
    def _onchange_fleetone_document_default_reminder_days(self):
        for company in self:
            if company.fleetone_document_warning_days > company.fleetone_document_default_reminder_days:
                company.fleetone_document_warning_days = company.fleetone_document_default_reminder_days

            if company.fleetone_document_critical_days > company.fleetone_document_warning_days:
                company.fleetone_document_critical_days = company.fleetone_document_warning_days

    # =========================================================
    # Business Helpers
    # =========================================================
    def _get_fleetone_document_defaults(self):
        self.ensure_one()
        return {
            "company_id": self.id,
            "reminder_days": self.fleetone_document_default_reminder_days,
            "document_scope": self.fleetone_document_default_scope,
            "priority": self.fleetone_document_default_priority,
            "is_mandatory": self.fleetone_document_default_is_mandatory,
            "is_confidential": self.fleetone_document_default_is_confidential,
            "confidentiality": self.fleetone_document_default_confidentiality,
            "responsible_id": self.fleetone_document_default_owner_user_id.id if self.fleetone_document_default_owner_user_id else False,
        }

    def _get_fleetone_document_policy_summary(self):
        self.ensure_one()
        return {
            "company_id": self.id,
            "fleetone_document_enabled": self.fleetone_document_enabled,
            "default_reminder_days": self.fleetone_document_default_reminder_days,
            "warning_days": self.fleetone_document_warning_days,
            "critical_days": self.fleetone_document_critical_days,
            "retention_days": self.fleetone_document_retention_days,
            "review_cycle_days": self.fleetone_document_review_cycle_days,
            "review_notice_days": self.fleetone_document_review_notice_days,
            "auto_archive_expired": self.fleetone_document_auto_archive_expired,
            "auto_archive_cancelled": self.fleetone_document_auto_archive_cancelled,
            "archive_only_if_attachment_exists": self.fleetone_document_archive_only_if_attachment_exists,
            "keep_latest_version_only": self.fleetone_document_keep_latest_version_only,
            "allow_delete_archived": self.fleetone_document_allow_delete_archived,
            "auto_schedule_activity": self.fleetone_document_auto_schedule_activity,
            "escalate_critical": self.fleetone_document_escalate_critical,
            "notify_responsible_user": self.fleetone_document_notify_responsible_user,
            "notify_manager": self.fleetone_document_notify_manager,
            "default_confidentiality": self.fleetone_document_default_confidentiality,
            "restrict_confidential_download": self.fleetone_document_restrict_confidential_download,
            "force_responsible_user": self.fleetone_document_force_responsible_user,
            "force_attachment": self.fleetone_document_force_attachment,
            "default_scope": self.fleetone_document_default_scope,
            "default_priority": self.fleetone_document_default_priority,
            "default_is_mandatory": self.fleetone_document_default_is_mandatory,
            "default_is_confidential": self.fleetone_document_default_is_confidential,
            "max_file_size_mb": self.fleetone_document_max_file_size_mb,
            "allow_multiple_versions": self.fleetone_document_allow_multiple_versions,
            "auto_fill_review_date": self.fleetone_document_auto_fill_review_date,
        }

    def action_view_fleetone_documents(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Fleet Documents"),
            "res_model": "fleetone.document",
            "view_mode": "list,form,kanban",
            "domain": [("company_id", "=", self.id)],
            "context": {
                "default_company_id": self.id,
            },
        }

    def action_view_expired_fleetone_documents(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Expired Fleet Documents"),
            "res_model": "fleetone.document",
            "view_mode": "list,form,kanban",
            "domain": [
                ("company_id", "=", self.id),
                ("expiry_status", "=", "expired"),
            ],
            "context": {
                "default_company_id": self.id,
                "search_default_expiry_status_expired": 1,
            },
        }

    def action_view_non_compliant_fleetone_documents(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Non-Compliant Fleet Documents"),
            "res_model": "fleetone.document",
            "view_mode": "list,form,kanban",
            "domain": [
                ("company_id", "=", self.id),
                ("compliance_state", "=", "non_compliant"),
            ],
            "context": {
                "default_company_id": self.id,
                "search_default_compliance_state_non_compliant": 1,
            },
        }

