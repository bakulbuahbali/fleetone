# -*- coding: utf-8 -*-
"""FleetOne periodic and ad-hoc access review workflow."""

import json

from odoo import Command, api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError


class FleetOneSecurityAccessReview(models.Model):
    _name = "fleetone.security.access.review"
    _description = "FleetOne Security Access Review"
    _inherit = ["mail.thread", "mail.activity.mixin", "fleetone.security.audit.mixin"]
    _order = "date_start desc, id desc"

    name = fields.Char(string="Review Name", required=True, tracking=True)
    code = fields.Char(
        string="Reference",
        copy=False,
        index=True,
        readonly=True,
        default=lambda self: _("New"),
    )
    company_id = fields.Many2one(
        "res.company",
        string="Company",
        required=True,
        index=True,
        default=lambda self: self.env.company,
        tracking=True,
    )
    reviewer_id = fields.Many2one(
        "res.users",
        string="Reviewer",
        default=lambda self: self.env.user,
        index=True,
        tracking=True,
    )
    requested_by_id = fields.Many2one("res.users", string="Requested By", index=True)
    date_start = fields.Date(
        string="Start Date",
        required=True,
        default=fields.Date.context_today,
        tracking=True,
    )
    date_end = fields.Date(string="End Date")
    review_type = fields.Selection(
        [
            ("periodic", "Periodic (Scheduled)"),
            ("ad_hoc", "Ad-hoc / Incident"),
            ("onboarding", "Onboarding"),
            ("offboarding", "Offboarding"),
            ("other", "Other"),
        ],
        string="Review Type",
        default="periodic",
        required=True,
        tracking=True,
    )
    state = fields.Selection(
        [
            ("draft", "Draft"),
            ("in_progress", "In Progress"),
            ("done", "Done"),
            ("cancelled", "Cancelled"),
        ],
        string="Status",
        default="draft",
        tracking=True,
        index=True,
    )
    notes = fields.Text(string="Notes")
    result_summary = fields.Text(string="Result Summary")
    severity_overall = fields.Selection(
        [
            ("info", "Info"),
            ("low", "Low"),
            ("medium", "Medium"),
            ("high", "High"),
            ("critical", "Critical"),
        ],
        string="Overall Severity",
    )

    scope_type = fields.Selection(
        [
            ("all_internal", "All Internal Users"),
            ("all_portal", "All Portal Users"),
            ("specific_users", "Specific Users"),
            ("roles", "Users with Specific Roles"),
            ("groups", "Users with Specific Groups"),
        ],
        string="Scope Type",
        default="all_internal",
        required=True,
        tracking=True,
    )
    user_ids = fields.Many2many(
        "res.users",
        "fleetone_access_review_user_rel",
        "review_id",
        "user_id",
        string="Users in Scope",
    )
    role_ids = fields.Many2many(
        "fleetone.security.role",
        "fleetone_access_review_role_rel",
        "review_id",
        "role_id",
        string="Roles in Scope",
    )
    group_ids = fields.Many2many(
        "res.groups",
        "fleetone_access_review_group_rel",
        "review_id",
        "group_id",
        string="Groups in Scope",
    )

    line_ids = fields.One2many(
        "fleetone.security.access.review.line",
        "review_id",
        string="Review Lines",
    )
    total_users = fields.Integer(string="Total Users", compute="_compute_stats")
    total_lines = fields.Integer(string="Total Lines", compute="_compute_stats")
    count_required_changes = fields.Integer(
        string="Lines Requiring Changes",
        compute="_compute_stats",
    )
    count_completed_changes = fields.Integer(
        string="Lines Completed",
        compute="_compute_stats",
    )
    progress_percent = fields.Float(string="Progress (%)", compute="_compute_stats")
    snapshot_metadata = fields.Text(string="Snapshot Metadata (JSON)")

    _code_unique = models.Constraint(
        "UNIQUE (code)",
        "Reference must be unique.",
    )

    @api.depends("line_ids", "line_ids.needs_change", "line_ids.status")
    def _compute_stats(self):
        for rec in self:
            lines = rec.line_ids
            rec.total_users = len(lines.mapped("user_id"))
            rec.total_lines = len(lines)
            rec.count_required_changes = len(lines.filtered("needs_change"))
            rec.count_completed_changes = len(
                lines.filtered(lambda line: line.status in ("applied", "no_change_required"))
            )
            rec.progress_percent = (
                100.0 * rec.count_completed_changes / rec.total_lines
                if rec.total_lines
                else 0.0
            )

    @api.constrains("date_start", "date_end")
    def _check_review_dates(self):
        for rec in self:
            if rec.date_end and rec.date_start and rec.date_end < rec.date_start:
                raise ValidationError(_("End Date cannot be earlier than Start Date."))

    @api.model_create_multi
    def create(self, vals_list):
        self.env.user._fleetone_require_security_manager()
        for vals in vals_list:
            if not vals.get("code") or vals.get("code") == _("New"):
                vals["code"] = self.env["ir.sequence"].next_by_code(
                    "fleetone.security.access.review"
                ) or _("New")
        return super().create(vals_list)

    def write(self, vals):
        self.env.user._fleetone_require_security_manager()
        if (
            any(rec.state == "done" for rec in self)
            and not self.env.context.get("fleetone_security_reset_review")
        ):
            raise UserError(_("Completed access reviews cannot be edited. Use Reset to Draft first."))
        return super().write(vals)

    def unlink(self):
        self.env.user._fleetone_require_security_admin()
        if any(rec.state not in ("draft", "cancelled") for rec in self):
            raise UserError(_("Only Draft or Cancelled access reviews can be deleted."))
        return super().unlink()

    def _get_scope_users(self):
        """Preserved helper: calculate users covered by this review."""
        self.ensure_one()
        self.env.user._fleetone_require_security_manager()
        User = self.env["res.users"].sudo()
        company_domain = [("company_ids", "in", self.company_id.id)]

        if self.scope_type == "all_internal":
            return User.search(company_domain + [("share", "=", False)])
        if self.scope_type == "all_portal":
            return User.search(company_domain + [("share", "=", True)])
        if self.scope_type == "specific_users":
            return self.user_ids.filtered(lambda user: self.company_id in user.company_ids)
        if self.scope_type == "roles":
            if not self.role_ids:
                raise UserError(_("Please select at least one role in scope."))
            return self.role_ids.mapped("user_ids").filtered(
                lambda user: self.company_id in user.company_ids
            )
        if self.scope_type == "groups":
            if not self.group_ids:
                raise UserError(_("Please select at least one group in scope."))
            return User.search(company_domain + [("all_group_ids", "in", self.group_ids.ids)])
        return User.browse()

    def action_prepare_lines(self):
        """Build or refresh per-user snapshots without changing access."""
        self.env.user._fleetone_require_security_manager()
        Line = self.env["fleetone.security.access.review.line"].sudo()
        Role = self.env["fleetone.security.role"].sudo()

        for rec in self:
            if rec.state not in ("draft", "in_progress"):
                raise UserError(
                    _("You can only prepare lines when the review is Draft or In Progress.")
                )
            users = rec._get_scope_users()
            roles = Role.search([("user_ids", "in", users.ids)]) if users else Role.browse()
            user_to_roles = {user.id: Role.browse() for user in users}
            for role in roles:
                for user in role.user_ids & users:
                    user_to_roles[user.id] |= role

            rec.snapshot_metadata = json.dumps(
                {
                    "company": rec.company_id.display_name,
                    "scope_type": rec.scope_type,
                    "review_type": rec.review_type,
                    "user_count": len(users),
                    "prepared_by": self.env.user.display_name,
                    "prepared_at": str(fields.Datetime.now()),
                },
                ensure_ascii=False,
                default=str,
            )

            existing = {line.user_id.id: line for line in rec.line_ids}
            for user in users:
                current_roles = user_to_roles.get(user.id, Role.browse())
                current_groups = user.all_group_ids
                if user.id in existing:
                    existing[user.id]._update_snapshot(current_roles, current_groups)
                else:
                    vals = Line._prepare_from_user(rec, user, current_roles, current_groups)
                    Line.create(vals)

            # Keep historical lines, but make scope changes visible to reviewers.
            missing_users = rec.line_ids.mapped("user_id") - users
            for line in rec.line_ids.filtered(lambda line: line.user_id in missing_users):
                if line.status == "pending":
                    line.reviewer_comment = (
                        (line.reviewer_comment or "")
                        + "\n"
                        + _("User is no longer in the current review scope.")
                    ).strip()

            rec._log_security_event(
                name=_("Access review lines prepared"),
                event_type="config_change",
                severity="info",
                summary=_("%s user snapshots prepared.") % len(users),
                extra_data={"review_code": rec.code, "user_ids": users.ids},
            )
        return True

    def action_start(self):
        self.env.user._fleetone_require_security_manager()
        for rec in self:
            if rec.state != "draft":
                raise UserError(_("Only Draft reviews can be started."))
            if not rec.line_ids:
                rec.action_prepare_lines()
            rec.state = "in_progress"
            rec._log_security_event(
                name=_("Access review started"),
                event_type="config_change",
                severity="info",
                summary=_("Review %s moved to In Progress.") % rec.code,
            )
        return True

    def action_done(self):
        self.env.user._fleetone_require_security_manager()
        for rec in self:
            if rec.state != "in_progress":
                raise UserError(_("Only In Progress reviews can be completed."))
            pending = rec.line_ids.filtered(lambda line: line.status == "pending")
            if pending:
                raise UserError(
                    _("Complete every review line before closing the access review.")
                )
            rec.write({"state": "done", "date_end": rec.date_end or fields.Date.context_today(rec)})
            rec._log_security_event(
                name=_("Access review completed"),
                event_type="config_change",
                severity=rec.severity_overall or "info",
                summary=_("Review %s completed.") % rec.code,
            )
        return True

    def action_cancel(self):
        self.env.user._fleetone_require_security_manager()
        for rec in self:
            if rec.state == "done":
                raise UserError(_("A completed review must be reset before it can be cancelled."))
            rec.state = "cancelled"
            rec._log_security_event(
                name=_("Access review cancelled"),
                event_type="config_change",
                severity="medium",
                summary=_("Review %s cancelled.") % rec.code,
            )
        return True

    def action_reset_draft(self):
        self.env.user._fleetone_require_security_admin()
        for rec in self:
            rec.with_context(fleetone_security_reset_review=True).write({"state": "draft"})
            rec._log_security_event(
                name=_("Access review reset to Draft"),
                event_type="config_change",
                severity="high",
                summary=_("Review %s reopened by %s.") % (rec.code, self.env.user.display_name),
            )
        return True

    @api.model
    def cron_generate_periodic_reviews(self):
        """Preserved scheduled hook: create one draft review per due company."""
        self.env.user._fleetone_require_security_manager()
        today = fields.Date.context_today(self)
        companies = self.env["res.company"].sudo().search(
            [("fleetone_security_policy_enabled", "=", True)]
        )
        if not self.env.su:
            companies &= self.env.companies
        for company in companies:
            # Serialize automatic generation within each company.
            self.env.cr.execute("SELECT pg_advisory_xact_lock(%s, %s)", (company.id, -190021))
            frequency_months = {
                "monthly": 1,
                "quarterly": 3,
                "semi_annual": 6,
                "annual": 12,
                "other": 12,
            }.get(company.fleetone_policy_review_frequency or "annual", 12)
            last_review = company.fleetone_policy_last_review
            due = not last_review
            if last_review:
                # Month precision is sufficient for this policy reminder.
                due = (today.year * 12 + today.month) - (
                    last_review.year * 12 + last_review.month
                ) >= frequency_months
            if not due:
                continue
            exists = self.sudo().search_count(
                [
                    ("company_id", "=", company.id),
                    ("review_type", "=", "periodic"),
                    ("state", "in", ("draft", "in_progress")),
                ]
            )
            if exists:
                continue
            review = self.sudo().with_context(
                fleetone_security_cron=True
            ).create(
                {
                    "name": _("Periodic Access Review - %s - %s") % (company.name, today),
                    "company_id": company.id,
                    "reviewer_id": self.env.ref("base.user_admin").id,
                    "review_type": "periodic",
                    "scope_type": "all_internal",
                    "date_start": today,
                }
            )
            review._log_security_event(
                name=_("Periodic access review autogenerated"),
                event_type="config_change",
                severity="info",
                summary=_("A periodic access review was created for %s.") % company.display_name,
                is_system_generated=True,
            )
        return True

    def action_view_lines(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Review Lines"),
            "res_model": "fleetone.security.access.review.line",
            "view_mode": "list,form",
            "domain": [("review_id", "=", self.id)],
            "context": {"default_review_id": self.id},
        }


class FleetOneSecurityAccessReviewLine(models.Model):
    _name = "fleetone.security.access.review.line"
    _description = "FleetOne Security Access Review Line"
    _order = "review_id, user_id"

    review_id = fields.Many2one(
        "fleetone.security.access.review",
        string="Review",
        required=True,
        ondelete="cascade",
        index=True,
    )
    company_id = fields.Many2one(
        "res.company",
        string="Company",
        related="review_id.company_id",
        store=True,
        index=True,
    )
    user_id = fields.Many2one(
        "res.users",
        string="User",
        required=True,
        ondelete="restrict",
        index=True,
    )

    snapshot_role_ids = fields.Many2many(
        "fleetone.security.role",
        "fleetone_access_review_line_role_rel",
        "line_id",
        "role_id",
        string="Snapshot Roles",
    )
    snapshot_group_ids = fields.Many2many(
        "res.groups",
        "fleetone_access_review_line_group_rel",
        "line_id",
        "group_id",
        string="Snapshot Groups",
    )
    snapshot_json = fields.Text(string="Snapshot JSON")

    needs_change = fields.Boolean(string="Needs Change")
    issue_type = fields.Selection(
        [
            ("too_much", "Too Much Access"),
            ("too_little", "Too Little Access"),
            ("wrong_role", "Wrong Role / Assignment"),
            ("inconsistent", "Inconsistent with Policy"),
            ("other", "Other"),
        ],
        string="Issue Type",
    )
    reviewer_comment = fields.Text(string="Reviewer Comment")
    recommended_role_ids = fields.Many2many(
        "fleetone.security.role",
        "fleetone_access_review_line_recommended_role_rel",
        "line_id",
        "role_id",
        string="Recommended Roles",
    )
    recommended_group_ids = fields.Many2many(
        "res.groups",
        "fleetone_access_review_line_recommended_group_rel",
        "line_id",
        "group_id",
        string="Recommended Groups",
        help="Documentation only. Role changes are applied through recommended FleetOne Roles.",
    )
    status = fields.Selection(
        [
            ("pending", "Pending Review"),
            ("approved", "Approved - To Apply"),
            ("applied", "Changes Applied"),
            ("no_change_required", "No Change Required"),
        ],
        string="Status",
        default="pending",
        index=True,
    )
    last_action_date = fields.Datetime(string="Last Action Date")
    last_action_by = fields.Many2one("res.users", string="Last Action By")

    @api.model
    def _prepare_from_user(self, review, user, roles, groups):
        snapshot = {
            "user": user.display_name,
            "login": user.login,
            "company": user.company_id.display_name,
            "roles": roles.mapped("display_name"),
            "groups": groups.mapped("display_name"),
        }
        return {
            "review_id": review.id,
            "user_id": user.id,
            "snapshot_role_ids": [Command.set(roles.ids)],
            "snapshot_group_ids": [Command.set(groups.ids)],
            "snapshot_json": json.dumps(snapshot, ensure_ascii=False, default=str),
            "status": "pending",
        }

    def _update_snapshot(self, roles, groups):
        for rec in self:
            snapshot = {
                "user": rec.user_id.display_name,
                "login": rec.user_id.login,
                "company": rec.user_id.company_id.display_name,
                "roles": roles.mapped("display_name"),
                "groups": groups.mapped("display_name"),
            }
            rec.sudo().write(
                {
                    "snapshot_role_ids": [Command.set(roles.ids)],
                    "snapshot_group_ids": [Command.set(groups.ids)],
                    "snapshot_json": json.dumps(snapshot, ensure_ascii=False, default=str),
                }
            )
        return True

    def action_mark_no_change(self):
        self.env.user._fleetone_require_security_manager()
        for rec in self:
            if rec.review_id.state not in ("draft", "in_progress"):
                raise UserError(_("Review lines can only be evaluated in Draft or In Progress."))
            rec.write(
                {
                    "needs_change": False,
                    "status": "no_change_required",
                    "last_action_date": fields.Datetime.now(),
                    "last_action_by": self.env.user.id,
                }
            )
            rec.review_id._log_security_event(
                name=_("Access review line marked as 'No Change Required'"),
                event_type="access_assignment",
                severity="info",
                target=rec.user_id,
                summary=_("User %s requires no access change.") % rec.user_id.display_name,
            )
        return True

    def action_mark_need_change(self):
        self.env.user._fleetone_require_security_manager()
        for rec in self:
            if rec.review_id.state not in ("draft", "in_progress"):
                raise UserError(_("Review lines can only be evaluated in Draft or In Progress."))
            rec.write(
                {
                    "needs_change": True,
                    "status": "approved",
                    "last_action_date": fields.Datetime.now(),
                    "last_action_by": self.env.user.id,
                }
            )
            rec.review_id._log_security_event(
                name=_("Access review line marked as 'Needs Change'"),
                event_type="access_assignment",
                severity="medium",
                target=rec.user_id,
                summary=_("User %s access requires changes.") % rec.user_id.display_name,
                extra_data={"issue_type": rec.issue_type},
            )
        return True

    def action_apply_recommended_changes(self):
        """Apply FleetOne role recommendations with backend escalation checks."""
        self.env.user._fleetone_require_security_manager()
        Role = self.env["fleetone.security.role"]
        for rec in self:
            if rec.review_id.state != "in_progress":
                raise UserError(_("Recommended changes can only be applied during an In Progress review."))
            user = rec.user_id
            current_roles = Role.search([("user_ids", "in", user.id)])
            recommended_roles = rec.recommended_role_ids
            recommended_roles._check_no_privilege_escalation(user)

            roles_to_add = recommended_roles - current_roles
            roles_to_remove = current_roles - recommended_roles
            for role in roles_to_add:
                role.assign_to_users(user, with_notifications=False)
            for role in roles_to_remove:
                role.remove_from_users(user, with_notifications=False)

            rec.write(
                {
                    "status": "applied",
                    "last_action_date": fields.Datetime.now(),
                    "last_action_by": self.env.user.id,
                }
            )
            rec.review_id._log_security_event(
                name=_("Access review changes applied"),
                event_type="access_assignment",
                severity="high" if rec.issue_type == "too_much" else "medium",
                target=user,
                summary=_("Recommended role changes applied for user %s.") % user.display_name,
                extra_data={
                    "roles_added": roles_to_add.mapped("code"),
                    "roles_removed": roles_to_remove.mapped("code"),
                },
            )
        return True

