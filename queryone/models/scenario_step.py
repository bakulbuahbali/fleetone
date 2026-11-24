from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class QueryOneScenarioStep(models.Model):
    """One deterministic unit inside a QueryOne scenario."""

    _name = "queryone.scenario.step"
    _description = "QueryOne Scenario Step"
    _order = "scenario_id, sequence, id"
    _check_company_auto = True

    scenario_id = fields.Many2one(
        "queryone.scenario",
        required=True,
        ondelete="cascade",
        index=True,
        check_company=True,
    )
    sequence = fields.Integer(default=10)
    name = fields.Char(required=True)
    query_id = fields.Many2one(
        "queryone.query",
        required=True,
        ondelete="restrict",
        index=True,
        check_company=True,
    )
    active = fields.Boolean(default=True)
    required = fields.Boolean(default=True)
    stop_on_error = fields.Boolean(default=True)

    condition_type = fields.Selection(
        [
            ("none", "Always Run"),
            ("parameter_equals", "Scenario Parameter Equals"),
            ("parameter_not_equals", "Scenario Parameter Does Not Equal"),
        ],
        required=True,
        default="none",
    )
    condition_parameter_name = fields.Char()
    condition_value_text = fields.Char()
    rollback_strategy = fields.Selection(
        [
            ("registry", "Use Demo Provenance Registry"),
            ("none", "No Automatic Reset Ownership"),
        ],
        required=True,
        default="registry",
    )
    note = fields.Text()

    company_id = fields.Many2one(related="scenario_id.company_id", store=True, readonly=True)
    query_state = fields.Selection(related="query_id.state", store=True, readonly=True)
    query_risk_level = fields.Selection(related="query_id.risk_level", store=True, readonly=True)

    @api.constrains("condition_type", "condition_parameter_name")
    def _check_condition(self):
        for record in self:
            if record.condition_type != "none" and not record.condition_parameter_name:
                raise ValidationError(_("Conditional scenario steps require a scenario parameter name."))

    def action_open_query(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "res_model": "queryone.query",
            "res_id": self.query_id.id,
            "view_mode": "form",
            "target": "current",
        }

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        records.mapped("scenario_id")._queryone_step_definition_changed()
        return records

    def write(self, vals):
        # Invalidate both the old and new scenario if a step is moved.
        scenarios_before = self.mapped("scenario_id")
        result = super().write(vals)
        (scenarios_before | self.mapped("scenario_id"))._queryone_step_definition_changed()
        return result

    def unlink(self):
        scenarios = self.mapped("scenario_id")
        result = super().unlink()
        scenarios._queryone_step_definition_changed()
        return result
