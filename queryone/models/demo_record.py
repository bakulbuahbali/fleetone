from odoo import _, api, fields, models
from odoo.exceptions import AccessError


class QueryOneDemoRecord(models.Model):
    """Provenance registry proving which business records QueryOne owns."""

    _name = "queryone.demo.record"
    _description = "QueryOne Demo Record Provenance"
    _order = "id desc"

    scenario_id = fields.Many2one("queryone.scenario", required=True, ondelete="restrict", index=True)
    scenario_run_id = fields.Many2one("queryone.scenario.run", required=True, ondelete="restrict", index=True)
    step_id = fields.Many2one("queryone.scenario.step", ondelete="set null", index=True)
    execution_id = fields.Many2one("queryone.query.execution", ondelete="set null", index=True)
    model_name = fields.Char(required=True, index=True)
    res_id = fields.Integer(required=True, index=True)
    external_key = fields.Char(index=True)
    ownership_type = fields.Selection(
        [
            ("created", "Created by Scenario"),
            ("reused", "Existing Record Reused"),
            ("updated", "Existing Record Updated"),
        ],
        required=True,
        default="created",
        index=True,
    )
    created_at = fields.Datetime(required=True, default=fields.Datetime.now, readonly=True)
    created_by = fields.Many2one("res.users", required=True, ondelete="restrict", readonly=True)
    reset_state = fields.Selection(
        [
            ("active", "Active"),
            ("deleted", "Deleted by Reset"),
            ("missing", "Already Missing"),
            ("skipped", "Skipped"),
        ],
        required=True,
        default="active",
        index=True,
    )
    reset_at = fields.Datetime(readonly=True)
    reset_by = fields.Many2one("res.users", readonly=True, ondelete="set null")
    note = fields.Text(readonly=True)

    _scenario_external_unique = models.Constraint(
        "UNIQUE(scenario_id, model_name, external_key)",
        "Demo stable keys must be unique per scenario and model.",
    )

    @api.model_create_multi
    def create(self, vals_list):
        if not self.env.context.get("queryone_internal_provenance"):
            raise AccessError(_("Demo provenance can only be created by QueryOne runtime services."))
        return super().create(vals_list)

    def write(self, vals):
        if not self.env.context.get("queryone_internal_provenance"):
            raise AccessError(_("Demo provenance is managed by QueryOne runtime services."))
        return super().write(vals)

    def unlink(self):
        raise AccessError(_("Demo provenance records cannot be manually deleted."))

    @api.model
    def _create_internal(self, values):
        return self.sudo().with_context(queryone_internal_provenance=True).create(values)

    def _write_internal(self, values):
        return self.sudo().with_context(queryone_internal_provenance=True).write(values)

    def action_open_business_record(self):
        self.ensure_one()
        if self.model_name not in self.env:
            return False
        record = self.env[self.model_name].browse(self.res_id).exists()
        if not record:
            return False
        return {
            "type": "ir.actions.act_window",
            "res_model": self.model_name,
            "res_id": record.id,
            "view_mode": "form",
            "target": "current",
        }
