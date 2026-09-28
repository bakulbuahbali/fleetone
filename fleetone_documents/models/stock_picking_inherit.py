# -*- coding: utf-8 -*-

from odoo import _, api, fields, models


class StockPicking(models.Model):
    _inherit = "stock.picking"

    # =========================================================
    # Document Relations
    # =========================================================
    fleetone_document_ids = fields.One2many(
        comodel_name="fleetone.document",
        inverse_name="stock_picking_id",
        string="Fleet Documents",
        help="FleetOne documents linked to this stock picking.",
    )

    # =========================================================
    # Document Statistics
    # =========================================================
    fleetone_document_count = fields.Integer(
        string="Documents",
        compute="_compute_fleetone_document_statistics",
        store=False,
        help="Number of FleetOne documents linked to this stock picking.",
    )

    fleetone_document_active_count = fields.Integer(
        string="Active Documents",
        compute="_compute_fleetone_document_statistics",
        store=False,
        help="Number of active FleetOne documents linked to this stock picking.",
    )

    fleetone_document_expired_count = fields.Integer(
        string="Expired Documents",
        compute="_compute_fleetone_document_statistics",
        store=False,
        help="Number of expired FleetOne documents linked to this stock picking.",
    )

    fleetone_document_expiring_count = fields.Integer(
        string="Expiring Soon Documents",
        compute="_compute_fleetone_document_statistics",
        store=False,
        help="Number of FleetOne documents linked to this stock picking that are expiring soon.",
    )

    fleetone_document_non_compliant_count = fields.Integer(
        string="Non-Compliant Documents",
        compute="_compute_fleetone_document_statistics",
        store=False,
        help="Number of non-compliant FleetOne documents linked to this stock picking.",
    )

    fleetone_document_has_issues = fields.Boolean(
        string="Has Document Issues",
        compute="_compute_fleetone_document_statistics",
        store=False,
        help="Technical flag indicating whether this stock picking has expiring, expired, or non-compliant documents.",
    )

    fleetone_document_last_expiry_date = fields.Date(
        string="Nearest Document Expiry",
        compute="_compute_fleetone_document_statistics",
        store=False,
        help="Nearest upcoming expiry date among this stock picking's FleetOne documents.",
    )

    fleetone_document_last_review_date = fields.Date(
        string="Nearest Document Review",
        compute="_compute_fleetone_document_statistics",
        store=False,
        help="Nearest review date among this stock picking's FleetOne documents.",
    )

    # =========================================================
    # Compute Methods
    # =========================================================
    def _compute_fleetone_document_statistics(self):
        document_model = self.env["fleetone.document"]

        for picking in self:
            documents = document_model.search([
                ("stock_picking_id", "=", picking.id),
            ])

            active_documents = documents.filtered(lambda d: d.active)
            expired_documents = documents.filtered(lambda d: d.expiry_status == "expired")
            expiring_documents = documents.filtered(lambda d: d.expiry_status == "expiring")
            non_compliant_documents = documents.filtered(lambda d: d.compliance_state == "non_compliant")

            expiry_dates = documents.filtered(lambda d: bool(d.valid_to)).mapped("valid_to")
            review_dates = documents.filtered(lambda d: bool(d.review_date)).mapped("review_date")

            picking.fleetone_document_count = len(documents)
            picking.fleetone_document_active_count = len(active_documents)
            picking.fleetone_document_expired_count = len(expired_documents)
            picking.fleetone_document_expiring_count = len(expiring_documents)
            picking.fleetone_document_non_compliant_count = len(non_compliant_documents)
            picking.fleetone_document_has_issues = bool(
                expired_documents or expiring_documents or non_compliant_documents
            )
            picking.fleetone_document_last_expiry_date = min(expiry_dates) if expiry_dates else False
            picking.fleetone_document_last_review_date = min(review_dates) if review_dates else False

    # =========================================================
    # Business Helpers
    # =========================================================
    def _fleetone_get_document_default_scope(self):
        self.ensure_one()
        return "inventory"

    def _fleetone_get_document_default_company(self):
        self.ensure_one()
        return self.company_id or self.env.company

    def _fleetone_get_document_default_partner(self):
        self.ensure_one()
        return self.partner_id or False

    def _fleetone_get_document_default_vehicle(self):
        self.ensure_one()
        return False

    def _fleetone_get_document_default_responsible(self):
        self.ensure_one()

        company = self._fleetone_get_document_default_company()
        if company and company.fleetone_document_default_owner_user_id:
            return company.fleetone_document_default_owner_user_id

        if self.user_id:
            return self.user_id

        return self.env.user

    def _fleetone_get_document_reference(self):
        self.ensure_one()
        return self.name or False

    def _fleetone_prepare_document_context(self):
        self.ensure_one()

        company = self._fleetone_get_document_default_company()
        partner = self._fleetone_get_document_default_partner()
        responsible_user = self._fleetone_get_document_default_responsible()
        vehicle = self._fleetone_get_document_default_vehicle()

        return {
            "default_stock_picking_id": self.id,
            "default_company_id": company.id if company else False,
            "default_partner_id": partner.id if partner else False,
            "default_vehicle_id": vehicle.id if vehicle else False,
            "default_document_scope": self._fleetone_get_document_default_scope(),
            "default_responsible_id": responsible_user.id if responsible_user else False,
            "default_reference": self._fleetone_get_document_reference(),
            "default_confidentiality": company.fleetone_document_default_confidentiality if company else "internal",
            "default_is_mandatory": company.fleetone_document_default_is_mandatory if company else False,
            "default_is_confidential": company.fleetone_document_default_is_confidential if company else False,
            "default_priority": company.fleetone_document_default_priority if company else "1",
            "default_reminder_days": company.fleetone_document_default_reminder_days if company else 30,
        }

    def _fleetone_get_document_action_domain(self):
        self.ensure_one()
        return [("stock_picking_id", "=", self.id)]

    def _fleetone_get_document_issue_domain(self):
        self.ensure_one()
        return [
            ("stock_picking_id", "=", self.id),
            "|",
            "|",
            ("expiry_status", "in", ["expiring", "expired"]),
            ("compliance_state", "=", "non_compliant"),
            ("needs_attention", "=", True),
        ]

    def _fleetone_get_document_summary(self):
        self.ensure_one()
        company = self._fleetone_get_document_default_company()
        return {
            "stock_picking_id": self.id,
            "stock_picking_name": self.display_name,
            "stock_picking_reference": self.name,
            "company_id": company.id if company else False,
            "document_count": self.fleetone_document_count,
            "active_document_count": self.fleetone_document_active_count,
            "expired_document_count": self.fleetone_document_expired_count,
            "expiring_document_count": self.fleetone_document_expiring_count,
            "non_compliant_document_count": self.fleetone_document_non_compliant_count,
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
            "name": _("Picking Documents"),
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
            "name": _("Picking Document Issues"),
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
            "name": _("Expired Picking Documents"),
            "res_model": "fleetone.document",
            "view_mode": "list,form,kanban",
            "domain": [
                ("stock_picking_id", "=", self.id),
                ("expiry_status", "=", "expired"),
            ],
            "context": self._fleetone_prepare_document_context(),
            "target": "current",
        }

    def action_view_fleetone_expiring_documents(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Expiring Picking Documents"),
            "res_model": "fleetone.document",
            "view_mode": "list,form,kanban",
            "domain": [
                ("stock_picking_id", "=", self.id),
                ("expiry_status", "=", "expiring"),
            ],
            "context": self._fleetone_prepare_document_context(),
            "target": "current",
        }

    def action_view_fleetone_non_compliant_documents(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Non-Compliant Picking Documents"),
            "res_model": "fleetone.document",
            "view_mode": "list,form,kanban",
            "domain": [
                ("stock_picking_id", "=", self.id),
                ("compliance_state", "=", "non_compliant"),
            ],
            "context": self._fleetone_prepare_document_context(),
            "target": "current",
        }

    def action_create_fleetone_document(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("New Picking Document"),
            "res_model": "fleetone.document",
            "view_mode": "form",
            "target": "current",
            "context": self._fleetone_prepare_document_context(),
        }

    def action_open_fleetone_documents_dashboard(self):
        self.ensure_one()

        action_name = _("Picking Documents")
        if self.fleetone_document_has_issues:
            action_name = _("Picking Documents Requiring Attention")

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

