"""Immutable approved reminder catalogue; upgrades update definitions by stable code."""

import json
from odoo import api, fields, models, _
from odoo.exceptions import AccessError
from odoo.tools import file_open
from .common import internal_context, is_internal, require_manager


class ReminderCatalogue(models.Model):
    _name = "fleetone.alertone.catalogue"
    _description = "FleetOne Reminder Catalogue"
    _order = "code"
    name = fields.Char(required=True, readonly=True)
    code = fields.Char(required=True, readonly=True, index=True)
    category = fields.Char(readonly=True, index=True)
    source_model = fields.Char(readonly=True, index=True)
    priority = fields.Selection(
        [("P1", "Priority 1"), ("P2", "Priority 2")], readonly=True
    )
    profile = fields.Char(readonly=True)
    owner_role = fields.Char(readonly=True)
    trigger_note = fields.Text(readonly=True)
    resolution_note = fields.Text(readonly=True)
    approved_fields = fields.Text(readonly=True)
    spec_json = fields.Text(readonly=True)
    adapter_kind = fields.Char(readonly=True, index=True)
    requires_selector = fields.Boolean(readonly=True)
    source_gap = fields.Boolean(readonly=True, index=True)
    binding_ids = fields.One2many(
        "fleetone.alertone.binding", "catalogue_id", readonly=True
    )
    binding_count = fields.Integer(compute="_compute_binding_count")
    _code_unique = models.Constraint(
        "UNIQUE(code)", "Reminder catalogue code must be unique."
    )

    def _compute_binding_count(self):
        for record in self:
            record.binding_count = self.env["fleetone.alertone.binding"].search_count(
                [("catalogue_id", "=", record.id)]
            )

    @api.model_create_multi
    def create(self, vals_list):
        if not is_internal(self.env):
            raise AccessError(
                _("Catalogue definitions are installed from reviewed source files.")
            )
        return super().create(vals_list)

    def write(self, vals):
        if not is_internal(self.env):
            raise AccessError(
                _(
                    "Change company configuration on Bindings, not the approved catalogue."
                )
            )
        return super().write(vals)

    def unlink(self):
        raise AccessError(
            _("The reminder catalogue is retained for coverage traceability.")
        )

    @api.model
    def _install_catalogue(self):
        with file_open(
            "fleetone_alertone_bridge/data/reminder_catalogue.json",
            mode="r",
            filter_ext=(".json",),
        ) as stream:
            definitions = json.load(stream)
        Target = self.sudo().with_context(**internal_context())
        for definition in definitions:
            values = {k: v for k, v in definition.items() if k != "spec"}
            spec = definition["spec"]
            values.update(
                spec_json=json.dumps(spec, ensure_ascii=False),
                adapter_kind=spec["kind"],
                requires_selector=bool(spec.get("selector_required")),
                source_gap=spec["kind"] == "source_gap",
            )
            record = Target.search([("code", "=", definition["code"])], limit=1)
            if record:
                record.write(values)
            else:
                Target.create(values)
        return True

    def action_prepare_binding(self):
        self.ensure_one()
        require_manager(self.env)
        return {
            "type": "ir.actions.act_window",
            "res_model": "fleetone.alertone.setup",
            "view_mode": "form",
            "target": "new",
            "context": {"default_catalogue_ids": [(6, 0, self.ids)]},
        }

    def action_view_bindings(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "res_model": "fleetone.alertone.binding",
            "view_mode": "list,form",
            "domain": [("catalogue_id", "=", self.id)],
        }
