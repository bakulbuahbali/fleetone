
# -*- coding: utf-8 -*-

from odoo import _, api, fields, models


class HrEmployee(models.Model):
    _inherit = "hr.employee"

    # =========================================================
    # Document Relations
    # =========================================================
    fleetone_document_ids = fields.One2many(
        comodel_name="fleetone.document",
        inverse_name="driver_id",
        string="Fleet Documents",
        help="FleetOne documents linked directly to this employee/driver.",
    )

    # =========================================================
    # Document Statistics
    # =========================================================
    fleetone_document_count = fields.Integer(
        string="Documents",
        compute="_compute_fleetone_document_statistics",
        store=False,
        help="Number of FleetOne documents linked to this employee.",
    )

    fleetone_document_active_count = fields.Integer(
        string="Active Documents",
        compute="_compute_fleetone_document_statistics",
        store=False,
        help="Number of active FleetOne documents linked to this employee.",
    )

    fleetone_document_expired_count = fields.Integer(
        string="Expired Documents",
        compute="_compute_fleetone_document_statistics",
        store=False,
        help="Number of expired FleetOne documents linked to this employee.",
    )

    fleetone_document_expiring_count = fields.Integer(
        string="Expiring Soon Documents",
        compute="_compute_fleetone_document_statistics",
        store=False,
        help="Number of FleetOne documents linked to this employee that are expiring soon.",
    )

    fleetone_document_non_compliant_count = fields.Integer(
        string="Non-Compliant Documents",
        compute="_compute_fleetone_document_statistics",
        store=False,
        help="Number of non-compliant FleetOne documents linked to this employee.",
    )

    fleetone_document_has_issues = fields.Boolean(
        string="Has Document Issues",
        compute="_compute_fleetone_document_statistics",
        store=False,
        help="Technical flag indicating whether this employee has expiring, expired, or non-compliant documents.",
    )

    fleetone_document_last_expiry_date = fields.Date(
        string="Nearest Document Expiry",
        compute="_compute_fleetone_document_statistics",
        store=False,
        help="Nearest upcoming expiry date among this employee's FleetOne documents.",
    )

    fleetone_document_last_review_date = fields.Date(
        string="Nearest Document Review",
        compute="_compute_fleetone_document_statistics",
        store=False,
        help="Nearest review date among this employee's FleetOne documents.",
    )

    fleetone_document_required_missing = fields.Boolean(
        string="Required Documents Missing",
        compute="_compute_fleetone_document_statistics",
        store=False,
        help="Technical flag indicating whether this employee has mandatory document issues.",
    )

    # =========================================================
    # Compute Methods
    # =========================================================
    def _compute_fleetone_document_statistics(self):
        document_model = self.env["fleetone.document"]

        for employee in self:
            documents = document_model.search([
                ("driver_id", "=", employee.id),
            ])

            active_documents = documents.filtered(lambda d: d.active)
            expired_documents = documents.filtered(lambda d: d.expiry_status == "expired")
            expiring_documents = documents.filtered(lambda d: d.expiry_status == "expiring")
            non_compliant_documents = documents.filtered(lambda d: d.compliance_state == "non_compliant")
            required_missing_documents = documents.filtered(
                lambda d: d.is_mandatory and not d.has_attachments
            )

            expiry_dates = documents.filtered(lambda d: bool(d.valid_to)).mapped("valid_to")
            review_dates = documents.filtered(lambda d: bool(d.review_date)).mapped("review_date")

            employee.fleetone_document_count = len(documents)
            employee.fleetone_document_active_count = len(active_documents)
            employee.fleetone_document_expired_count = len(expired_documents)
            employee.fleetone_document_expiring_count = len(expiring_documents)
            employee.fleetone_document_non_compliant_count = len(non_compliant_documents)
            employee.fleetone_document_required_missing = bool(required_missing_documents)
            employee.fleetone_document_has_issues = bool(
                expired_documents
                or expiring_documents
                or non_compliant_documents
                or required_missing_documents
            )
            employee.fleetone_document_last_expiry_date = min(expiry_dates) if expiry_dates else False
            employee.fleetone_document_last_review_date = min(review_dates) if review_dates else False

    # =========================================================
    # Business Helpers
    # =========================================================
    def _fleetone_get_document_default_scope(self):
        self.ensure_one()
        return "driver"

    def _fleetone_get_document_default_confidentiality(self):
        self.ensure_one()

        company = self.company_id
        if company and company.fleetone_document_default_confidentiality:
            return company.fleetone_document_default_confidentiality

        return "internal"

    def _fleetone_get_document_default_responsible(self):
        self.ensure_one()

        company = self.company_id
        if self.user_id:
            return self.user_id

        if company and company.fleetone_document_default_owner_user_id:
            return company.fleetone_document_default_owner_user_id

        return self.env.user

    def _fleetone_get_document_default_partner(self):
        self.ensure_one()

        if self.work_contact_id:
            return self.work_contact_id

        if self.user_partner_id:
            return self.user_partner_id

        return False

    def _fleetone_prepare_document_context(self):
        self.ensure_one()

        company = self.company_id
        responsible_user = self._fleetone_get_document_default_responsible()
        partner = self._fleetone_get_document_default_partner()

        return {
            "default_driver_id": self.id,
            "default_company_id": company.id if company else False,
            "default_partner_id": partner.id if partner else False,
            "default_document_scope": self._fleetone_get_document_default_scope(),
            "default_responsible_id": responsible_user.id if responsible_user else False,
            "default_confidentiality": self._fleetone_get_document_default_confidentiality(),
            "default_is_mandatory": company.fleetone_document_default_is_mandatory if company else False,
            "default_is_confidential": company.fleetone_document_default_is_confidential if company else False,
            "default_priority": company.fleetone_document_default_priority if company else "1",
            "default_reminder_days": company.fleetone_document_default_reminder_days if company else 30,
        }

    def _fleetone_get_document_action_domain(self):
        self.ensure_one()
        return [("driver_id", "=", self.id)]

    def _fleetone_get_document_issue_domain(self):
        self.ensure_one()
        return [
            ("driver_id", "=", self.id),
            "|",
            "|",
            ("expiry_status", "in", ["expiring", "expired"]),
            ("compliance_state", "=", "non_compliant"),
            ("needs_attention", "=", True),
        ]

    def _fleetone_get_document_summary(self):
        self.ensure_one()
        return {
            "employee_id": self.id,
            "employee_name": self.display_name,
            "company_id": self.company_id.id if self.company_id else False,
            "document_count": self.fleetone_document_count,
            "active_document_count": self.fleetone_document_active_count,
            "expired_document_count": self.fleetone_document_expired_count,
            "expiring_document_count": self.fleetone_document_expiring_count,
            "non_compliant_document_count": self.fleetone_document_non_compliant_count,
            "required_missing": self.fleetone_document_required_missing,
            "has_document_issues": self.fleetone_document_has_issues,
            "last_expiry_date": self.fleetone_document_last_expiry_date,
            "last_review_date": self.fleetone_document_last_review_date,
        }

    # =========================================================
    # Actions
    # =========================================================
    def action_view_fleetone_documents(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Employee Documents"),
            "res_model": "fleetone.document",
            "view_mode": "list,form,kanban",
            "domain": self._fleetone_get_document_action_domain(),
            "context": self._fleetone_prepare_document_context(),
            "target": "current",
        }

    def action_view_fleetone_document_issues(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Employee Document Issues"),
            "res_model": "fleetone.document",
            "view_mode": "list,form,kanban",
            "domain": self._fleetone_get_document_issue_domain(),
            "context": self._fleetone_prepare_document_context(),
            "target": "current",
        }

    def action_view_fleetone_expired_documents(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Expired Employee Documents"),
            "res_model": "fleetone.document",
            "view_mode": "list,form,kanban",
            "domain": [
                ("driver_id", "=", self.id),
                ("expiry_status", "=", "expired"),
            ],
            "context": self._fleetone_prepare_document_context(),
            "target": "current",
        }

    def action_view_fleetone_expiring_documents(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Expiring Employee Documents"),
            "res_model": "fleetone.document",
            "view_mode": "list,form,kanban",
            "domain": [
                ("driver_id", "=", self.id),
                ("expiry_status", "=", "expiring"),
            ],
            "context": self._fleetone_prepare_document_context(),
            "target": "current",
        }

    def action_view_fleetone_non_compliant_documents(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Non-Compliant Employee Documents"),
            "res_model": "fleetone.document",
            "view_mode": "list,form,kanban",
            "domain": [
                ("driver_id", "=", self.id),
                ("compliance_state", "=", "non_compliant"),
            ],
            "context": self._fleetone_prepare_document_context(),
            "target": "current",
        }

    def action_create_fleetone_document(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("New Employee Document"),
            "res_model": "fleetone.document",
            "view_mode": "form",
            "target": "current",
            "context": self._fleetone_prepare_document_context(),
        }

    # =========================================================
    # Dashboard / Smart Button Helpers
    # =========================================================
    def action_open_fleetone_documents_dashboard(self):
        self.ensure_one()

        action_name = _("Employee Documents")
        if self.fleetone_document_has_issues:
            action_name = _("Employee Documents Requiring Attention")

        return {
            "type": "ir.actions.act_window",
            "name": action_name,
            "res_model": "fleetone.document",
            "view_mode": "kanban,list,form",
            "domain": self._fleetone_get_document_issue_domain()
            if self.fleetone_document_has_issues
            else self._fleetone_get_document_action_domain(),
            "context": self._fleetone_prepare_document_context(),
            "target": "current",
        }
