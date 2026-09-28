# -*- coding: utf-8 -*-

from odoo import _, api, fields, models


class HrEmployee(models.Model):
    _inherit = "hr.employee"

    fleetone_employee_license_ids = fields.One2many(
        comodel_name="fleetone.employee.license",
        inverse_name="employee_id",
        string="FleetOne Licenses / Certifications / Permits",
        help="All FleetOne employee license, certification, and permit documents linked to this employee.",
    )

    fleetone_employee_license_count = fields.Integer(
        string="License Document Count",
        compute="_compute_fleetone_license_summary",
        help="Total number of FleetOne employee documents linked to this employee.",
    )
    fleetone_employee_license_active_count = fields.Integer(
        string="Active License Count",
        compute="_compute_fleetone_license_summary",
        help="Number of active FleetOne employee documents.",
    )
    fleetone_employee_license_expired_count = fields.Integer(
        string="Expired License Count",
        compute="_compute_fleetone_license_summary",
        help="Number of expired FleetOne employee documents.",
    )
    fleetone_employee_license_expiring_count = fields.Integer(
        string="Expiring Soon Count",
        compute="_compute_fleetone_license_summary",
        help="Number of documents that are expiring soon.",
    )
    fleetone_employee_license_missing_attachment_count = fields.Integer(
        string="Missing Attachment Count",
        compute="_compute_fleetone_license_summary",
        help="Number of documents requiring attachment but currently missing it.",
    )

    fleetone_employee_has_license = fields.Boolean(
        string="Has FleetOne Documents",
        compute="_compute_fleetone_license_summary",
        help="Technical flag indicating whether the employee has at least one FleetOne document.",
    )
    fleetone_employee_has_expired_license = fields.Boolean(
        string="Has Expired FleetOne Document",
        compute="_compute_fleetone_license_summary",
        help="Technical flag indicating whether the employee has at least one expired FleetOne document.",
    )
    fleetone_employee_has_expiring_license = fields.Boolean(
        string="Has Expiring FleetOne Document",
        compute="_compute_fleetone_license_summary",
        help="Technical flag indicating whether the employee has at least one document expiring soon.",
    )
    fleetone_employee_has_missing_attachment = fields.Boolean(
        string="Has Missing Attachment",
        compute="_compute_fleetone_license_summary",
        help="Technical flag indicating whether at least one required attachment is missing.",
    )

    fleetone_employee_next_license_expiry = fields.Date(
        string="Next License Expiry",
        compute="_compute_fleetone_license_summary",
        help="Nearest upcoming expiry date among this employee's active FleetOne documents.",
    )
    fleetone_employee_last_license_expiry = fields.Date(
        string="Last Expired Date",
        compute="_compute_fleetone_license_summary",
        help="Latest expiry date among expired FleetOne documents.",
    )

    fleetone_employee_primary_license_id = fields.Many2one(
        comodel_name="fleetone.employee.license",
        string="Primary FleetOne Document",
        compute="_compute_fleetone_license_summary",
        readonly=True,
        help="Primary employee document chosen from active / expiring records.",
    )
    fleetone_employee_primary_license_status = fields.Selection(
        selection=[
            ("draft", "Draft"),
            ("active", "Active"),
            ("expiring", "Expiring Soon"),
            ("expired", "Expired"),
            ("suspended", "Suspended"),
            ("cancelled", "Cancelled"),
            ("archived", "Archived"),
        ],
        string="Primary FleetOne Document Status",
        compute="_compute_fleetone_license_summary",
        readonly=True,
        help="Status of the primary FleetOne employee document.",
    )
    fleetone_employee_license_overall_status = fields.Selection(
        selection=[
            ("no_document", "No Document"),
            ("compliant", "Compliant"),
            ("expiring", "Expiring Soon"),
            ("expired", "Expired"),
            ("attention", "Needs Attention"),
        ],
        string="FleetOne License Overall Status",
        compute="_compute_fleetone_license_summary",
        readonly=True,
        help="Overall compliance summary of FleetOne employee documents.",
    )

    fleetone_employee_license_alert_message = fields.Char(
        string="FleetOne Alert Message",
        compute="_compute_fleetone_license_summary",
        help="Short operational summary for FleetOne employee document status.",
    )

    @api.depends(
        "fleetone_employee_license_ids",
        "fleetone_employee_license_ids.active",
        "fleetone_employee_license_ids.status",
        "fleetone_employee_license_ids.expiry_date",
        "fleetone_employee_license_ids.is_expired",
        "fleetone_employee_license_ids.is_expiring_soon",
        "fleetone_employee_license_ids.missing_attachment",
        "fleetone_employee_license_ids.attachment_count",
        "fleetone_employee_license_ids.days_to_expiry",
    )
    def _compute_fleetone_license_summary(self):
        far_future = fields.Date.to_date("2099-12-31")

        for employee in self:
            documents = employee.fleetone_employee_license_ids
            active_documents = documents.filtered(
                lambda d: d.active and d.status not in ("archived", "cancelled")
            )
            expired_documents = documents.filtered(lambda d: d.is_expired)
            expiring_documents = documents.filtered(
                lambda d: d.is_expiring_soon and not d.is_expired
            )
            missing_attachment_documents = documents.filtered(
                lambda d: d.missing_attachment
            )

            primary_candidates = active_documents.sorted(
                key=lambda d: (
                    d.expiry_date or far_future,
                    d.days_to_expiry,
                    d.name or "",
                )
            )
            primary_document = primary_candidates[:1]

            next_expiry_dates = active_documents.filtered(
                lambda d: d.expiry_date
            ).mapped("expiry_date")
            expired_dates = expired_documents.filtered(
                lambda d: d.expiry_date
            ).mapped("expiry_date")

            employee.fleetone_employee_license_count = len(documents)
            employee.fleetone_employee_license_active_count = len(active_documents)
            employee.fleetone_employee_license_expired_count = len(expired_documents)
            employee.fleetone_employee_license_expiring_count = len(expiring_documents)
            employee.fleetone_employee_license_missing_attachment_count = len(
                missing_attachment_documents
            )

            employee.fleetone_employee_has_license = bool(documents)
            employee.fleetone_employee_has_expired_license = bool(expired_documents)
            employee.fleetone_employee_has_expiring_license = bool(expiring_documents)
            employee.fleetone_employee_has_missing_attachment = bool(
                missing_attachment_documents
            )

            employee.fleetone_employee_next_license_expiry = (
                min(next_expiry_dates) if next_expiry_dates else False
            )
            employee.fleetone_employee_last_license_expiry = (
                max(expired_dates) if expired_dates else False
            )

            employee.fleetone_employee_primary_license_id = (
                primary_document.id if primary_document else False
            )
            employee.fleetone_employee_primary_license_status = (
                primary_document.status if primary_document else False
            )

            if not documents:
                employee.fleetone_employee_license_overall_status = "no_document"
                employee.fleetone_employee_license_alert_message = _(
                    "No FleetOne employee document found."
                )
            elif expired_documents:
                employee.fleetone_employee_license_overall_status = "expired"
                employee.fleetone_employee_license_alert_message = _(
                    "%s expired document(s) require immediate attention."
                ) % len(expired_documents)
            elif expiring_documents:
                employee.fleetone_employee_license_overall_status = "expiring"
                employee.fleetone_employee_license_alert_message = _(
                    "%s document(s) will expire soon."
                ) % len(expiring_documents)
            elif missing_attachment_documents:
                employee.fleetone_employee_license_overall_status = "attention"
                employee.fleetone_employee_license_alert_message = _(
                    "%s document(s) are missing required attachments."
                ) % len(missing_attachment_documents)
            else:
                employee.fleetone_employee_license_overall_status = "compliant"
                employee.fleetone_employee_license_alert_message = _(
                    "All FleetOne employee documents are compliant."
                )

    def action_open_fleetone_employee_licenses(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Employee Licenses / Certifications / Permits"),
            "res_model": "fleetone.employee.license",
            "view_mode": "list,form",
            "domain": [("employee_id", "=", self.id)],
            "context": {
                "default_employee_id": self.id,
                "search_default_filter_active": 1,
            },
            "target": "current",
        }

    def action_open_fleetone_employee_expired_licenses(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Expired Employee Documents"),
            "res_model": "fleetone.employee.license",
            "view_mode": "list,form",
            "domain": [
                ("employee_id", "=", self.id),
                ("is_expired", "=", True),
            ],
            "context": {
                "default_employee_id": self.id,
            },
            "target": "current",
        }

    def action_open_fleetone_employee_expiring_licenses(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Expiring Employee Documents"),
            "res_model": "fleetone.employee.license",
            "view_mode": "list,form",
            "domain": [
                ("employee_id", "=", self.id),
                ("is_expiring_soon", "=", True),
            ],
            "context": {
                "default_employee_id": self.id,
            },
            "target": "current",
        }

    def action_open_fleetone_employee_missing_attachment_licenses(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Employee Documents Missing Attachment"),
            "res_model": "fleetone.employee.license",
            "view_mode": "list,form",
            "domain": [
                ("employee_id", "=", self.id),
                ("missing_attachment", "=", True),
            ],
            "context": {
                "default_employee_id": self.id,
            },
            "target": "current",
        }

    def action_create_fleetone_employee_license(self):
        """Compatibility API: create in the canonical #8 Driver License model."""
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("New Driver / Employee License"),
            "res_model": "fleetone.driver.license",
            "view_mode": "form",
            "target": "current",
            "context": {
                "default_employee_id": self.id,
                "default_name": self.name,
            },
        }

    def action_open_primary_fleetone_employee_license(self):
        self.ensure_one()
        if not self.fleetone_employee_primary_license_id:
            return False
        return {
            "type": "ir.actions.act_window",
            "name": _("Primary Employee Document"),
            "res_model": "fleetone.employee.license",
            "view_mode": "form",
            "res_id": self.fleetone_employee_primary_license_id.id,
            "target": "current",
            "context": {"create": False},
        }

    def action_schedule_fleetone_employee_license_review(self):
        activity_type = self.env.ref(
            "mail.mail_activity_data_todo",
            raise_if_not_found=False,
        )
        if not activity_type:
            return False

        model_id = self.env["ir.model"]._get_id("hr.employee")
        for employee in self:
            summary = _("Review employee license compliance")
            note = _(
                "Employee: %s\n"
                "Overall Status: %s\n"
                "Total Documents: %s\n"
                "Expired: %s\n"
                "Expiring Soon: %s"
            ) % (
                employee.name or "-",
                dict(
                    self._fields["fleetone_employee_license_overall_status"].selection
                ).get(
                    employee.fleetone_employee_license_overall_status,
                    employee.fleetone_employee_license_overall_status or "-",
                ),
                employee.fleetone_employee_license_count,
                employee.fleetone_employee_license_expired_count,
                employee.fleetone_employee_license_expiring_count,
            )
            self.env["mail.activity"].create({
                "activity_type_id": activity_type.id,
                "res_model_id": model_id,
                "res_id": employee.id,
                "summary": summary,
                "note": note,
                "user_id": self.env.user.id,
                "date_deadline": fields.Date.context_today(employee),
            })
        return True

