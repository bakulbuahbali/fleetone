# -*- coding: utf-8 -*-
# Part of FleetOne (Odoo 19 CE). See LICENSE file for full copyright and licensing details.

from datetime import timedelta

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class FleetoneLicenseCertMixin(models.AbstractModel):
    _name = "fleetone.license.cert.mixin"
    _description = "FleetOne License / Certification Reusable Mixin"
    _inherit = ["mail.thread", "mail.activity.mixin", "fleetone.license.cert.access.mixin"]
    _rec_name = "display_name"

    active = fields.Boolean(
        string="Active",
        default=True,
        tracking=True,
        help="If unchecked, the record is archived without being deleted.",
    )

    company_id = fields.Many2one(
        comodel_name="res.company",
        string="Company",
        required=True,
        default=lambda self: self.env.company,
        index=True,
        tracking=True,
    )

    sequence = fields.Integer(
        string="Sequence",
        default=10,
        help="Optional sequence for ordering records in lists or kanban views.",
    )

    name = fields.Char(
        string="Name",
        required=True,
        tracking=True,
        help="Human-readable title of the license, permit, or certification record.",
    )

    display_name = fields.Char(
        string="Display Name",
        compute="_compute_display_name",
        store=True,
        readonly=True,
        help="Computed label shown in many relational widgets.",
    )

    reference = fields.Char(
        string="Reference No.",
        index=True,
        tracking=True,
        help="External number issued by the authority, certificate body, or internal reference.",
    )

    serial_number = fields.Char(
        string="Serial Number",
        index=True,
        tracking=True,
        help="Serial or certificate number, if distinct from the reference number.",
    )

    issuer_partner_id = fields.Many2one(
        comodel_name="res.partner",
        string="Issuer",
        tracking=True,
        help="Organization or person issuing this license/certificate/permit.",
    )

    authority_partner_id = fields.Many2one(
        comodel_name="res.partner",
        string="Authority",
        tracking=True,
        help="Regulatory authority or approving institution related to this record.",
    )

    country_id = fields.Many2one(
        comodel_name="res.country",
        string="Country",
        tracking=True,
        help="Country where the document is issued or valid.",
    )

    issue_date = fields.Date(
        string="Issue Date",
        tracking=True,
        help="Date when the document was issued.",
    )

    effective_date = fields.Date(
        string="Effective Date",
        tracking=True,
        help="Date when the document becomes effective, if different from the issue date.",
    )

    expiry_date = fields.Date(
        string="Expiry Date",
        tracking=True,
        index=True,
        help="Date when the document expires. Leave empty only if it has no expiry.",
    )

    renewal_due_date = fields.Date(
        string="Renewal Due Date",
        compute="_compute_expiry_metrics",
        store=True,
        readonly=True,
        help="Derived date used to start renewal processing before expiry.",
    )

    reminder_days = fields.Integer(
        string="Reminder Days",
        default=30,
        tracking=True,
        help="Number of days before expiry when the record should start appearing as expiring.",
    )

    days_to_expiry = fields.Integer(
        string="Days to Expiry",
        compute="_compute_expiry_metrics",
        store=True,
        readonly=True,
        help="Negative means already expired. Zero means expires today.",
    )

    is_expired = fields.Boolean(
        string="Expired",
        compute="_compute_expiry_metrics",
        store=True,
        readonly=True,
        help="Technical flag indicating the record is already expired.",
    )

    is_expiring = fields.Boolean(
        string="Expiring Soon",
        compute="_compute_expiry_metrics",
        store=True,
        readonly=True,
        help="Technical flag indicating the record is within the reminder window.",
    )

    expiry_status = fields.Selection(
        selection=[
            ("no_expiry", "No Expiry"),
            ("valid", "Valid"),
            ("expiring", "Expiring Soon"),
            ("expired", "Expired"),
        ],
        string="Expiry Status",
        compute="_compute_expiry_metrics",
        store=True,
        readonly=True,
        tracking=True,
        index=True,
        help="System-generated status based on expiry date and reminder days.",
    )

    state = fields.Selection(
        selection=[
            ("draft", "Draft"),
            ("active", "Active"),
            ("expired", "Expired"),
            ("suspended", "Suspended"),
            ("cancel", "Cancelled"),
        ],
        string="State",
        default="draft",
        required=True,
        tracking=True,
        index=True,
        help="Business workflow state. Expiry Status is calculated automatically, while State is the operational lifecycle.",
    )

    last_renewal_date = fields.Date(
        string="Last Renewal Date",
        tracking=True,
        help="Date of the latest completed renewal, if any.",
    )

    next_review_date = fields.Date(
        string="Next Review Date",
        tracking=True,
        help="Optional manual review/check date independent from expiry.",
    )

    notes = fields.Text(
        string="Notes",
        help="Internal notes for operations, audit remarks, or renewal instructions.",
    )

    has_attachment = fields.Boolean(
        string="Has Attachment",
        compute="_compute_attachment_metrics",
        readonly=True,
        help="True if one or more attachments are linked to this record.",
    )

    attachment_count = fields.Integer(
        string='Linked Document Attachments',
        compute="_compute_attachment_metrics",
        readonly=True,
        help="Number of attachments linked directly to this record.",
    )

    can_renew = fields.Boolean(
        string="Can Renew",
        compute="_compute_can_renew",
        readonly=True,
        help="Technical helper to simplify button visibility in views.",
    )

    @api.depends("name", "reference", "serial_number")
    def _compute_display_name(self):
        for record in self:
            parts = [record.name or ""]
            if record.reference:
                parts.append(record.reference)
            elif record.serial_number:
                parts.append(record.serial_number)
            record.display_name = " - ".join([part for part in parts if part]).strip()

    @api.depends("expiry_date", "reminder_days")
    def _compute_expiry_metrics(self):
        today = fields.Date.context_today(self)

        for record in self:
            if not record.expiry_date:
                record.renewal_due_date = False
                record.days_to_expiry = 0
                record.is_expired = False
                record.is_expiring = False
                record.expiry_status = "no_expiry"
                continue

            delta_days = (record.expiry_date - today).days
            renewal_due_date = record.expiry_date - timedelta(days=max(record.reminder_days or 0, 0))

            record.renewal_due_date = renewal_due_date
            record.days_to_expiry = delta_days
            record.is_expired = delta_days < 0
            record.is_expiring = delta_days >= 0 and delta_days <= max(record.reminder_days or 0, 0)

            if record.is_expired:
                record.expiry_status = "expired"
            elif record.is_expiring:
                record.expiry_status = "expiring"
            else:
                record.expiry_status = "valid"

    def _compute_attachment_metrics(self):
        attachment_model = self.env["ir.attachment"].sudo()

        for record in self:
            if not record.id:
                record.attachment_count = 0
                record.has_attachment = False
                continue

            count = attachment_model.search_count(record._get_attachment_domain())
            record.attachment_count = count
            record.has_attachment = count > 0

    @api.depends("state", "expiry_status", "active")
    def _compute_can_renew(self):
        for record in self:
            record.can_renew = bool(
                record.active
                and record.state not in ("cancel",)
                and record.expiry_status in ("expiring", "expired")
            )

    @api.constrains("reminder_days")
    def _check_reminder_days(self):
        for record in self:
            if record.reminder_days < 0:
                raise ValidationError(_("Reminder Days cannot be negative."))

    @api.constrains("issue_date", "effective_date", "expiry_date", "last_renewal_date", "next_review_date")
    def _check_date_consistency(self):
        for record in self:
            if record.issue_date and record.expiry_date and record.expiry_date < record.issue_date:
                raise ValidationError(_("Expiry Date cannot be earlier than Issue Date."))

            if record.effective_date and record.expiry_date and record.expiry_date < record.effective_date:
                raise ValidationError(_("Expiry Date cannot be earlier than Effective Date."))

            if record.last_renewal_date and record.issue_date and record.last_renewal_date < record.issue_date:
                raise ValidationError(_("Last Renewal Date cannot be earlier than Issue Date."))

            if record.next_review_date and record.issue_date and record.next_review_date < record.issue_date:
                raise ValidationError(_("Next Review Date cannot be earlier than Issue Date."))

    @api.constrains("state", "expiry_status")
    def _check_state_expiry_consistency(self):
        for record in self:
            if record.state == "active" and record.expiry_status == "expired":
                raise ValidationError(
                    _("An expired record cannot remain in Active state. Renew it or change the state.")
                )

    def _get_attachment_domain(self):
        self.ensure_one()
        return [
            ("res_model", "=", self._name),
            ("res_id", "=", self.id),
        ]

    def _get_default_renewal_values(self):
        self.ensure_one()
        return {
            "last_renewal_date": fields.Date.context_today(self),
            "state": "active",
        }

    def _get_expiring_domain(self, days=None):
        days = max(days if days is not None else 0, 0)
        today = fields.Date.context_today(self)
        target_date = today + timedelta(days=days)
        return [
            ("active", "=", True),
            ("expiry_date", "!=", False),
            ("expiry_date", ">=", today),
            ("expiry_date", "<=", target_date),
        ]

    def _get_expired_domain(self):
        today = fields.Date.context_today(self)
        return [
            ("active", "=", True),
            ("expiry_date", "!=", False),
            ("expiry_date", "<", today),
        ]

    def _get_missing_attachment_domain(self):
        records = self.filtered(lambda rec: rec.id and not rec.has_attachment)
        return [("id", "in", records.ids)] if records else [("id", "=", 0)]

    def _prepare_expiry_activity_values(self, activity_type, summary=None, note=None, user_id=None):
        self.ensure_one()
        return {
            "activity_type_id": activity_type.id,
            "summary": summary or _("License/Certification Review"),
            "note": note or _("Please review this record because it is expiring or expired."),
            "user_id": user_id or self.env.user.id,
            "res_id": self.id,
            "res_model_id": self.env["ir.model"]._get_id(self._name),
        }

    def action_set_to_draft(self):
        self.write({"state": "draft"})
        return True

    def action_activate_record(self):
        values = {"state": "active"}
        today = fields.Date.context_today(self)

        for record in self:
            update_vals = dict(values)
            if not record.effective_date:
                update_vals["effective_date"] = today
            record.write(update_vals)
        return True

    def action_suspend_record(self):
        self.write({"state": "suspended"})
        return True

    def action_cancel_record(self):
        self.write({"state": "cancel"})
        return True

    def action_mark_expired(self):
        self.filtered(lambda rec: rec.expiry_status == "expired").write({"state": "expired"})
        return True

    def action_renew_record(self, expiry_date=False, issue_date=False, effective_date=False):
        today = fields.Date.context_today(self)

        for record in self:
            vals = record._get_default_renewal_values()
            vals.update({
                "issue_date": issue_date or today,
                "effective_date": effective_date or issue_date or today,
            })
            if expiry_date:
                vals["expiry_date"] = expiry_date
            record.write(vals)
        return True

    def action_view_attachments(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Attachments"),
            "res_model": "ir.attachment",
            "view_mode": "list,form",
            "target": "current",
            "domain": self._get_attachment_domain(),
            "context": {
                "default_res_model": self._name,
                "default_res_id": self.id,
            },
        }

    def action_schedule_expiry_activity(self, activity_type_xmlid="mail.mail_activity_data_todo"):
        activity_type = self.env.ref(activity_type_xmlid, raise_if_not_found=False)
        if not activity_type:
            return False

        for record in self:
            note = _(
                "This record needs attention.\n"
                "State: %(state)s\n"
                "Expiry Status: %(expiry_status)s\n"
                "Expiry Date: %(expiry_date)s"
            ) % {
                "state": dict(record._fields["state"].selection).get(record.state, record.state or "-"),
                "expiry_status": dict(record._fields["expiry_status"].selection).get(
                    record.expiry_status,
                    record.expiry_status or "-"
                ),
                "expiry_date": record.expiry_date or "-",
            }

            existing = self.env["mail.activity"].search([
                ("res_model", "=", record._name),
                ("res_id", "=", record.id),
                ("activity_type_id", "=", activity_type.id),
                ("summary", "=", _("License/Certification Review")),
            ], limit=1)

            if existing:
                continue

            self.env["mail.activity"].create(record._prepare_expiry_activity_values(
                activity_type=activity_type,
                summary=_("License/Certification Review"),
                note=note,
            ))
        return True

    @api.model
    def _cron_update_expiry_state(self):
        """
        Intended to be called from ir.cron on each concrete model inheriting this mixin.
        This helper only updates business state for records that are already expired.
        """
        expired_records = self.search(self._get_expired_domain())
        if expired_records:
            expired_records.action_mark_expired()
        return True

    @api.model
    def _cron_schedule_expiry_activities(self, reminder_days=None):
        """
        Intended to be called from ir.cron on each concrete model inheriting this mixin.
        """
        days = max(reminder_days if reminder_days is not None else 30, 0)
        expiring_records = self.search(self._get_expiring_domain(days=days))
        if expiring_records:
            expiring_records.action_schedule_expiry_activity()
        return True

    def name_get(self):
        result = []
        for record in self:
            label = record.display_name or record.name or _("Unnamed Record")
            result.append((record.id, label))
        return result

    @api.model
    def name_search(self, name="", domain=None, operator="ilike", limit=100):
        domain = list(domain or [])

        if name:
            search_domain = [
                "|",
                "|",
                ("name", operator, name),
                ("reference", operator, name),
                ("serial_number", operator, name),
            ]
            domain = search_domain + domain

        return self.search(domain, limit=limit).name_get()


