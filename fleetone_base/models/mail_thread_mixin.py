
# -*- coding: utf-8 -*-
# Part of FleetOne (Odoo 19 CE). See LICENSE file for full copyright and licensing details.

import logging

from odoo import _, api, fields, models

_logger = logging.getLogger(__name__)


class FleetOneMailThreadMixin(models.AbstractModel):
    """
    FleetOne Core Mail Thread Engine

    Reusable helper mixin for business models that also inherit:
    - mail.thread
    - mail.activity.mixin

    Main goals:
    - safe follower auto-subscribe
    - safe chatter post
    - safe activity scheduling
    - lightweight escalation helpers
    - defensive partner/user/employee/driver resolution
    - reusable hooks for create()/write() integration

    Notes:
    - This mixin is intentionally generic.
    - It does not assume specific business fields always exist.
    - Caller models should explicitly call helper hooks from create()/write()
      when they want follower sync or escalation behavior.
    """

    _name = "fleetone.mail.thread.mixin"
    # _inherit = ["mail.thread", "mail.activity.mixin"]
    _description = "FleetOne Core Mail Thread Engine"

    # =========================================================
    # Field name catalogs
    # =========================================================

    @api.model
    def _ft_mail_partner_field_names(self):
        """
        Candidate field names that may directly point to res.partner.
        """
        return [
            "partner_id",
            "contact_id",
            "responsible_partner_id",
            "manager_partner_id",
            "issuing_partner_id",
        ]

    @api.model
    def _ft_mail_user_field_names(self):
        """
        Candidate field names that may point to res.users.
        """
        return [
            "user_id",
            "responsible_id",
            "manager_id",
            "owner_id",
            "create_uid",
            "write_uid",
        ]

    @api.model
    def _ft_mail_employee_field_names(self):
        """
        Candidate field names that may point to hr.employee.
        """
        return [
            "employee_id",
            "manager_employee_id",
        ]

    @api.model
    def _ft_mail_driver_field_names(self):
        """
        Candidate field names that may point to fleetone.driver.
        """
        return [
            "driver_id",
            "fleetone_driver_id",
        ]

    @api.model
    def _ft_mail_default_relation_field_names(self):
        """
        Combined default relation fields inspected for likely follower candidates.
        """
        result = []
        result.extend(self._ft_mail_partner_field_names())
        result.extend(self._ft_mail_user_field_names())
        result.extend(self._ft_mail_employee_field_names())
        result.extend(self._ft_mail_driver_field_names())
        return result

    # =========================================================
    # Capability checks
    # =========================================================

    def _ft_mail_has_message_post(self):
        self.ensure_one()
        return hasattr(self, "message_post")

    def _ft_mail_has_message_subscribe(self):
        self.ensure_one()
        return hasattr(self, "message_subscribe")

    def _ft_mail_has_activity_schedule(self):
        self.ensure_one()
        return hasattr(self, "activity_schedule")

    # =========================================================
    # Low-level resolvers
    # =========================================================

    def _ft_mail_empty_partner(self):
        return self.env["res.partner"]

    def _ft_mail_resolve_partner_from_user(self, user):
        """
        Resolve partner from res.users safely.
        """
        if not user or user._name != "res.users":
            return self._ft_mail_empty_partner()
        return user.partner_id if user.partner_id else self._ft_mail_empty_partner()

    def _ft_mail_resolve_partner_from_employee(self, employee):
        """
        Resolve best partner from hr.employee safely.

        Priority:
        1. work_contact_id
        2. address_home_id
        3. user_id.partner_id
        """
        if not employee or employee._name != "hr.employee":
            return self._ft_mail_empty_partner()

        if employee._fields.get("work_contact_id") and employee.work_contact_id:
            return employee.work_contact_id

        if employee._fields.get("address_home_id") and employee.address_home_id:
            return employee.address_home_id

        if employee._fields.get("user_id") and employee.user_id and employee.user_id.partner_id:
            return employee.user_id.partner_id

        return self._ft_mail_empty_partner()

    def _ft_mail_resolve_partner_from_driver(self, driver):
        """
        Resolve best partner from fleetone.driver safely.

        Priority:
        1. partner_id
        2. employee_id -> employee partner
        """
        if not driver or driver._name != "fleetone.driver":
            return self._ft_mail_empty_partner()

        if driver._fields.get("partner_id") and driver.partner_id:
            return driver.partner_id

        if driver._fields.get("employee_id") and driver.employee_id:
            return self._ft_mail_resolve_partner_from_employee(driver.employee_id)

        return self._ft_mail_empty_partner()

    def _ft_mail_extract_partner_from_value(self, value):
        """
        Convert an arbitrary record into res.partner safely.

        Supported:
        - res.partner
        - res.users
        - hr.employee
        - fleetone.driver
        """
        if not value:
            return self._ft_mail_empty_partner()

        if value._name == "res.partner":
            return value

        if value._name == "res.users":
            return self._ft_mail_resolve_partner_from_user(value)

        if value._name == "hr.employee":
            return self._ft_mail_resolve_partner_from_employee(value)

        if value._name == "fleetone.driver":
            return self._ft_mail_resolve_partner_from_driver(value)

        return self._ft_mail_empty_partner()

    def _ft_mail_extract_user_from_value(self, value):
        """
        Convert an arbitrary record into res.users safely when possible.
        """
        if not value:
            return self.env["res.users"]

        if value._name == "res.users":
            return value

        if value._name == "hr.employee":
            if value._fields.get("user_id") and value.user_id:
                return value.user_id
            return self.env["res.users"]

        if value._name == "fleetone.driver":
            if value._fields.get("employee_id") and value.employee_id:
                return self._ft_mail_extract_user_from_value(value.employee_id)
            return self.env["res.users"]

        return self.env["res.users"]

    # =========================================================
    # Candidate collection
    # =========================================================

    def _ft_mail_collect_candidate_partners(self, extra_field_names=None, include_create_uid=True):
        """
        Collect likely follower partners from common fields.

        Returns:
            dict[int, res.partner]
        """
        self.ensure_one()

        field_names = list(self._ft_mail_default_relation_field_names())
        if extra_field_names:
            field_names.extend(extra_field_names)

        if not include_create_uid:
            field_names = [x for x in field_names if x not in ("create_uid", "write_uid")]

        partners_by_id = {}

        for field_name in field_names:
            if not self._fields.get(field_name):
                continue

            value = self[field_name]
            if not value:
                continue

            partner = self._ft_mail_extract_partner_from_value(value)
            if partner and partner.exists():
                partners_by_id[partner.id] = partner

        return partners_by_id

    def _ft_mail_get_candidate_partners(self, extra_field_names=None, include_create_uid=True):
        """
        Return candidate partners as a recordset.
        """
        self.ensure_one()
        partners_by_id = self._ft_mail_collect_candidate_partners(
            extra_field_names=extra_field_names,
            include_create_uid=include_create_uid,
        )
        return self.env["res.partner"].browse(list(partners_by_id.keys()))

    def _ft_mail_get_primary_user(self, extra_field_names=None):
        """
        Resolve a likely responsible user for activity assignment.

        Priority:
        1. explicit user-like fields on record
        2. employee-like fields -> user_id
        3. driver-like fields -> employee_id.user_id
        4. current user
        """
        self.ensure_one()

        field_names = []
        field_names.extend(self._ft_mail_user_field_names())
        field_names.extend(self._ft_mail_employee_field_names())
        field_names.extend(self._ft_mail_driver_field_names())

        if extra_field_names:
            field_names.extend(extra_field_names)

        for field_name in field_names:
            if not self._fields.get(field_name):
                continue

            value = self[field_name]
            if not value:
                continue

            user = self._ft_mail_extract_user_from_value(value)
            if user and user.exists():
                return user

        return self.env.user

    # =========================================================
    # Chatter / followers
    # =========================================================

    def _ft_mail_subscribe_partners_safe(self, partners=None, extra_field_names=None):
        """
        Subscribe partners to chatter safely.

        If partners is None, they are auto-detected from the record.
        """
        for record in self:
            if not record._ft_mail_has_message_subscribe():
                continue

            if partners is None:
                target_partners = record._ft_mail_get_candidate_partners(
                    extra_field_names=extra_field_names
                )
            else:
                target_partners = partners.filtered(lambda p: p and p.exists())

            if not target_partners:
                continue

            try:
                record.message_subscribe(partner_ids=target_partners.ids)
            except Exception as exc:
                _logger.debug(
                    "FleetOne mail mixin: failed to subscribe followers on %s(%s): %s",
                    record._name,
                    record.id,
                    exc,
                )
                continue

        return True

    def _ft_mail_subscribe_default_followers(self, extra_field_names=None, include_create_uid=True):
        """
        Auto-subscribe likely follower partners.
        """
        for record in self:
            partners = record._ft_mail_get_candidate_partners(
                extra_field_names=extra_field_names,
                include_create_uid=include_create_uid,
            )
            record._ft_mail_subscribe_partners_safe(partners=partners)
        return True

    def _ft_mail_post_message_safe(
        self,
        body,
        subject=None,
        message_type="comment",
        subtype_xmlid="mail.mt_note",
        partner_ids=None,
    ):
        """
        Post a chatter message safely.
        """
        for record in self:
            if not record._ft_mail_has_message_post():
                continue

            subtype = self.env.ref(subtype_xmlid, raise_if_not_found=False)

            values = {
                "body": body or "",
                "message_type": message_type,
            }
            if subject:
                values["subject"] = subject
            if subtype:
                values["subtype_id"] = subtype.id
            if partner_ids:
                values["partner_ids"] = partner_ids

            try:
                record.message_post(**values)
            except Exception as exc:
                _logger.debug(
                    "FleetOne mail mixin: failed to post message on %s(%s): %s",
                    record._name,
                    record.id,
                    exc,
                )
                continue

        return True

    # =========================================================
    # Activity helpers
    # =========================================================

    @api.model
    def _ft_mail_get_default_activity_type(self):
        """
        Safe default activity type.
        """
        return self.env.ref("mail.mail_activity_data_todo", raise_if_not_found=False)

    def _ft_mail_schedule_activity_safe(
        self,
        summary,
        note=None,
        deadline_date=None,
        user=None,
        activity_type=None,
    ):
        """
        Schedule an activity safely.
        """
        for record in self:
            if not record._ft_mail_has_activity_schedule():
                continue

            chosen_user = user or record._ft_mail_get_primary_user()
            chosen_activity_type = activity_type or self._ft_mail_get_default_activity_type()

            if not chosen_activity_type:
                continue

            try:
                record.activity_schedule(
                    activity_type_id=chosen_activity_type.id,
                    summary=summary or _("Follow-up"),
                    note=note or "",
                    date_deadline=deadline_date or fields.Date.context_today(record),
                    user_id=chosen_user.id if chosen_user else self.env.user.id,
                )
            except Exception as exc:
                _logger.debug(
                    "FleetOne mail mixin: failed to schedule activity on %s(%s): %s",
                    record._name,
                    record.id,
                    exc,
                )
                continue

        return True

    # =========================================================
    # Message builders
    # =========================================================

    def _ft_mail_build_internal_message(self, title, lines=None, footer=None):
        """
        Build a simple internal plain-text message body.
        """
        self.ensure_one()

        parts = []
        if title:
            parts.append(str(title).strip())

        for line in lines or []:
            if line:
                parts.append(f"- {str(line).strip()}")

        if footer:
            parts.append("")
            parts.append(str(footer).strip())

        return "\n".join(parts).strip()

    def _ft_mail_build_record_snapshot_lines(self, field_names=None):
        """
        Build human-readable lines from selected fields that exist on the record.
        """
        self.ensure_one()

        lines = []
        for field_name in field_names or []:
            if not self._fields.get(field_name):
                continue

            value = self[field_name]
            field = self._fields[field_name]
            label = field.string or field_name

            if field.type in ("many2one",):
                display = value.display_name if value else "-"
            elif field.type in ("date",):
                display = fields.Date.to_string(value) if value else "-"
            elif field.type in ("datetime",):
                display = fields.Datetime.to_string(value) if value else "-"
            elif field.type in ("boolean",):
                display = _("Yes") if value else _("No")
            else:
                display = value if value not in (False, None, "") else "-"

            lines.append(_("%s: %s") % (label, display))

        return lines

    def _ft_mail_build_escalation_message(
        self,
        label=None,
        status=None,
        due_date=None,
        extra_lines=None,
    ):
        """
        Build a standard escalation message body.
        """
        self.ensure_one()

        display_label = label or self.display_name or self._description or _("Record")
        lines = [
            _("Record: %s") % display_label,
        ]

        if status:
            lines.append(_("Status: %s") % status)

        if due_date:
            lines.append(_("Due Date: %s") % fields.Date.to_string(due_date))

        if extra_lines:
            lines.extend(extra_lines)

        return self._ft_mail_build_internal_message(
            title=_("Escalation Notice"),
            lines=lines,
            footer=_("Please review this record."),
        )

    def _ft_mail_build_change_message(self, title, tracked_fields=None):
        """
        Build a lightweight change summary message for selected fields.
        """
        self.ensure_one()
        lines = self._ft_mail_build_record_snapshot_lines(field_names=tracked_fields or [])
        return self._ft_mail_build_internal_message(
            title=title,
            lines=lines,
        )

    # =========================================================
    # Date / SLA helpers
    # =========================================================

    def _ft_mail_is_due_within_days(self, date_value, threshold_days=0):
        """
        Return True if date_value is within threshold_days from today.
        """
        self.ensure_one()

        if not date_value:
            return False

        today = fields.Date.context_today(self)
        delta_days = (date_value - today).days
        return delta_days <= threshold_days

    def _ft_mail_is_overdue(self, date_value):
        """
        Return True if date_value is before today.
        """
        self.ensure_one()

        if not date_value:
            return False

        today = fields.Date.context_today(self)
        return date_value < today

    def _ft_mail_escalate_date_field(
        self,
        date_field_name,
        threshold_days=0,
        title=None,
        summary=None,
        note=None,
        extra_partner_field_names=None,
        subscribe_candidates=True,
        schedule_activity=True,
        post_message=True,
        user=None,
        activity_type=None,
        snapshot_field_names=None,
    ):
        """
        Generic escalation helper for an existing date field.

        Behavior:
        - no-op if field does not exist
        - no-op if field has no value
        - if due within threshold, optionally:
            - subscribe likely followers
            - post chatter message
            - schedule activity
        """
        for record in self:
            if not record._fields.get(date_field_name):
                continue

            due_date = record[date_field_name]
            if not due_date:
                continue

            if not record._ft_mail_is_due_within_days(due_date, threshold_days=threshold_days):
                continue

            if subscribe_candidates:
                partners = record._ft_mail_get_candidate_partners(
                    extra_field_names=extra_partner_field_names
                )
                record._ft_mail_subscribe_partners_safe(partners=partners)
            else:
                partners = self.env["res.partner"]

            extra_lines = record._ft_mail_build_record_snapshot_lines(
                field_names=snapshot_field_names or []
            )
            message_body = note or record._ft_mail_build_escalation_message(
                label=record.display_name,
                status=_("Due Soon") if not record._ft_mail_is_overdue(due_date) else _("Overdue"),
                due_date=due_date,
                extra_lines=extra_lines,
            )

            if post_message:
                record._ft_mail_post_message_safe(
                    body=message_body,
                    subject=title or _("Escalation Notice"),
                    message_type="comment",
                    subtype_xmlid="mail.mt_note",
                    partner_ids=partners.ids if partners else None,
                )

            if schedule_activity:
                record._ft_mail_schedule_activity_safe(
                    summary=summary or _("Review expiring / overdue record"),
                    note=message_body,
                    deadline_date=due_date,
                    user=user,
                    activity_type=activity_type,
                )

        return True

    # =========================================================
    # Common caller hooks for create / write
    # =========================================================

    @api.model
    def _ft_mail_watched_relation_fields(self):
        """
        Default relational fields that may affect followers / responsible users.
        Caller models may override this method.
        """
        return self._ft_mail_default_relation_field_names()

    def _ft_mail_should_handle_followers(self):
        """
        Central switch for follower automation.
        Caller models may override this if some models should opt out.
        """
        self.ensure_one()
        return True

    def _ft_mail_handle_create_followers(self, extra_field_names=None):
        """
        Intended to be called from create() in inheriting models.
        """
        for record in self:
            if not record._ft_mail_should_handle_followers():
                continue
            record._ft_mail_subscribe_default_followers(
                extra_field_names=extra_field_names
            )
        return True

    def _ft_mail_handle_write_followers(self, vals, extra_field_names=None):
        """
        Intended to be called from write() in inheriting models.

        Example use in caller:
            res = super().write(vals)
            self._ft_mail_handle_write_followers(vals)
            return res
        """
        watched_fields = set(self._ft_mail_watched_relation_fields())
        if extra_field_names:
            watched_fields.update(extra_field_names)

        if not watched_fields.intersection(vals.keys()):
            return True

        for record in self:
            if not record._ft_mail_should_handle_followers():
                continue
            record._ft_mail_subscribe_default_followers(
                extra_field_names=extra_field_names
            )
        return True

    def _ft_mail_handle_state_change_message(
        self,
        vals,
        state_field="state",
        title=None,
        extra_snapshot_fields=None,
        subtype_xmlid="mail.mt_note",
    ):
        """
        Post a standard message when a state-like field changes.

        Intended to be called from write() after super().write(vals).
        """
        if state_field not in vals:
            return True

        for record in self:
            if not record._fields.get(state_field):
                continue

            lines = record._ft_mail_build_record_snapshot_lines(
                field_names=[state_field] + list(extra_snapshot_fields or [])
            )
            body = record._ft_mail_build_internal_message(
                title=title or _("Status Updated"),
                lines=lines,
            )
            record._ft_mail_post_message_safe(
                body=body,
                subject=title or _("Status Updated"),
                subtype_xmlid=subtype_xmlid,
            )
        return True

    def _ft_mail_handle_date_escalation(
        self,
        date_field_name,
        threshold_days=0,
        title=None,
        summary=None,
        extra_partner_field_names=None,
        snapshot_field_names=None,
        user=None,
        activity_type=None,
    ):
        """
        Convenience wrapper for date-based escalation.
        """
        return self._ft_mail_escalate_date_field(
            date_field_name=date_field_name,
            threshold_days=threshold_days,
            title=title,
            summary=summary,
            extra_partner_field_names=extra_partner_field_names,
            snapshot_field_names=snapshot_field_names,
            user=user,
            activity_type=activity_type,
        )
