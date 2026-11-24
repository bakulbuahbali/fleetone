from odoo import _, api, fields, models
from odoo.exceptions import AccessError, UserError, ValidationError


class QueryOneScenario(models.Model):
    """Ordered, reviewable orchestration of approved QueryOne definitions."""

    _name = "queryone.scenario"
    _description = "QueryOne Scenario"
    _order = "name, id"
    _check_company_auto = True

    name = fields.Char(required=True)
    code = fields.Char(required=True, default="New", copy=False, index=True)
    active = fields.Boolean(default=True)
    description = fields.Text()
    scenario_type = fields.Selection(
        [
            ("demo", "Demo Data"),
            ("setup", "Technical Setup"),
            ("repair", "Controlled Data Repair"),
            ("migration", "Migration Support"),
        ],
        required=True,
        default="demo",
        index=True,
    )
    state = fields.Selection(
        [
            ("draft", "Draft"),
            ("validated", "Validated"),
            ("active", "Active"),
            ("disabled", "Disabled"),
        ],
        required=True,
        default="draft",
        index=True,
    )
    risk_level = fields.Selection(
        [
            ("low", "Low"),
            ("medium", "Medium"),
            ("high", "High"),
            ("critical", "Critical"),
        ],
        default="low",
        required=True,
        readonly=True,
        index=True,
    )
    step_ids = fields.One2many(
        "queryone.scenario.step",
        "scenario_id",
        string="Scenario Steps",
        copy=True,
    )
    allow_reset = fields.Boolean(default=True)
    rerun_policy = fields.Selection(
        [
            ("block", "Block if Already Successful"),
            ("skip", "Skip Existing / Handler Controlled"),
            ("update", "Update Existing / Handler Controlled"),
            ("recreate", "Reset then Recreate"),
        ],
        required=True,
        default="skip",
    )
    atomicity = fields.Selection(
        [
            ("step", "Atomic per Step"),
            ("scenario", "Atomic Whole Scenario"),
        ],
        required=True,
        default="step",
        help="Whole-scenario atomicity rolls back all business changes if a required step fails.",
    )
    company_id = fields.Many2one(
        "res.company",
        default=lambda self: self.env.company,
        index=True,
    )
    last_run_id = fields.Many2one("queryone.scenario.run", readonly=True, copy=False, ondelete="set null")
    run_count = fields.Integer(compute="_compute_counts")
    demo_record_count = fields.Integer(compute="_compute_counts")
    active_demo_record_count = fields.Integer(compute="_compute_counts")
    documentation = fields.Text(
        help=(
            "Document purpose, prerequisites, affected models, volume, rerun behavior, "
            "reset behavior, and expected output."
        ),
    )

    run_ids = fields.One2many("queryone.scenario.run", "scenario_id", string="Runs")
    demo_record_ids = fields.One2many("queryone.demo.record", "scenario_id", string="Demo Records")

    _code_unique = models.Constraint(
        "UNIQUE(code)",
        "The QueryOne scenario code must be unique.",
    )

    @api.model_create_multi
    def create(self, vals_list):
        sequence = self.env["ir.sequence"]
        for vals in vals_list:
            if not vals.get("code") or vals.get("code") == "New":
                vals["code"] = sequence.next_by_code("queryone.scenario") or "New"
        return super().create(vals_list)

    def _compute_counts(self):
        Run = self.env["queryone.scenario.run"]
        Demo = self.env["queryone.demo.record"]
        for record in self:
            record.run_count = Run.search_count([("scenario_id", "=", record.id)])
            record.demo_record_count = Demo.search_count([("scenario_id", "=", record.id)])
            record.active_demo_record_count = Demo.search_count(
                [("scenario_id", "=", record.id), ("reset_state", "=", "active"), ("ownership_type", "=", "created")]
            )

    def write(self, vals):
        if self.env.context.get("queryone_scenario_runtime_update"):
            return super().write(vals)
        material = {
            "description",
            "scenario_type",
            "step_ids",
            "allow_reset",
            "rerun_policy",
            "atomicity",
            "company_id",
            "documentation",
        }
        if material.intersection(vals) and "state" not in vals:
            vals = dict(vals, state="draft")
        return super().write(vals)

    def action_validate(self):
        self.ensure_one()
        self._check_manager()
        if not self.step_ids:
            raise ValidationError(_("A scenario must contain at least one step."))

        risk_rank = {"low": 1, "medium": 2, "high": 3, "critical": 4}
        highest = "low"
        for step in self.step_ids.filtered("active"):
            if step.query_id.state != "approved":
                raise ValidationError(
                    _("Scenario step '%(step)s' uses a query that is not approved.") % {"step": step.name}
                )
            if (
                self.rerun_policy in {"skip", "update"}
                and step.query_id.execution_mode == "orm"
                and step.query_id.operation_type == "create"
            ):
                raise ValidationError(
                    _(
                        "Scenario rerun policy Skip/Update requires a registered handler for create "
                        "operations so the bridge addon can implement a real stable-key/idempotency "
                        "contract. Use Block/Recreate or a registered handler."
                    )
                )

            if self.scenario_type == "demo" and self.allow_reset:
                non_resettable_write = (
                    step.query_id.execution_mode == "sql"
                    and step.query_id.operation_type in {"insert", "update", "delete"}
                ) or (
                    step.query_id.execution_mode == "orm"
                    and step.query_id.operation_type in {"write", "unlink"}
                )
                if non_resettable_write:
                    raise ValidationError(
                        _(
                            "Resettable demo scenarios cannot contain raw SQL writes or generic ORM "
                            "Write/Delete steps because QueryOne cannot safely reconstruct prior business "
                            "data. Use ORM Create, a reset-safe registered handler, or disable reset for a "
                            "reviewed technical scenario."
                        )
                    )
                if (
                    step.query_id.execution_mode == "handler"
                    and not self.env["queryone.handler.registry"]._is_reset_safe(step.query_id.handler_code)
                ):
                    raise ValidationError(
                        _(
                            "Registered handler '%s' is not declared reset-safe. A resettable demo "
                            "scenario requires bridge code to declare reset_safe=True and return provenance "
                            "that does not mutate unrecoverable existing data."
                        )
                        % step.query_id.handler_code
                    )

            self.env["queryone.validator"]._validate_definition(step.query_id)
            if risk_rank[step.query_id.risk_level] > risk_rank[highest]:
                highest = step.query_id.risk_level

        if highest == "critical":
            raise ValidationError(_("A scenario cannot include a critical QueryOne definition."))
        self.write({"state": "validated", "risk_level": highest})
        return True

    def action_activate(self):
        self.ensure_one()
        self._check_manager()
        if self.state != "validated":
            raise UserError(_("Validate the scenario before activation."))
        if self.risk_level == "high" and not self.env.user.has_group("queryone.group_queryone_admin"):
            raise AccessError(_("High-risk scenarios require QueryOne Administrator activation."))
        self.write({"state": "active"})
        return True

    def action_reopen_draft(self):
        self.ensure_one()
        self._check_manager()
        self.write({"state": "draft"})
        return True

    def action_disable(self):
        self.ensure_one()
        self._check_manager()
        self.write({"state": "disabled"})
        return True

    def action_run(self):
        self.ensure_one()
        self._check_operator()
        if self.state != "active":
            raise UserError(_("Only active scenarios can be run."))
        return {
            "type": "ir.actions.act_window",
            "name": _("Run Scenario"),
            "res_model": "queryone.scenario.run.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {"default_scenario_id": self.id},
        }

    def action_reset_demo(self):
        self.ensure_one()
        self._check_operator()
        if not self.env["queryone.policy.service"]._scenario_reset_allowed():
            raise UserError(_("Scenario reset is disabled by QueryOne safety settings for this environment."))
        if not self.allow_reset:
            raise UserError(_("Reset is disabled for this scenario."))
        return {
            "type": "ir.actions.act_window",
            "name": _("Reset Scenario Demo Data"),
            "res_model": "queryone.scenario.reset.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {"default_scenario_id": self.id},
        }

    def action_open_runs(self):
        self.ensure_one()
        action = self.env["ir.actions.actions"]._for_xml_id("queryone.action_queryone_scenario_run")
        action["domain"] = [("scenario_id", "=", self.id)]
        return action

    def action_open_demo_records(self):
        self.ensure_one()
        action = self.env["ir.actions.actions"]._for_xml_id("queryone.action_queryone_demo_record")
        action["domain"] = [("scenario_id", "=", self.id)]
        return action

    def _check_operator(self):
        if not self.env.user.has_group("queryone.group_queryone_operator"):
            raise AccessError(_("QueryOne Operator access is required."))

    def _check_manager(self):
        if not self.env.user.has_group("queryone.group_queryone_manager"):
            raise AccessError(_("QueryOne Manager access is required."))

    def _queryone_step_definition_changed(self):
        """A step change invalidates prior scenario validation/activation."""
        for record in self:
            if record.exists() and record.state in {"validated", "active"}:
                super(QueryOneScenario, record).write({"state": "draft"})
        return True

    def _set_last_run(self, run):
        self.sudo().with_context(queryone_scenario_runtime_update=True).write({"last_run_id": run.id})
