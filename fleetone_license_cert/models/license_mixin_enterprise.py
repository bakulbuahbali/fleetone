# -*- coding: utf-8 -*-
"""Enterprise lifecycle hardening layered over the preserved active mixin."""

from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError


class FleetOneLicenseCertMixinEnterprise(models.AbstractModel):
    # In-place extension of the original abstract model.  The original mixin
    # already inherits the FleetOne access helper, so this layer only adds the
    # hardened lifecycle behavior without creating a second model identity.
    _inherit = "fleetone.license.cert.mixin"
    _description = "FleetOne License / Certification Reusable Mixin"

    reminder_days = fields.Integer(
        string="Reminder Days",
        default=lambda self: self._default_license_cert_reminder_days(),
        tracking=True,
        help="Number of days before expiry when the record enters the renewal warning window.",
    )

    lifecycle_note = fields.Char(
        string="Last Lifecycle Note",
        readonly=True,
        copy=False,
        tracking=True,
        help="Reason captured by the latest controlled lifecycle or renewal operation.",
    )

    @api.model
    def _default_license_cert_reminder_days(self):
        value = self.env["ir.config_parameter"].sudo().get_param(
            "fleetone_license_cert.default_reminder_days", "30"
        )
        try:
            return max(int(value), 0)
        except (TypeError, ValueError):
            return 30

    def _lc_require_attachment_before_activation(self):
        raw = self.env["ir.config_parameter"].sudo().get_param(
            "fleetone_license_cert.require_attachment_before_activation", "False"
        )
        return str(raw).lower() in {"1", "true", "yes", "on"}

    def _lc_post_lifecycle_message(self, title, note=None):
        for record in self:
            if hasattr(record, "message_post"):
                body = title
                if note:
                    body = "%s<br/>%s" % (title, note)
                record.message_post(body=body)
        return True

    def write(self, vals):
        vals = dict(vals)
        if "state" in vals and not self._lc_has_internal_lifecycle_token():
            raise UserError(
                _("License/Certification State is action-controlled. Use the workflow buttons instead of editing it directly.")
            )
        if "active" in vals and not self._lc_has_internal_lifecycle_token():
            self._lc_require_manager()
        return super().write(vals)

    def unlink(self):
        self._lc_require_manager()
        for record in self:
            if record.state != "draft" or record.has_attachment:
                raise UserError(
                    _("Only draft records without documentary evidence may be deleted. Archive historical records instead.")
                )
        return super().unlink()

    def action_set_to_draft(self):
        self._lc_require_officer()
        self._lc_internal().write({"state": "draft", "lifecycle_note": _("Returned to Draft")})
        self._lc_post_lifecycle_message(_("Record returned to Draft."))
        return True

    def action_activate_record(self):
        self._lc_require_officer()
        today = fields.Date.context_today(self)
        for record in self:
            if record.expiry_date and record.expiry_date < today:
                raise ValidationError(_("An already expired record cannot be activated. Renew it first."))
            if self._lc_require_attachment_before_activation() and not record.has_attachment:
                raise ValidationError(_("An attachment is required before this record can be activated."))
            vals = {"state": "active", "lifecycle_note": _("Activated")}
            if not record.effective_date:
                vals["effective_date"] = today
            record._lc_internal().write(vals)
            record._lc_post_lifecycle_message(_("Record activated."))
        return True

    def action_suspend_record(self):
        self._lc_require_officer()
        self._lc_internal().write({"state": "suspended", "lifecycle_note": _("Suspended")})
        self._lc_post_lifecycle_message(_("Record suspended."))
        return True

    def action_cancel_record(self):
        self._lc_require_manager()
        self._lc_internal().write({"state": "cancel", "lifecycle_note": _("Cancelled")})
        self._lc_post_lifecycle_message(_("Record cancelled."))
        return True

    def action_mark_expired(self):
        self._lc_require_officer()
        records = self.filtered(lambda rec: rec.expiry_status == "expired")
        records._lc_internal().write({"state": "expired", "lifecycle_note": _("Marked expired")})
        records._lc_post_lifecycle_message(_("Record marked Expired."))
        return True

    def action_renew_record(self, expiry_date=False, issue_date=False, effective_date=False, reason=None):
        self._lc_require_officer()
        today = fields.Date.context_today(self)
        for record in self:
            values = record._get_default_renewal_values()
            values.update(
                {
                    "issue_date": issue_date or today,
                    "effective_date": effective_date or issue_date or today,
                    "state": "active",
                    "lifecycle_note": reason or _("Renewed"),
                }
            )
            if expiry_date:
                values["expiry_date"] = expiry_date
            record._lc_internal().write(values)
            record._lc_post_lifecycle_message(_("Record renewed."), reason)
        return True

    def action_open_renewal_wizard(self):
        self.ensure_one()
        self._lc_require_officer()
        context = {
            "default_record_model": self._name,
            "default_issue_date": fields.Date.context_today(self),
            "default_effective_date": fields.Date.context_today(self),
            "default_expiry_date": self.expiry_date,
            "default_current_reference": self.reference or self.serial_number,
        }
        if self._name == "fleetone.driver.license":
            context["default_license_id"] = self.id
        elif self._name == "fleetone.driver.certification":
            context["default_certification_id"] = self.id
        return {
            "type": "ir.actions.act_window",
            "name": _("Renew License / Certification"),
            "res_model": "fleetone.license.cert.renewal.wizard",
            "view_mode": "form",
            "target": "new",
            "context": context,
        }


    def action_schedule_expiry_activity(self, activity_type_xmlid="mail.mail_activity_data_todo"):
        """Schedule a review activity through an authorized business action.

        The original API remains public for compatibility, but read-only users
        must not create operational review activities merely by calling the
        method over RPC. Cron runs use a superuser recordset and therefore pass
        this same backend gate legitimately.
        """
        self._lc_require_officer()
        return super().action_schedule_expiry_activity(activity_type_xmlid=activity_type_xmlid)

    @api.model
    def _cron_schedule_expiry_activities(self, reminder_days=None):
        raw = self.env["ir.config_parameter"].sudo().get_param(
            "fleetone_license_cert.schedule_activities", "True"
        )
        if str(raw).lower() not in {"1", "true", "yes", "on"}:
            return True
        days = reminder_days if reminder_days is not None else self._default_license_cert_reminder_days()
        records = self.sudo().search(self._get_expiring_domain(days=max(int(days or 0), 0)))
        if records:
            records.action_schedule_expiry_activity()
        return True

    @api.model
    def _cron_update_expiry_state(self):
        """Refresh date-derived stored metrics and transition expired active records.

        `fields.Date.context_today()` changes with time, which is not itself an ORM
        dependency.  The explicit refresh prevents a stored warning flag from
        becoming stale simply because no user edited the record that day.
        """
        records = self.sudo().search([("active", "=", True)])
        if records:
            records._compute_expiry_metrics()
        expired = records.filtered(
            lambda rec: rec.expiry_status == "expired" and rec.state == "active"
        )
        if expired:
            expired._lc_internal().write(
                {"state": "expired", "lifecycle_note": _("Automatically expired by expiry date")}
            )
        return True

