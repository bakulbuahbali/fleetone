# -*- coding: utf-8 -*-
"""Workshop quality-gate definitions and execution evidence."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError
from .common import require_workshop_manager, require_workshop_supervisor


class FleetOneWorkshopQAItem(models.Model):
    _name = "fleetone.workshop.qa.item"
    _description = "FleetOne Workshop QA Item"
    _order = "sequence, code, id"

    active = fields.Boolean(default=True)
    sequence = fields.Integer(default=10)
    code = fields.Char(required=True, index=True)
    name = fields.Char(required=True, translate=True)
    company_id = fields.Many2one("res.company", index=True, ondelete="cascade", help="Leave blank to make this checklist item available to all companies.")
    mandatory = fields.Boolean(default=True)
    allow_na = fields.Boolean(string="Allow N/A", default=False)
    instructions = fields.Text(translate=True)

    @api.constrains("code", "company_id")
    def _check_unique_code(self):
        for rec in self:
            domain = [("id", "!=", rec.id), ("code", "=ilike", rec.code.strip())]
            domain += [("company_id", "=", rec.company_id.id)] if rec.company_id else [("company_id", "=", False)]
            if self.search_count(domain):
                raise ValidationError(_("QA Item code must be unique within its company scope."))

    @api.model_create_multi
    def create(self, vals_list):
        require_workshop_manager(self.env)
        return super().create(vals_list)

    def write(self, vals):
        require_workshop_manager(self.env)
        return super().write(vals)

    def unlink(self):
        require_workshop_manager(self.env)
        if self.env["fleetone.workshop.qa.check"].search_count([("item_id", "in", self.ids)]):
            raise AccessError(_("QA Items referenced by Workshop evidence cannot be deleted. Archive them instead."))
        return super().unlink()


class FleetOneWorkshopQACheck(models.Model):
    _name = "fleetone.workshop.qa.check"
    _description = "FleetOne Workshop QA Check"
    _order = "item_id, id"

    workshop_order_id = fields.Many2one("fleetone.workshop.order", required=True, ondelete="cascade", index=True)
    item_id = fields.Many2one("fleetone.workshop.qa.item", required=True, ondelete="restrict")
    company_id = fields.Many2one(related="workshop_order_id.company_id", store=True, readonly=True, index=True)
    result = fields.Selection([("pending", "Pending"), ("pass", "Pass"), ("fail", "Fail"), ("na", "N/A")], default="pending", required=True, readonly=True, index=True)
    checked_by_id = fields.Many2one("res.users", readonly=True)
    checked_at = fields.Datetime(readonly=True)
    note = fields.Text()

    _order_item_unique = models.Constraint(
        "UNIQUE(workshop_order_id, item_id)",
        "A QA Item can appear only once on a Workshop Order.",
    )

    @api.model_create_multi
    def create(self, vals_list):
        if not self.env.context.get("_fleetone_workshop_qa_seed"):
            require_workshop_supervisor(self.env)
        return super().create(vals_list)

    def write(self, vals):
        if not self.env.context.get("_fleetone_workshop_qa_result"):
            require_workshop_supervisor(self.env)
            if "result" in vals or {"checked_by_id", "checked_at"}.intersection(vals):
                raise AccessError(_("Use QA result actions rather than editing audit fields directly."))
            if any(rec.workshop_order_id.state in ("done", "cancelled") for rec in self):
                raise AccessError(_("QA evidence on completed/cancelled Workshop Orders is locked."))
        return super().write(vals)

    def unlink(self):
        require_workshop_manager(self.env)
        if any(rec.workshop_order_id.state != "draft" for rec in self):
            raise AccessError(_("QA Checks may only be removed while the Workshop Order is Draft."))
        return super().unlink()

    def _set_result(self, result):
        require_workshop_supervisor(self.env)
        for rec in self:
            if rec.workshop_order_id.state not in ("qa", "in_progress"):
                raise UserError(_("QA can be recorded only while work is In Progress or in Quality Check."))
            if result == "na" and not rec.item_id.allow_na:
                raise UserError(_("This QA Item does not allow N/A."))
            rec.with_context(_fleetone_workshop_qa_result=True).write({"result": result, "checked_by_id": self.env.user.id, "checked_at": fields.Datetime.now()})
            rec.workshop_order_id._log_event("qa", _("QA %s: %s") % (rec.item_id.code, result.upper()))
        return True

    def action_pass(self):
        return self._set_result("pass")

    def action_fail(self):
        return self._set_result("fail")

    def action_na(self):
        return self._set_result("na")

    def action_reset_pending(self):
        require_workshop_supervisor(self.env)
        if any(rec.workshop_order_id.state in ("done", "cancelled") for rec in self):
            raise UserError(_("QA evidence on completed/cancelled Workshop Orders cannot be reset."))
        return self.with_context(_fleetone_workshop_qa_result=True).write({"result": "pending", "checked_by_id": False, "checked_at": False})

    def action_open_workshop_order(self):
        self.ensure_one()
        return {"type": "ir.actions.act_window", "res_model": "fleetone.workshop.order", "res_id": self.workshop_order_id.id, "view_mode": "form", "target": "current"}

