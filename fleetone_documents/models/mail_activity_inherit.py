# -*- coding: utf-8 -*-

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class MailActivity(models.Model):
    _inherit = "mail.activity"

    # =========================================================
    # FleetOne Document Related Fields
    # =========================================================
    fleetone_is_document_activity = fields.Boolean(
        string="FleetOne Document Activity",
        compute="_compute_fleetone_document_activity_fields",
        store=True,
        help="Technical flag indicating whether this activity is related to a FleetOne document.",
    )

    fleetone_document_id = fields.Many2one(
        comodel_name="fleetone.document",
        string="FleetOne Document",
        compute="_compute_fleetone_document_activity_fields",
        store=True,
        help="FleetOne document linked to this activity when applicable.",
    )

    fleetone_document_company_id = fields.Many2one(
        comodel_name="res.company",
        string="Document Company",
        compute="_compute_fleetone_document_activity_fields",
        store=True,
        help="Company of the linked FleetOne document.",
    )

    fleetone_document_state = fields.Selection(
        selection=[
            ("draft", "Draft"),
            ("active", "Active"),
            ("expired", "Expired"),
            ("archived", "Archived"),
            ("cancel", "Cancelled"),
        ],
        string="Document Status",
        compute="_compute_fleetone_document_activity_fields",
        store=True,
        help="Current status of the linked FleetOne document.",
    )

    fleetone_document_expiry_status = fields.Selection(
        selection=[
            ("no_expiry", "No Expiry"),
            ("valid", "Valid"),
            ("expiring", "Expiring Soon"),
            ("expired", "Expired"),
        ],
        string="Document Expiry Status",
        compute="_compute_fleetone_document_activity_fields",
        store=True,
        help="Current expiry status of the linked FleetOne document.",
    )

    fleetone_document_compliance_state = fields.Selection(
        selection=[
            ("unknown", "Unknown"),
            ("compliant", "Compliant"),
            ("warning", "Warning"),
            ("non_compliant", "Non-Compliant"),
        ],
        string="Document Compliance State",
        compute="_compute_fleetone_document_activity_fields",
        store=True,
        help="Compliance state of the linked FleetOne document.",
    )

    fleetone_document_responsible_id = fields.Many2one(
        comodel_name="res.users",
        string="Document Responsible User",
        compute="_compute_fleetone_document_activity_fields",
        store=True,
        help="Responsible user defined on the linked FleetOne document.",
    )

    fleetone_document_valid_to = fields.Date(
        string="Document Valid Until",
        compute="_compute_fleetone_document_activity_fields",
        store=True,
        help="Validity end date of the linked FleetOne document.",
    )

    fleetone_document_days_to_expire = fields.Integer(
        string="Document Days to Expire",
        compute="_compute_fleetone_document_activity_fields",
        store=True,
        help="Remaining days until the linked FleetOne document expires.",
    )

    fleetone_document_scope = fields.Selection(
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
        compute="_compute_fleetone_document_activity_fields",
        store=True,
        help="Business scope of the linked FleetOne document.",
    )

    fleetone_activity_bucket = fields.Selection(
        selection=[
            ("other", "Other"),
            ("document_review", "Document Review"),
            ("document_expiring", "Document Expiring"),
            ("document_expired", "Document Expired"),
            ("document_non_compliant", "Document Non-Compliant"),
            ("document_critical", "Document Critical"),
        ],
        string="FleetOne Activity Bucket",
        compute="_compute_fleetone_activity_bucket",
        store=True,
        index=True,
        help="FleetOne categorization bucket for dashboards and reporting.",
    )

    fleetone_needs_escalation = fields.Boolean(
        string="Needs Escalation",
        compute="_compute_fleetone_needs_escalation",
        store=True,
        help="Technical flag indicating whether this document activity should be escalated based on company policy.",
    )

    fleetone_escalation_user_id = fields.Many2one(
        comodel_name="res.users",
        string="Escalation User",
        compute="_compute_fleetone_escalation_user_id",
        store=True,
        help="User who should receive escalation based on company policy.",
    )

    # =========================================================
    # Compute Methods
    # =========================================================
    @api.depends(
        "res_model",
        "res_id",
    )
    def _compute_fleetone_document_activity_fields(self):
        document_model_name = "fleetone.document"
        document_model = self.env[document_model_name]

        for activity in self:
            document = False
            if activity.res_model == document_model_name and activity.res_id:
                document = document_model.browse(activity.res_id).exists()

            activity.fleetone_is_document_activity = bool(document)
            activity.fleetone_document_id = document or False
            activity.fleetone_document_company_id = document.company_id if document else False
            activity.fleetone_document_state = document.state if document else False
            activity.fleetone_document_expiry_status = document.expiry_status if document else False
            activity.fleetone_document_compliance_state = document.compliance_state if document else False
            activity.fleetone_document_responsible_id = document.responsible_id if document else False
            activity.fleetone_document_valid_to = document.valid_to if document else False
            activity.fleetone_document_days_to_expire = document.days_to_expire if document else 0
            activity.fleetone_document_scope = document.document_scope if document else False

    @api.depends(
        "fleetone_is_document_activity",
        "fleetone_document_expiry_status",
        "fleetone_document_compliance_state",
        "fleetone_document_days_to_expire",
    )
    def _compute_fleetone_activity_bucket(self):
        for activity in self:
            bucket = "other"

            if activity.fleetone_is_document_activity:
                if activity.fleetone_document_expiry_status == "expired":
                    bucket = "document_expired"
                elif activity.fleetone_document_compliance_state == "non_compliant":
                    bucket = "document_non_compliant"
                elif activity.fleetone_document_expiry_status == "expiring":
                    if activity.fleetone_document_days_to_expire <= 7:
                        bucket = "document_critical"
                    else:
                        bucket = "document_expiring"
                else:
                    bucket = "document_review"

            activity.fleetone_activity_bucket = bucket

    @api.depends(
        "fleetone_is_document_activity",
        "fleetone_document_company_id",
        "fleetone_document_days_to_expire",
        "fleetone_document_expiry_status",
    )
    def _compute_fleetone_needs_escalation(self):
        for activity in self:
            needs_escalation = False
            company = activity.fleetone_document_company_id

            if activity.fleetone_is_document_activity and company and company.fleetone_document_escalate_critical:
                if activity.fleetone_document_expiry_status == "expired":
                    needs_escalation = True
                elif (
                    activity.fleetone_document_expiry_status == "expiring"
                    and activity.fleetone_document_days_to_expire <= company.fleetone_document_critical_days
                ):
                    needs_escalation = True

            activity.fleetone_needs_escalation = needs_escalation

    @api.depends(
        "fleetone_needs_escalation",
        "fleetone_document_company_id",
    )
    def _compute_fleetone_escalation_user_id(self):
        for activity in self:
            escalation_user = False
            company = activity.fleetone_document_company_id

            if activity.fleetone_needs_escalation and company:
                escalation_user = company.fleetone_document_manager_user_id

            activity.fleetone_escalation_user_id = escalation_user

    # =========================================================
    # Constraints
    # =========================================================
    @api.constrains("fleetone_is_document_activity", "res_model", "res_id")
    def _check_fleetone_document_activity_integrity(self):
        for activity in self:
            if activity.fleetone_is_document_activity:
                if activity.res_model != "fleetone.document" or not activity.res_id:
                    raise ValidationError(
                        _("FleetOne document activity must point to a valid FleetOne document record.")
                    )

    # =========================================================
    # ORM Overrides
    # =========================================================
    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        records._fleetone_postprocess_document_activities_on_create()
        return records

    def write(self, vals):
        result = super().write(vals)
        self._fleetone_postprocess_document_activities_on_write(vals)
        return result

    # =========================================================
    # Postprocess Hooks
    # =========================================================
    def _fleetone_postprocess_document_activities_on_create(self):
        for activity in self.filtered(lambda a: a.fleetone_is_document_activity):
            activity._fleetone_sync_activity_from_document_policy()

    def _fleetone_postprocess_document_activities_on_write(self, vals):
        monitored_fields = {
            "res_model",
            "res_id",
            "user_id",
            "date_deadline",
            "summary",
            "note",
            "activity_type_id",
        }
        if monitored_fields.intersection(set(vals.keys())):
            for activity in self.filtered(lambda a: a.fleetone_is_document_activity):
                activity._fleetone_sync_activity_from_document_policy()

    # =========================================================
    # FleetOne Document Policy Helpers
    # =========================================================
    def _fleetone_sync_activity_from_document_policy(self):
        self.ensure_one()

        if not self.fleetone_is_document_activity or not self.fleetone_document_id:
            return True

        company = self.fleetone_document_company_id
        document = self.fleetone_document_id

        write_vals = {}

        if company:
            target_user = self._fleetone_get_preferred_activity_user()
            if target_user and self.user_id != target_user:
                write_vals["user_id"] = target_user.id

            target_deadline = self._fleetone_get_preferred_deadline()
            if target_deadline and self.date_deadline != target_deadline:
                write_vals["date_deadline"] = target_deadline

            target_summary = self._fleetone_build_activity_summary()
            if target_summary and self.summary != target_summary:
                write_vals["summary"] = target_summary

            target_note = self._fleetone_build_activity_note()
            if target_note and self.note != target_note:
                write_vals["note"] = target_note

        if write_vals:
            super(MailActivity, self).write(write_vals)

        if (
            company
            and company.fleetone_document_notify_manager
            and self.fleetone_needs_escalation
            and self.fleetone_escalation_user_id
        ):
            self._fleetone_ensure_escalation_activity()

        return True

    def _fleetone_get_preferred_activity_user(self):
        self.ensure_one()

        company = self.fleetone_document_company_id
        document = self.fleetone_document_id

        if not company or not document:
            return self.user_id

        if company.fleetone_document_notify_responsible_user and document.responsible_id:
            return document.responsible_id

        if company.fleetone_document_default_owner_user_id:
            return company.fleetone_document_default_owner_user_id

        return self.user_id

    def _fleetone_get_preferred_deadline(self):
        self.ensure_one()

        company = self.fleetone_document_company_id
        document = self.fleetone_document_id
        today = fields.Date.context_today(self)

        if not company or not document:
            return self.date_deadline or today

        if document.valid_to:
            if document.expiry_status == "expired":
                return document.valid_to
            if document.expiry_status == "expiring":
                return document.valid_to

        if document.review_date and company.fleetone_document_notify_before_review:
            notice_days = company.fleetone_document_review_notice_days or 0
            target_date = document.review_date
            if target_date:
                return min(target_date, today) if target_date < today else target_date

        return self.date_deadline or today

    def _fleetone_build_activity_summary(self):
        self.ensure_one()

        document = self.fleetone_document_id
        if not document:
            return self.summary

        if document.expiry_status == "expired":
            return _("Expired Document Follow-up: %s") % (document.display_name,)
        if document.expiry_status == "expiring":
            return _("Expiring Document Follow-up: %s") % (document.display_name,)
        if document.compliance_state == "non_compliant":
            return _("Non-Compliant Document Follow-up: %s") % (document.display_name,)
        return _("Document Review: %s") % (document.display_name,)

    def _fleetone_build_activity_note(self):
        self.ensure_one()

        document = self.fleetone_document_id
        company = self.fleetone_document_company_id

        if not document:
            return self.note or False

        lines = [
            _("FleetOne Document Follow-up"),
            _("Document: %s") % (document.display_name or "-"),
            _("Status: %s") % dict(document._fields["state"].selection).get(document.state, "-"),
            _("Expiry Status: %s") % dict(document._fields["expiry_status"].selection).get(document.expiry_status, "-"),
            _("Compliance State: %s") % dict(document._fields["compliance_state"].selection).get(document.compliance_state, "-"),
            _("Scope: %s") % dict(document._fields["document_scope"].selection).get(document.document_scope, "-"),
            _("Responsible User: %s") % (document.responsible_id.display_name if document.responsible_id else "-"),
            _("Valid Until: %s") % (document.valid_to or "-"),
            _("Days to Expire: %s") % (document.days_to_expire if document.valid_to else "-"),
            _("Company: %s") % (company.display_name if company else "-"),
        ]

        if document.vehicle_id:
            lines.append(_("Vehicle: %s") % (document.vehicle_id.display_name,))
        if document.driver_id:
            lines.append(_("Driver / Employee: %s") % (document.driver_id.display_name,))
        if document.partner_id:
            lines.append(_("Related Partner: %s") % (document.partner_id.display_name,))
        if document.reference:
            lines.append(_("Reference: %s") % (document.reference,))
        if document.doc_type_id:
            lines.append(_("Document Type: %s") % (document.doc_type_id.display_name,))
        if document.note:
            lines.append(_("Internal Note: %s") % (document.note,))

        return "\n".join(lines)

    def _fleetone_ensure_escalation_activity(self):
        self.ensure_one()

        company = self.fleetone_document_company_id
        document = self.fleetone_document_id
        escalation_user = self.fleetone_escalation_user_id

        if not company or not document or not escalation_user:
            return False

        if escalation_user == self.user_id:
            return False

        activity_type = self._fleetone_get_company_activity_type()
        if not activity_type:
            return False

        existing_escalation = self.search([
            ("res_model", "=", "fleetone.document"),
            ("res_id", "=", document.id),
            ("activity_type_id", "=", activity_type.id),
            ("user_id", "=", escalation_user.id),
            ("fleetone_is_document_activity", "=", True),
        ], limit=1)

        escalation_summary = _("Escalation: %s") % (self._fleetone_build_activity_summary(),)
        escalation_note = self._fleetone_build_activity_note()

        if existing_escalation:
            existing_escalation.write({
                "summary": escalation_summary,
                "note": escalation_note,
                "date_deadline": self.date_deadline,
            })
            return existing_escalation

        return self.create([{
            "activity_type_id": activity_type.id,
            "res_model": "fleetone.document",
            "res_id": document.id,
            "user_id": escalation_user.id,
            "date_deadline": self.date_deadline or fields.Date.context_today(self),
            "summary": escalation_summary,
            "note": escalation_note,
        }])[0]

    def _fleetone_get_company_activity_type(self):
        self.ensure_one()

        company = self.fleetone_document_company_id
        if company and company.fleetone_document_activity_type_id:
            return company.fleetone_document_activity_type_id

        return self.env.ref(
            "fleetone_documents.mail_activity_type_document_expiry",
            raise_if_not_found=False,
        )

    # =========================================================
    # Public Actions
    # =========================================================
    def action_fleetone_open_document(self):
        self.ensure_one()

        if not self.fleetone_document_id:
            raise ValidationError(_("This activity is not linked to a FleetOne document."))

        return {
            "type": "ir.actions.act_window",
            "name": _("Fleet Document"),
            "res_model": "fleetone.document",
            "res_id": self.fleetone_document_id.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_fleetone_schedule_escalation_now(self):
        for activity in self:
            if not activity.fleetone_is_document_activity:
                continue
            activity._fleetone_ensure_escalation_activity()

    # =========================================================
    # Company-level Batch Helpers
    # =========================================================
    @api.model
    def _fleetone_sync_company_document_activities(self, company=None):
        domain = [
            ("res_model", "=", "fleetone.document"),
        ]
        if company:
            domain.append(("fleetone_document_company_id", "=", company.id))

        activities = self.search(domain)
        for activity in activities:
            activity._fleetone_sync_activity_from_document_policy()
        return True

    @api.model
    def _fleetone_schedule_missing_document_activities(self, company=None):
        company_domain = []
        if company:
            company_domain = [("id", "=", company.id)]

        companies = self.env["res.company"].search(company_domain)
        document_model = self.env["fleetone.document"]

        for current_company in companies:
            if not current_company.fleetone_document_enabled:
                continue
            if not current_company.fleetone_document_auto_schedule_activity:
                continue

            activity_type = current_company.fleetone_document_activity_type_id or self.env.ref(
                "fleetone_documents.mail_activity_type_document_expiry",
                raise_if_not_found=False,
            )
            if not activity_type:
                continue

            documents = document_model.search([
                ("company_id", "=", current_company.id),
                ("state", "in", ["draft", "active", "expired"]),
                "|",
                ("expiry_status", "in", ["expiring", "expired"]),
                ("compliance_state", "=", "non_compliant"),
            ])

            for document in documents:
                target_user = document.responsible_id or current_company.fleetone_document_default_owner_user_id
                if not target_user:
                    continue

                existing_activity = self.search([
                    ("res_model", "=", "fleetone.document"),
                    ("res_id", "=", document.id),
                    ("activity_type_id", "=", activity_type.id),
                    ("user_id", "=", target_user.id),
                ], limit=1)

                if existing_activity:
                    existing_activity._fleetone_sync_activity_from_document_policy()
                    continue

                note_lines = [
                    _("FleetOne Document Follow-up"),
                    _("Document: %s") % (document.display_name or "-"),
                    _("Expiry Status: %s") % dict(document._fields["expiry_status"].selection).get(document.expiry_status, "-"),
                    _("Compliance State: %s") % dict(document._fields["compliance_state"].selection).get(document.compliance_state, "-"),
                    _("Valid Until: %s") % (document.valid_to or "-"),
                    _("Days to Expire: %s") % (document.days_to_expire if document.valid_to else "-"),
                ]

                self.create([{
                    "activity_type_id": activity_type.id,
                    "res_model": "fleetone.document",
                    "res_id": document.id,
                    "user_id": target_user.id,
                    "date_deadline": document.valid_to or fields.Date.context_today(self),
                    "summary": _("Document Follow-up: %s") % (document.display_name,),
                    "note": "\n".join(note_lines),
                }])

        return True

