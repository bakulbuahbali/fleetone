# -*- coding: utf-8 -*-

from odoo import _, fields, models
from odoo.exceptions import UserError, ValidationError


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    fleetone_license_expiring_soon_days = fields.Integer(
        string="License Expiring Soon Days",
        config_parameter="fleetone_license.expiring_soon_days",
        default=30,
        help="Default number of days before expiry to mark a license or permit as expiring soon.",
    )
    fleetone_license_enable_auto_activity = fields.Boolean(
        string="Enable Auto Activity",
        config_parameter="fleetone_license.enable_auto_activity",
        default=True,
        help="Automatically create activities for documents that are expiring soon or already expired.",
    )
    fleetone_license_enable_auto_alert = fields.Boolean(
        string="Enable Auto Alert",
        config_parameter="fleetone_license.enable_auto_alert",
        default=True,
        help="Enable alert processing for expiring and expired licenses / permits.",
    )
    fleetone_license_enable_email_notification = fields.Boolean(
        string="Enable Email Notification",
        config_parameter="fleetone_license.enable_email_notification",
        default=False,
        help="Enable email notifications for expiring or expired documents.",
    )
    fleetone_license_enable_employee_documents = fields.Boolean(
        string="Enable Employee Documents",
        config_parameter="fleetone_license.enable_employee_documents",
        default=True,
        help="Enable employee license / certification / permit features.",
    )
    fleetone_license_enable_unit_documents = fields.Boolean(
        string="Enable Unit Documents",
        config_parameter="fleetone_license.enable_unit_documents",
        default=True,
        help="Enable vehicle / unit license and permit features.",
    )
    fleetone_license_enable_vendor_documents = fields.Boolean(
        string="Enable Vendor Documents",
        config_parameter="fleetone_license.enable_vendor_documents",
        default=False,
        help="Enable vendor / partner-related document flows when integrated by other FleetOne addons.",
    )
    fleetone_license_default_activity_type_id = fields.Many2one(
        comodel_name="mail.activity.type",
        string="Default Renewal Activity Type",
        config_parameter="fleetone_license.default_activity_type_id",
        help="Default activity type used when scheduling renewal follow-up.",
    )
    fleetone_license_default_responsible_user_id = fields.Many2one(
        comodel_name="res.users",
        string="Default Responsible User",
        config_parameter="fleetone_license.default_responsible_user_id",
        help="Fallback responsible user for reminders and renewal activities.",
    )
    fleetone_license_notify_before_second_days = fields.Integer(
        string="Second Reminder Before (Days)",
        config_parameter="fleetone_license.notify_before_second_days",
        default=14,
        help="Optional second reminder threshold before expiry.",
    )
    fleetone_license_notify_before_final_days = fields.Integer(
        string="Final Reminder Before (Days)",
        config_parameter="fleetone_license.notify_before_final_days",
        default=3,
        help="Optional final reminder threshold before expiry.",
    )
    fleetone_license_post_expiry_grace_days = fields.Integer(
        string="Post Expiry Grace Days",
        config_parameter="fleetone_license.post_expiry_grace_days",
        default=0,
        help="Default grace days after expiry before escalation becomes critical.",
    )
    fleetone_license_allow_auto_archive_cancelled = fields.Boolean(
        string="Auto Archive Cancelled Documents",
        config_parameter="fleetone_license.allow_auto_archive_cancelled",
        default=False,
        help="Automatically archive cancelled documents during cleanup routines.",
    )
    fleetone_license_allow_auto_archive_expired = fields.Boolean(
        string="Auto Archive Expired Documents",
        config_parameter="fleetone_license.allow_auto_archive_expired",
        default=False,
        help="Automatically archive expired documents when used by scheduled cleanup logic.",
    )
    fleetone_license_show_compliance_widgets = fields.Boolean(
        string="Show Compliance Widgets",
        config_parameter="fleetone_license.show_compliance_widgets",
        default=True,
        help="Show dashboard/compliance helper widgets in FleetOne License views when available.",
    )
    fleetone_license_require_attachment_by_default = fields.Boolean(
        string="Require Attachment by Default",
        config_parameter="fleetone_license.require_attachment_by_default",
        default=False,
        help="Default fallback behavior for new types if attachment policy is not explicitly defined.",
    )
    fleetone_license_allow_non_expiring_documents = fields.Boolean(
        string="Allow Non Expiring Documents",
        config_parameter="fleetone_license.allow_non_expiring_documents",
        default=True,
        help="Allow creation and management of non-expiring documents.",
    )
    fleetone_license_auto_create_todo_activity = fields.Boolean(
        string="Auto Create To-Do Activity",
        config_parameter="fleetone_license.auto_create_todo_activity",
        default=True,
        help="When enabled, the system may create To-Do activities for renewal follow-up.",
    )
    fleetone_license_use_company_specific_sequences = fields.Boolean(
        string="Use Company Specific Sequences",
        config_parameter="fleetone_license.use_company_specific_sequences",
        default=True,
        help="Use company-aware sequences for employee and unit document codes.",
    )
    fleetone_license_cleanup_activity_duplicates = fields.Boolean(
        string="Cleanup Duplicate Activities",
        config_parameter="fleetone_license.cleanup_activity_duplicates",
        default=True,
        help="Avoid creating duplicate renewal activities for the same document.",
    )
    fleetone_license_default_document_priority = fields.Selection(
        selection=[
            ("0", "Low"),
            ("1", "Normal"),
            ("2", "High"),
            ("3", "Critical"),
        ],
        string="Default Document Priority",
        config_parameter="fleetone_license.default_document_priority",
        default="1",
        help="Default priority for new employee or unit license documents.",
    )

    def set_values(self):
        super().set_values()
        self._validate_fleetone_license_settings()
        return True

    def _validate_fleetone_license_settings(self):
        for record in self:
            if record.fleetone_license_expiring_soon_days < 0:
                raise ValidationError(
                    _("License Expiring Soon Days must be greater than or equal to zero.")
                )

            if record.fleetone_license_notify_before_second_days < 0:
                raise ValidationError(
                    _("Second Reminder Before (Days) must be greater than or equal to zero.")
                )

            if record.fleetone_license_notify_before_final_days < 0:
                raise ValidationError(
                    _("Final Reminder Before (Days) must be greater than or equal to zero.")
                )

            if record.fleetone_license_post_expiry_grace_days < 0:
                raise ValidationError(
                    _("Post Expiry Grace Days must be greater than or equal to zero.")
                )

            if (
                record.fleetone_license_notify_before_second_days
                and record.fleetone_license_notify_before_second_days
                > record.fleetone_license_expiring_soon_days
            ):
                raise ValidationError(
                    _(
                        "Second Reminder Before (Days) cannot be greater than License Expiring Soon Days."
                    )
                )

            if (
                record.fleetone_license_notify_before_final_days
                and record.fleetone_license_notify_before_second_days
                and record.fleetone_license_notify_before_final_days
                > record.fleetone_license_notify_before_second_days
            ):
                raise ValidationError(
                    _(
                        "Final Reminder Before (Days) cannot be greater than Second Reminder Before (Days)."
                    )
                )

            if (
                record.fleetone_license_enable_auto_activity
                and not record.fleetone_license_default_activity_type_id
            ):
                raise ValidationError(
                    _(
                        "Default Renewal Activity Type is required when Enable Auto Activity is enabled."
                    )
                )

            if (
                record.fleetone_license_enable_auto_alert
                and not record.fleetone_license_enable_employee_documents
                and not record.fleetone_license_enable_unit_documents
            ):
                raise ValidationError(
                    _(
                        "At least one document scope must be enabled when auto alert is active."
                    )
                )

            if (
                not record.fleetone_license_allow_non_expiring_documents
                and record.fleetone_license_require_attachment_by_default
                and not record.fleetone_license_enable_employee_documents
                and not record.fleetone_license_enable_unit_documents
            ):
                raise ValidationError(
                    _(
                        "Invalid configuration combination detected. Please enable at least one document scope."
                    )
                )

    def action_open_unit_documents(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Unit Licenses / Permits"),
            "res_model": "fleetone.unit.license",
            "view_mode": "list,form",
            "domain": [],
            "context": {
                "search_default_filter_active": 1,
            },
        }

    def action_open_employee_documents(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Employee Licenses / Certifications / Permits"),
            "res_model": "fleetone.employee.license",
            "view_mode": "list,form",
            "domain": [],
            "context": {
                "search_default_filter_active": 1,
            },
        }

    def action_open_license_types(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("License Types"),
            "res_model": "fleetone.license.type",
            "view_mode": "list,form",
            "domain": [],
        }

    def action_open_permit_types(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Permit Types"),
            "res_model": "fleetone.permit.type",
            "view_mode": "list,form",
            "domain": [],
        }

    def action_run_unit_status_refresh(self):
        self.ensure_one()
        if not self.fleetone_license_enable_unit_documents:
            raise UserError(_("Unit document feature is currently disabled in settings."))
        return self.env["fleetone.unit.license"]._cron_refresh_unit_document_status()

    def action_run_employee_status_refresh(self):
        self.ensure_one()
        if not self.fleetone_license_enable_employee_documents:
            raise UserError(_("Employee document feature is currently disabled in settings."))
        return self.env["fleetone.employee.license"]._cron_refresh_employee_document_status()

    def action_run_unit_expiry_activity_scheduler(self):
        self.ensure_one()
        if not self.fleetone_license_enable_auto_activity:
            raise UserError(_("Auto Activity is currently disabled in settings."))
        if not self.fleetone_license_enable_unit_documents:
            raise UserError(_("Unit document feature is currently disabled in settings."))
        return self.env["fleetone.unit.license"]._cron_schedule_expiry_activities()

    def action_run_employee_expiry_activity_scheduler(self):
        self.ensure_one()
        if not self.fleetone_license_enable_auto_activity:
            raise UserError(_("Auto Activity is currently disabled in settings."))
        if not self.fleetone_license_enable_employee_documents:
            raise UserError(_("Employee document feature is currently disabled in settings."))
        return self.env["fleetone.employee.license"]._cron_schedule_expiry_activities()

