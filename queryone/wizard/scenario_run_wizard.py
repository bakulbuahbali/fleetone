import json

from odoo import _, fields, models
from odoo.exceptions import UserError, ValidationError


class QueryOneScenarioRunWizard(models.TransientModel):
    _name = "queryone.scenario.run.wizard"
    _description = "QueryOne Scenario Run Wizard"

    scenario_id = fields.Many2one("queryone.scenario", required=True, readonly=True)
    environment_type = fields.Char(
        default=lambda self: self.env["queryone.policy.service"]._environment(),
        readonly=True,
    )
    database_name = fields.Char(default=lambda self: self.env.cr.dbname, readonly=True)
    parameter_json = fields.Text(
        string="Scenario Runtime Parameters (JSON)",
        default="{}",
        help="A JSON object. Each step receives only the parameters defined by its QueryOne definition.",
    )
    acknowledged = fields.Boolean(string="I reviewed the scenario, environment, and target database")
    confirmation_text = fields.Char(string="Type RUN to Confirm")

    def action_run(self):
        self.ensure_one()
        if not self.acknowledged:
            raise UserError(_("Review and acknowledge the scenario before running it."))
        if (self.confirmation_text or "").strip().upper() != "RUN":
            raise UserError(_("Type RUN exactly to start the scenario."))
        try:
            parameters = json.loads(self.parameter_json or "{}")
        except ValueError as exc:
            raise ValidationError(_("Scenario Runtime Parameters must be valid JSON.")) from exc
        if not isinstance(parameters, dict):
            raise ValidationError(_("Scenario Runtime Parameters must be a JSON object."))

        run = self.env["queryone.scenario.runner"]._run_scenario(self.scenario_id, parameters)
        return {
            "type": "ir.actions.act_window",
            "res_model": "queryone.scenario.run",
            "res_id": run.id,
            "view_mode": "form",
            "target": "current",
        }
