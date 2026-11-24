# -*- coding: utf-8 -*-
"""FleetOne security role.

This model is the FleetOne equivalent of the FleetWise Security Group concept.
It bundles normal Odoo groups and adds business scope metadata. Enforcement
continues to use Odoo ACLs, record rules, and method-level checks; role lines do
not generate dynamic ACL records.
"""

import re

from odoo import Command, api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError


class FleetOneSecurityRole(models.Model):
    _name = "fleetone.security.role"
    _description = "FleetOne Security Role"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _rec_name = "display_name"
    _order = "sequence, name, id"

    name = fields.Char(
        string="Role Name",
        required=True,
        tracking=True,
        help="Human-readable role name, for example Fleet Manager or Security Auditor.",
    )
    code = fields.Char(
        string="Technical Code",
        required=True,
        copy=False,
        index=True,
        tracking=True,
        help="Unique snake_case role code used by integrations and administration.",
    )
    display_name = fields.Char(string="Display", compute="_compute_display_name")
    description = fields.Text(string="Description")
    sequence = fields.Integer(string="Sequence", default=10)

    is_global = fields.Boolean(
        string="Global Role",
        default=True,
        tracking=True,
        help="Global roles may be assigned across all companies available to the administrator.",
    )
    company_id = fields.Many2one(
        "res.company",
        string="Primary Company",
        ondelete="restrict",
        index=True,
        tracking=True,
        help="Required when Global Role is disabled.",
    )
    allowed_company_ids = fields.Many2many(
        "res.company",
        "fleetone_role_company_rel",
        "role_id",
        "company_id",
        string="Allowed Companies",
        help="Additional companies covered by this role.",
    )
    allowed_department_ids = fields.Many2many(
        "fleetone.department",
        "fleetone_role_department_rel",
        "role_id",
        "department_id",
        string="Allowed Departments",
        help="FleetWise-style department scope metadata. Later FleetOne addons can consume this scope explicitly.",
    )
    allowed_location_ids = fields.Many2many(
        "fleetone.location",
        "fleetone_role_location_rel",
        "role_id",
        "location_id",
        string="Allowed Locations",
        help="FleetWise-style location scope metadata. Later FleetOne addons can consume this scope explicitly.",
    )

    group_ids = fields.Many2many(
        "res.groups",
        "fleetone_role_group_rel",
        "role_id",
        "group_id",
        string="Base Groups",
        tracking=True,
        help="Odoo groups explicitly bundled by this FleetOne role.",
    )
    all_group_ids = fields.Many2many(
        "res.groups",
        string="All Groups (with implied)",
        compute="_compute_all_group_ids",
        help="Effective group closure, including all implied Odoo groups.",
    )
    user_ids = fields.Many2many(
        "res.users",
        "fleetone_role_user_rel",
        "role_id",
        "user_id",
        string="Assigned Users",
        tracking=True,
        help="Users assigned to this role. Use the Sync Assigned Users button after changing group mappings.",
    )
    user_count = fields.Integer(string="Assigned User Count", compute="_compute_user_count")

    level = fields.Selection(
        [
            ("admin", "Administrator"),
            ("manager", "Manager"),
            ("officer", "Officer"),
            ("user", "User"),
            ("portal", "Portal"),
            ("readonly", "Read Only Auditor"),
        ],
        string="Role Level",
        default="user",
        tracking=True,
    )
    enforce_2fa = fields.Boolean(
        string="Enforce 2FA (Policy)",
        help="Policy metadata. Authentication remains owned by standard Odoo authentication modules.",
    )
    force_password_reset = fields.Boolean(
        string="Force Password Reset (Policy)",
        help="Policy metadata. Password handling remains owned by Odoo.",
    )
    active = fields.Boolean(default=True)

    _code_unique = models.Constraint(
        "UNIQUE (code)",
        "Technical Code must be unique.",
    )

    @api.depends("name", "code")
    def _compute_display_name(self):
        for rec in self:
            rec.display_name = f"{rec.name} [{rec.code}]" if rec.code else (rec.name or "-")

    @api.depends("user_ids")
    def _compute_user_count(self):
        for rec in self:
            rec.user_count = len(rec.user_ids)

    @api.depends("group_ids", "group_ids.all_implied_ids")
    def _compute_all_group_ids(self):
        for rec in self:
            rec.all_group_ids = rec.group_ids.all_implied_ids

    @api.constrains("code")
    def _constrains_code_format(self):
        pattern = re.compile(r"^[a-z][a-z0-9_]*$")
        for rec in self:
            if not pattern.match(rec.code or ""):
                raise ValidationError(
                    _("Technical Code must be snake_case, start with a letter, and contain only a-z, 0-9, and underscores.")
                )

    @api.constrains("is_global", "company_id", "allowed_company_ids")
    def _constrains_company_scope(self):
        for rec in self:
            if not rec.is_global and not rec.company_id:
                raise ValidationError(_("Primary Company is required when Global Role is disabled."))

    @api.constrains("allowed_department_ids", "allowed_location_ids", "company_id", "allowed_company_ids", "is_global")
    def _check_business_scope_company(self):
        for rec in self.filtered(lambda r: not r.is_global):
            company_ids = set(rec.allowed_company_ids.ids)
            if rec.company_id:
                company_ids.add(rec.company_id.id)
            bad_departments = rec.allowed_department_ids.filtered(
                lambda d: d.company_id and d.company_id.id not in company_ids
            )
            bad_locations = rec.allowed_location_ids.filtered(
                lambda l: l.company_id and l.company_id.id not in company_ids
            )
            if bad_departments or bad_locations:
                raise ValidationError(
                    _("Department and location scope must belong to the companies allowed by this role.")
                )

    def _check_user_company(self, users):
        """Preserved public helper: validate role scope before assignment."""
        for rec in self:
            if rec.is_global:
                continue
            allowed = rec.allowed_company_ids | rec.company_id
            bad_users = users.filtered(lambda user: not (user.company_ids & allowed))
            if bad_users:
                raise UserError(
                    _("Some users have no company in common with role '%s': %s")
                    % (rec.display_name, ", ".join(bad_users.mapped("display_name")))
                )
        return True

    def _ensure_groups_loaded(self):
        for rec in self:
            if not rec.all_group_ids:
                raise UserError(
                    _("Role '%s' has no groups linked. Map at least one group before assignment.")
                    % rec.display_name
                )
        return True

    def _check_no_privilege_escalation(self, users=None):
        """Do not let a normal security manager grant Odoo Settings administration."""
        if self.env.is_superuser() or self.env.user.has_group("base.group_system"):
            return True
        if self.env.user.has_group("fleetone_security.group_fleetone_security_admin"):
            # FleetOne Security Admin is deliberately not Odoo Settings Admin.
            forbidden = self.env.ref("base.group_system")
            if any(forbidden in role.all_group_ids for role in self):
                raise AccessError(
                    _("Only an Odoo Settings Administrator may assign a role that grants Settings administration.")
                )
            return True
        self.env.user._fleetone_require_security_manager()
        forbidden = self.env.ref("base.group_system")
        if any(forbidden in role.all_group_ids for role in self):
            raise AccessError(
                _("Only an Odoo Settings Administrator may assign a role that grants Settings administration.")
            )
        return True

    def assign_to_users(self, users, keep_existing=True, with_notifications=True):
        """Preserved public API: assign effective role groups to users."""
        self.ensure_one()
        self.env.user._fleetone_require_security_manager()
        if not users:
            return True
        self._ensure_groups_loaded()
        self._check_user_company(users)
        self._check_no_privilege_escalation(users)

        role_groups = self.all_group_ids
        for user in users:
            before = user.group_ids
            after = before | role_groups if keep_existing else role_groups
            if after != before:
                user.sudo().write({"group_ids": [Command.set(after.ids)]})

        if users - self.user_ids:
            self.with_context(fleetone_skip_role_auto_sync=True).write(
                {"user_ids": [Command.link(user.id) for user in (users - self.user_ids)]}
            )
        if with_notifications:
            self._notify_assignment(users, added=True)
        return True

    def remove_from_users(self, users, with_notifications=True):
        """Preserved public API: revoke groups not needed by another assigned FleetOne role."""
        self.ensure_one()
        self.env.user._fleetone_require_security_manager()
        if not users:
            return True

        role_groups = self.all_group_ids
        Role = self.env["fleetone.security.role"]
        for user in users:
            other_roles = Role.search([("id", "!=", self.id), ("user_ids", "in", user.id)])
            protected_groups = other_roles.mapped("all_group_ids")
            removable = role_groups - protected_groups
            new_groups = user.group_ids - removable
            if new_groups != user.group_ids:
                user.sudo().write({"group_ids": [Command.set(new_groups.ids)]})

        self.with_context(fleetone_skip_role_auto_sync=True).write(
            {"user_ids": [Command.unlink(user.id) for user in (users & self.user_ids)]}
        )
        if with_notifications:
            self._notify_assignment(users, added=False)
        return True

    def replace_on_users(self, users, with_notifications=True):
        """Preserved conservative replace API for FleetOne role assignments."""
        self.ensure_one()
        self.env.user._fleetone_require_security_manager()
        self._check_no_privilege_escalation(users)
        self.assign_to_users(users, keep_existing=True, with_notifications=False)

        Role = self.env["fleetone.security.role"]
        for user in users:
            other_roles = Role.search([("id", "!=", self.id), ("user_ids", "in", user.id)])
            other_groups = other_roles.mapped("all_group_ids")
            target = (user.group_ids - other_groups) | self.all_group_ids
            if target != user.group_ids:
                user.sudo().write({"group_ids": [Command.set(target.ids)]})
        if with_notifications:
            self._notify_assignment(users, added=True, replace=True)
        return True

    def _notify_assignment(self, users, added=True, replace=False):
        self.ensure_one()
        action = "REPLACED" if replace else ("ASSIGNED" if added else "REMOVED")
        self.message_post(
            body=_("<b>Role %s</b> %s for users:<br/>%s")
            % (self.display_name, action, ", ".join(users.mapped("display_name")))
        )
        self.env["fleetone.security.audit.log"].create_log(
            name=_("FleetOne role assignment changed"),
            event_type="role_change",
            severity="high" if replace else "medium",
            target=self,
            summary=_("%s: %s") % (action, ", ".join(users.mapped("display_name"))),
            extra_data={"action": action, "user_ids": users.ids, "role_code": self.code},
        )

    @api.model
    def name_search(self, name="", args=None, operator="ilike", limit=100):
        args = args or []
        domain = ["|", ("name", operator, name), ("code", operator, name)]
        recs = self.search(domain + args, limit=limit)
        return recs.name_get()

    def name_get(self):
        return [(rec.id, rec.display_name or rec.name) for rec in self]

    def action_assign_current_users(self):
        """Compatibility action retained for integrations using active_model=res.users."""
        self.ensure_one()
        active_model = self.env.context.get("active_model")
        active_ids = self.env.context.get("active_ids") or []
        if active_model != "res.users" or not active_ids:
            raise UserError(_("Please select users from a Users list before running this action."))
        return self.assign_to_users(self.env["res.users"].browse(active_ids))

    def action_remove_current_users(self):
        """Compatibility action retained for integrations using active_model=res.users."""
        self.ensure_one()
        active_model = self.env.context.get("active_model")
        active_ids = self.env.context.get("active_ids") or []
        if active_model != "res.users" or not active_ids:
            raise UserError(_("Please select users from a Users list before running this action."))
        return self.remove_from_users(self.env["res.users"].browse(active_ids))

    def action_sync_assigned_users(self):
        """Apply current role group mapping to all explicitly assigned users."""
        for role in self:
            role.assign_to_users(role.user_ids, keep_existing=True, with_notifications=False)
            role.message_post(body=_("Assigned users synchronized with the current role group mapping."))
        return True

    def action_view_assigned_users(self):
        self.ensure_one()
        action = self.env["ir.actions.actions"]._for_xml_id("base.action_res_users")
        action["domain"] = [("id", "in", self.user_ids.ids)]
        action["context"] = {"create": False}
        return action

    def get_effective_groups(self):
        self.ensure_one()
        self._ensure_groups_loaded()
        return self.all_group_ids

    def get_effective_scope(self):
        """Stable helper for later FleetOne addons consuming company/department/location scope."""
        self.ensure_one()
        companies = self.env["res.company"]
        if not self.is_global:
            companies = self.company_id | self.allowed_company_ids
        return {
            "is_global": self.is_global,
            "company_ids": companies.ids,
            "department_ids": self.allowed_department_ids.ids,
            "location_ids": self.allowed_location_ids.ids,
        }

    def get_matrix_row(self):
        self.ensure_one()
        groups = []
        for group in self.all_group_ids:
            xml_id = self._xmlid_for(group)
            groups.append((xml_id or f"id:{group.id}", group.display_name or group.name))
        return {
            "code": self.code,
            "name": self.name,
            "level": self.level,
            "groups": groups,
        }

    def _xmlid_for(self, record):
        if not record:
            return None
        data = record.get_external_id()
        return next(iter(data.values()), None) if data else None

    def write(self, vals):
        self.env.user._fleetone_require_security_manager()
        old_users_by_role = {role.id: role.user_ids for role in self} if "user_ids" in vals else {}
        result = super().write(vals)
        if "user_ids" in vals and not self.env.context.get("fleetone_skip_role_auto_sync"):
            for role in self:
                before = old_users_by_role.get(role.id, self.env["res.users"])
                added = role.user_ids - before
                removed = before - role.user_ids
                if added:
                    role.assign_to_users(added, with_notifications=False)
                if removed:
                    role.remove_from_users(removed, with_notifications=False)
        return result

    @api.model_create_multi
    def create(self, vals_list):
        self.env.user._fleetone_require_security_manager()
        return super().create(vals_list)

    def unlink(self):
        self.env.user._fleetone_require_security_admin()
        return super().unlink()

