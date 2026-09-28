
# -*- coding: utf-8 -*-
"""Human-readable access matrix lines for FleetOne roles.

These rows document intended module/model access. They never create ACLs or
record rules dynamically; actual enforcement remains explicit Odoo security.
"""

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class FleetOneSecurityRoleLine(models.Model):
    _name = "fleetone.security.role.line"
    _description = "FleetOne Security Role Line"
    _order = "role_id, sequence, id"

    role_id = fields.Many2one(
        "fleetone.security.role",
        string="Role",
        required=True,
        ondelete="cascade",
        index=True,
    )
    sequence = fields.Integer(string="Sequence", default=10)
    name = fields.Char(string="Description")

    module_id = fields.Many2one(
        "ir.module.module",
        string="Odoo Module",
        domain=[("state", "in", ("installed", "to install", "to upgrade"))],
    )
    module_name = fields.Char(
        string="Module Technical Name",
        help="May name a later FleetOne addon without creating a hard dependency.",
    )
    model_id = fields.Many2one("ir.model", string="Business Model")
    model_name = fields.Char(string="Model Technical Name")

    group_id = fields.Many2one(
        "res.groups",
        string="Security Group",
        required=True,
        ondelete="restrict",
    )
    group_xml_id = fields.Char(
        string="Group XML ID",
        compute="_compute_group_xml_id",
    )
    access_level = fields.Selection(
        [
            ("full", "Full Access (Create/Write/Delete)"),
            ("manage", "Manage (Create/Write)"),
            ("edit", "Edit (Write Only)"),
            ("read", "Read Only"),
            ("portal", "Portal Limited"),
            ("none", "No Direct Access"),
        ],
        string="Access Level",
        default="full",
        required=True,
        help="Documentation metadata only. ACLs and record rules are defined explicitly in code.",
    )
    is_mandatory = fields.Boolean(string="Mandatory Group")
    applies_to_portal = fields.Boolean(string="Applies to Portal Users")
    notes = fields.Text(string="Notes")

    is_global = fields.Boolean(string="Global Scope")
    company_id = fields.Many2one("res.company", string="Company", ondelete="restrict")

    @api.depends("group_id")
    def _compute_group_xml_id(self):
        for rec in self:
            mapping = rec.group_id.get_external_id() if rec.group_id else {}
            rec.group_xml_id = next(iter(mapping.values()), False) if mapping else False

    @api.onchange("group_id", "model_id", "module_id")
    def _onchange_autofill_name_and_tech(self):
        for rec in self:
            if rec.module_id and not rec.module_name:
                rec.module_name = rec.module_id.name
            if rec.model_id and not rec.model_name:
                rec.model_name = rec.model_id.model
            if not rec.name:
                labels = []
                if rec.group_id:
                    labels.append(rec.group_id.display_name)
                if rec.model_id:
                    labels.append(rec.model_id.name)
                elif rec.module_id:
                    labels.append(rec.module_id.shortdesc or rec.module_id.name)
                rec.name = " - ".join(filter(None, labels)) or False

    @api.constrains("module_name")
    def _constrains_module_name_not_blank(self):
        for rec in self:
            if rec.module_id and not rec.module_name:
                raise ValidationError(_("Module Technical Name is required when Odoo Module is selected."))

    @api.constrains("model_name")
    def _constrains_model_name_when_model_id(self):
        for rec in self:
            if rec.model_id and not rec.model_name:
                raise ValidationError(_("Model Technical Name is required when Business Model is selected."))

    @api.constrains("role_id", "company_id", "is_global")
    def _check_company_scope(self):
        for rec in self:
            if rec.is_global or not rec.company_id or rec.role_id.is_global:
                continue
            allowed = rec.role_id.allowed_company_ids | rec.role_id.company_id
            if rec.company_id not in allowed:
                raise ValidationError(_("Role-line Company must be within its role company scope."))

    def get_matrix_entry(self):
        self.ensure_one()
        return {
            "role_id": self.role_id.id,
            "role_code": self.role_id.code,
            "role_name": self.role_id.name,
            "module": self.module_name or (self.module_id and self.module_id.name) or "",
            "model": self.model_name or (self.model_id and self.model_id.model) or "",
            "group_xml_id": self.group_xml_id or "",
            "group_name": self.group_id.display_name or self.group_id.name,
            "access_level": self.access_level,
            "mandatory": self.is_mandatory,
            "applies_to_portal": self.applies_to_portal,
        }


class FleetOneSecurityRole(models.Model):
    _inherit = "fleetone.security.role"

    line_ids = fields.One2many(
        "fleetone.security.role.line",
        "role_id",
        string="Role Lines",
    )

    def sync_groups_from_lines(self, include_optional=True):
        """Preserved API: synchronize role Base Groups from explicit matrix lines."""
        self.env.user._fleetone_require_security_manager()
        for role in self:
            lines = role.line_ids.filtered("group_id")
            if not include_optional:
                lines = lines.filtered("is_mandatory")
            groups = lines.mapped("group_id")
            role.write({"group_ids": [(6, 0, groups.ids)]})
            role.message_post(
                body=_(
                    "Security groups synchronized from role lines. Lines: %s; groups applied: %s."
                ) % (len(role.line_ids), len(groups))
            )
        return True

    def get_matrix(self):
        entries = []
        for role in self:
            for line in role.line_ids:
                entries.append(line.get_matrix_entry())
        return entries

