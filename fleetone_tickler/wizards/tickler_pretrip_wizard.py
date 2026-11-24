
# -*- coding: utf-8 -*-
"""Fast failed-finding capture inspired by FleetWise pre-trip workflow."""

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError

from ..models.common import require_tickler_user


class FleetOneTicklerPretripWizard(models.TransientModel):
    _name = "fleetone.tickler.pretrip.wizard"
    _description = "Report FleetOne Inspection Finding"

    company_id = fields.Many2one("res.company", required=True, default=lambda self: self.env.company)
    vehicle_id = fields.Many2one("fleet.vehicle", required=True, check_company=True)
    repair_code_id = fields.Many2one("fleetone.pm.repair.code", required=True, domain="[('active', '=', True)]")
    category_id = fields.Many2one("fleetone.vehicle.tickler.category", domain="[('active', '=', True)]")
    name = fields.Char(string="Finding / Work Needed", required=True)
    description = fields.Text()
    due_date = fields.Date()
    severity = fields.Selection(
        [("low", "Low"), ("medium", "Medium"), ("high", "High"), ("critical", "Critical")],
        default="medium",
        required=True,
    )
    responsible_id = fields.Many2one("res.users", default=lambda self: self.env.user, required=True)
    open_immediately = fields.Boolean(default=True)

    @api.constrains("company_id", "vehicle_id", "repair_code_id", "category_id")
    def _check_scope(self):
        for record in self:
            if record.vehicle_id and record.vehicle_id.company_id != record.company_id:
                raise ValidationError(_("Unit and finding must belong to the same company."))
            for linked, label in ((record.repair_code_id, _("Repair Code")), (record.category_id, _("Category"))):
                if linked and linked.company_id and linked.company_id != record.company_id:
                    raise ValidationError(_("%s must be shared or belong to the finding company.") % label)

    def action_create_tickler(self):
        self.ensure_one()
        require_tickler_user(self.env)
        params = self.env["ir.config_parameter"].sudo()
        lead_days = int(params.get_param("fleetone_tickler.default_lead_days", 0) or 0)
        escalation_days = int(params.get_param("fleetone_tickler.default_escalation_days", 0) or 0)
        tickler = self.env["fleetone.vehicle.tickler"].create(
            {
                "company_id": self.company_id.id,
                "vehicle_id": self.vehicle_id.id,
                "repair_code_id": self.repair_code_id.id,
                "category_id": self.category_id.id,
                "name": self.name,
                "description": self.description,
                "due_date": self.due_date,
                "severity": self.severity,
                "responsible_id": self.responsible_id.id,
                "tickler_type": "pretrip",
                "lead_days": lead_days,
                "escalation_days": escalation_days,
            }
        )
        if self.open_immediately:
            tickler.action_open()
        return {
            "type": "ir.actions.act_window",
            "res_model": tickler._name,
            "res_id": tickler.id,
            "view_mode": "form",
            "target": "current",
        }



