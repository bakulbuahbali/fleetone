# -*- coding: utf-8 -*-
"""Complete Tool Inventory #30's deferred relations in their named owner #31.

This extension intentionally does not redefine serialized Tool lifecycle. It only
adds Tool Assignment/Kit relations and makes #30's compatibility hooks line-aware
for multi-tool custody documents.
"""
from odoo import api, fields, models, _


class FleetOneToolInventory(models.Model):
    _inherit = "fleetone.tool.inventory"

    current_assignment_id = fields.Many2one(
        "fleetone.tool.assignment",
        string="Current Tool Assignment",
        compute="_compute_fleetone_tool_assignment_relations",
        search="_search_current_assignment_id",
    )
    assignment_history_ids = fields.Many2many(
        "fleetone.tool.assignment", "fo_tool_inv_hist_rel", "tool_id", "assignment_id",
        string="Tool Assignment History",
        compute="_compute_fleetone_tool_assignment_relations",
    )
    preferred_tool_kit_id = fields.Many2one(
        "fleetone.tool.kit",
        string="Preferred Tool Kit",
        ondelete="set null",
        domain="[('company_id', '=', company_id), ('state', '=', 'active'), ('active', '=', True)]",
        tracking=True,
    )

    def _assignment_domain(self):
        """Use custody lines so #30 statistics stay correct for unlimited tools."""
        self.ensure_one()
        if "fleetone.tool.assignment" not in self.env:
            return []
        return [("line_ids.tool_inventory_id", "=", self.id)]

    def _get_open_assignments(self):
        """Return only assignments where this exact serialized line is still issued.

        Header state alone is insufficient because FleetWise allows unlimited tools
        and FleetOne supports partial returns. This owner-side completion keeps #30
        state snapshots accurate without changing #30 source.
        """
        self.ensure_one()
        if "fleetone.tool.assignment" not in self.env:
            return self.env["fleetone.tool.inventory"].browse()
        Assignment = self.env["fleetone.tool.assignment"]
        return Assignment.search([
            ("state", "=", "issued"),
            ("line_ids.tool_inventory_id", "=", self.id),
            ("line_ids.state", "=", "issued"),
        ], order="issue_datetime desc, id desc")

    def _compute_fleetone_tool_assignment_relations(self):
        Assignment = self.env["fleetone.tool.assignment"]
        for tool in self:
            history = Assignment.search([("line_ids.tool_inventory_id", "=", tool.id)], order="planned_issue_datetime desc, id desc")
            tool.assignment_history_ids = history
            current = history.filtered(lambda assignment: assignment.state == "issued" and assignment.line_ids.filtered(lambda line: line.tool_inventory_id == tool and line.state == "issued"))[:1]
            tool.current_assignment_id = current

    @api.model
    def _search_current_assignment_id(self, operator, value):
        Assignment = self.env["fleetone.tool.assignment"]
        assignments = Assignment.search([("state", "=", "issued"), ("id", operator, value)])
        tool_ids = assignments.mapped("line_ids").filtered(lambda line: line.state == "issued").mapped("tool_inventory_id").ids
        return [("id", "in", tool_ids)]

    def action_open_current_assignment(self):
        self.ensure_one()
        if not self.current_assignment_id:
            return False
        return {
            "type": "ir.actions.act_window", "name": _("Current Tool Assignment"),
            "res_model": "fleetone.tool.assignment", "res_id": self.current_assignment_id.id,
            "view_mode": "form", "target": "current",
        }

    def action_open_assignment_history(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window", "name": _("Tool Assignment History"),
            "res_model": "fleetone.tool.assignment", "view_mode": "list,form,kanban,calendar,pivot,graph",
            "domain": [("line_ids.tool_inventory_id", "=", self.id)],
            "context": self._prepare_assignment_default_vals(),
        }

    def action_quick_issue_tool(self):
        self.ensure_one()
        if not self.can_be_assigned or self.state != "available":
            from odoo.exceptions import UserError
            raise UserError(_("Only an Available, assignment-ready Tool can be Quick Issued."))
        return {
            "type": "ir.actions.act_window", "name": _("Quick Issue Tool"),
            "res_model": "fleetone.tool.quick.issue.wizard", "view_mode": "form", "target": "new",
            "context": {"default_company_id": self.company_id.id, "default_tool_ids": [(6, 0, [self.id])]},
        }
