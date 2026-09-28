

# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class FleetOneDemoResetRebuildWizard(models.TransientModel):
    _name = "fleetone.demo.reset.rebuild.wizard"
    _description = "Confirm FleetOne Demo Reset / Rebuild"

    dataset_id = fields.Many2one("fleetone.demo.dataset", required=True, readonly=True)
    operation_type = fields.Selection(
        [("reset", "Reset"), ("rebuild", "Rebuild")],
        required=True,
        default="rebuild",
        readonly=True,
    )
    preview_id = fields.Many2one(
        "fleetone.demo.reset.preview.wizard", readonly=True
    )
    preview_fingerprint = fields.Char(
        related="preview_id.fingerprint", readonly=True
    )
    blocked_count = fields.Integer(related="preview_id.blocked_count", readonly=True)
    retained_count = fields.Integer(related="preview_id.retained_count", readonly=True)
    reference_count = fields.Integer(related="preview_id.reference_count", readonly=True)
    owned_count = fields.Integer(related="preview_id.owned_count", readonly=True)
    side_effect_count = fields.Integer(
        related="preview_id.side_effect_count", readonly=True
    )
    required_confirmation = fields.Char(compute="_compute_required_confirmation")
    confirmation_text = fields.Char(
        help="Type the exact confirmation phrase shown above."
    )

    @api.model
    def default_get(self, field_list):
        """Compatibility fallback; always materialize preview in Dataset scope."""
        values = super().default_get(field_list)
        dataset_id = values.get("dataset_id") or self.env.context.get("default_dataset_id")
        operation = (
            values.get("operation_type")
            or self.env.context.get("default_operation_type")
            or "rebuild"
        )
        preview_id = values.get("preview_id") or self.env.context.get("default_preview_id")
        if dataset_id and not preview_id:
            dataset = self.env["fleetone.demo.dataset"].browse(dataset_id).exists()
            if dataset:
                scope = self.env["fleetone.demo.company.scope"].activate_for_dataset(dataset)
                dataset = dataset.with_env(scope.env)
                preview = scope.env["fleetone.demo.reset.preview.wizard"].build_preview(
                    dataset, operation
                )
                values["preview_id"] = preview.id
        return values

    @api.depends("dataset_id", "operation_type", "preview_id.fingerprint")
    def _compute_required_confirmation(self):
        service = self.env["fleetone.demo.reset.service"]
        for wizard in self:
            if wizard.dataset_id and wizard.preview_id.fingerprint:
                wizard.required_confirmation = service.expected_confirmation(
                    wizard.dataset_id,
                    wizard.operation_type,
                    wizard.preview_id.fingerprint,
                )
            else:
                wizard.required_confirmation = False

    def action_refresh_preview(self):
        self.ensure_one()
        scope_service = self.env["fleetone.demo.company.scope"]
        scope = scope_service.activate_for_dataset(self.dataset_id)
        wizard = self.with_env(scope.env)
        dataset = wizard.dataset_id
        preview = scope.env["fleetone.demo.reset.preview.wizard"].build_preview(
            dataset, wizard.operation_type
        )
        wizard.preview_id = preview
        return {
            "type": "ir.actions.act_window",
            "name": _("Confirm FleetOne Demo %s") % wizard.operation_type.title(),
            "res_model": self._name,
            "res_id": wizard.id,
            "view_mode": "form",
            "target": "new",
            "context": scope_service.action_context_for_dataset(dataset),
        }

    def action_confirm(self):
        self.ensure_one()
        if not self.preview_id:
            raise ValidationError(_("Generate a fresh preview first."))
        dataset = self.dataset_id
        if self.operation_type == "reset":
            self.env["fleetone.demo.reset.service"].reset_dataset(
                dataset,
                self.preview_id.fingerprint,
                self.confirmation_text,
            )
        else:
            self.env["fleetone.demo.rebuild.service"].rebuild_dataset(
                dataset,
                self.preview_id.fingerprint,
                self.confirmation_text,
            )
        action_context = self.env["fleetone.demo.company.scope"].action_context_for_dataset(dataset)
        return {
            "type": "ir.actions.act_window",
            "name": _("FleetOne Demo Dataset"),
            "res_model": "fleetone.demo.dataset",
            "res_id": dataset.id,
            "view_mode": "form",
            "target": "current",
            "context": action_context,
        }


