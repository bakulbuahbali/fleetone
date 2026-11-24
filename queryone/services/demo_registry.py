from odoo import _, fields, models
from odoo.exceptions import AccessError, UserError, ValidationError


class QueryOneDemoRegistry(models.AbstractModel):
    """Owns provenance registration and safe scenario reset."""

    _name = "queryone.demo.registry"
    _description = "QueryOne Demo Provenance Registry Service"

    def _register_provenance(self, provenance, scenario_run, step, execution=None):
        if not provenance or not scenario_run or not step:
            return self.env["queryone.demo.record"]

        Demo = self.env["queryone.demo.record"]
        created = Demo.browse()
        for item in provenance:
            model_name = item.get("model_name")
            res_id = int(item.get("res_id") or 0)
            ownership = item.get("ownership_type", "created")
            external_key = item.get("external_key") or False

            if model_name not in self.env or res_id <= 0:
                raise ValidationError(_("Handler/ORM provenance contains an invalid model or record ID."))
            if ownership not in {"created", "reused", "updated"}:
                raise ValidationError(_("Invalid QueryOne provenance ownership type."))
            if (
                scenario_run.scenario_id.scenario_type == "demo"
                and scenario_run.scenario_id.allow_reset
                and ownership == "updated"
            ):
                raise ValidationError(
                    _(
                        "Resettable demo scenarios cannot register updated existing records because "
                        "QueryOne does not keep a reversible snapshot of their prior business values."
                    )
                )

            if external_key:
                existing = Demo.sudo().search(
                    [
                        ("scenario_id", "=", scenario_run.scenario_id.id),
                        ("model_name", "=", model_name),
                        ("external_key", "=", external_key),
                    ],
                    limit=1,
                )
                if existing:
                    if existing.res_id != res_id:
                        raise UserError(
                            _(
                                "Demo stable-key collision for %(model)s / %(key)s. "
                                "Reset or repair the scenario provenance before continuing."
                            )
                            % {"model": model_name, "key": external_key}
                        )
                    created |= existing
                    continue

            values = {
                "scenario_id": scenario_run.scenario_id.id,
                "scenario_run_id": scenario_run.id,
                "step_id": step.id,
                "execution_id": execution.id if execution else False,
                "model_name": model_name,
                "res_id": res_id,
                "external_key": external_key,
                "ownership_type": ownership,
                "created_at": fields.Datetime.now(),
                "created_by": scenario_run.user_id.id,
                "reset_state": "active",
                "note": item.get("note") or False,
            }
            created |= Demo._create_internal(values)
        return created

    def _attach_execution(self, scenario_run, step, execution):
        records = self.env["queryone.demo.record"].sudo().search(
            [
                ("scenario_run_id", "=", scenario_run.id),
                ("step_id", "=", step.id),
                ("execution_id", "=", False),
            ]
        )
        if records:
            records._write_internal({"execution_id": execution.id})

    def _reset_scenario(self, scenario):
        scenario.ensure_one()
        if not self.env.user.has_group("queryone.group_queryone_operator"):
            raise AccessError(_("QueryOne Operator access is required to reset scenario-owned data."))
        policy = self.env["queryone.policy.service"]
        if not policy._scenario_reset_allowed():
            raise UserError(_("Scenario reset is disabled by QueryOne safety settings for this environment."))
        if not scenario.allow_reset:
            raise UserError(_("Reset is disabled for this scenario."))

        records = self.env["queryone.demo.record"].sudo().search(
            [
                ("scenario_id", "=", scenario.id),
                ("ownership_type", "=", "created"),
                ("reset_state", "=", "active"),
            ],
            order="id desc",
        )
        reset_count = 0
        missing_count = 0
        with self.env.cr.savepoint():
            for provenance in records:
                if provenance.model_name not in self.env:
                    raise UserError(
                        _("Cannot reset %(model)s:%(id)s because the model is not installed.")
                        % {"model": provenance.model_name, "id": provenance.res_id}
                    )
                target = self.env[provenance.model_name].browse(provenance.res_id).exists()
                if not target:
                    provenance._write_internal(
                        {
                            "reset_state": "missing",
                            "reset_at": fields.Datetime.now(),
                            "reset_by": self.env.user.id,
                        }
                    )
                    missing_count += 1
                    continue

                # Normal ORM unlink: no sudo. The operator must genuinely have the
                # authority required by the target business model.
                target.unlink()
                provenance._write_internal(
                    {
                        "reset_state": "deleted",
                        "reset_at": fields.Datetime.now(),
                        "reset_by": self.env.user.id,
                    }
                )
                reset_count += 1
        return {"deleted": reset_count, "missing": missing_count}
