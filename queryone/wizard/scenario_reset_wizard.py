from odoo import _, api, fields, models
from odoo.exceptions import UserError


class QueryOneScenarioResetWizard(models.TransientModel):
    _name = "queryone.scenario.reset.wizard"
    _description = "QueryOne Scenario Reset Wizard"

    scenario_id = fields.Many2one("queryone.scenario", required=True, readonly=True)
    database_name = fields.Char(default=lambda self: self.env.cr.dbname, readonly=True)
    environment_type = fields.Char(
        default=lambda self: self.env["queryone.policy.service"]._environment(),
        readonly=True,
    )
    owned_record_count = fields.Integer(compute="_compute_owned_record_count", readonly=True)
    confirmation_text = fields.Char(string="Type RESET to Confirm")

    @api.depends("scenario_id")
    def _compute_owned_record_count(self):
        Demo = self.env["queryone.demo.record"].sudo()
        for record in self:
            record.owned_record_count = Demo.search_count(
                [
                    ("scenario_id", "=", record.scenario_id.id),
                    ("ownership_type", "=", "created"),
                    ("reset_state", "=", "active"),
                ]
            ) if record.scenario_id else 0

    def action_reset(self):
        self.ensure_one()
        if (self.confirmation_text or "").strip().upper() != "RESET":
            raise UserError(_("Type RESET exactly to confirm deletion of scenario-owned demo records."))
        result = self.env["queryone.scenario.runner"]._reset_scenario(self.scenario_id)
        action = {
            "type": "ir.actions.act_window",
            "res_model": "queryone.scenario",
            "res_id": self.scenario_id.id,
            "view_mode": "form",
            "target": "current",
            "context": {
                **dict(self.env.context),
                "queryone_reset_deleted": result.get("deleted", 0),
                "queryone_reset_missing": result.get("missing", 0),
            },
        }
        return action
