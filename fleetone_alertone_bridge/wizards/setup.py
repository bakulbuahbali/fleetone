"""Prepare company bindings without silently enabling notifications or changing owner data."""

import json
from odoo import fields, models, _
from odoo.exceptions import AccessError, ValidationError
from ..models.common import require_manager, internal_context

PROFILE_DEFAULTS = {
    "LEGAL": (30, 7, 24),
    "WARRANTY": (30, 7, 24),
    "FINANCE": (7, 2, 24),
    "OIL": (30, 7, 24),
    "PM": (14, 3, 24),
    "INSPECTION": (1, 0, 24),
    "TRIP": (0, 0, 0.5),
    "WORKSHOP": (0, 0, 24),
    "STALE": (0, 0, 48),
    "SYSTEM": (0, 0, 2),
    "TRACKER": (0, 0, 1),
    "FOLLOWUP": (3, 1, 24),
    "REVIEW": (7, 1, 24),
    "RETURN": (1, 0, 24),
    "RECALL": (7, 1, 24),
    "STOCK": (0, 0, 24),
    "PURCHASE": (1, 0, 24),
    "QUALITY": (0, 0, 24),
    "EXCEPTION": (0, 0, 24),
}


class CompanySetup(models.TransientModel):
    _name = "fleetone.alertone.setup"
    _description = "Prepare FleetOne AlertOne Company Bindings"
    company_id = fields.Many2one(
        "res.company", required=True, default=lambda s: s.env.company
    )
    evaluator_id = fields.Many2one(
        "res.users", required=True, default=lambda s: s.env.user
    )
    assigned_user_id = fields.Many2one(
        "res.users", required=True, default=lambda s: s.env.user
    )
    recipient_group_ids = fields.Many2many(
        "alertone.recipient.group", "fo_ab_setup_group_rel", "wizard_id", "group_id"
    )
    catalogue_ids = fields.Many2many(
        "fleetone.alertone.catalogue",
        "fo_ab_setup_catalog_rel",
        "wizard_id",
        "catalogue_id",
        default=lambda s: s.env["fleetone.alertone.catalogue"].search([]),
    )
    timezone = fields.Char(required=True, default="Asia/Makassar")
    external_reminder_reviewed = fields.Boolean(
        string="Legacy/native reminder overlap has been reviewed"
    )
    overlap_note = fields.Text(
        help="Document which old reminders remain active or were disabled; setup never disables them automatically."
    )

    def action_prepare(self):
        self.ensure_one()
        require_manager(self.env)
        if self.company_id not in self.env.companies and not self.env.su:
            raise AccessError(_("Choose an active company allowed to your login."))
        if not self.catalogue_ids:
            raise ValidationError(_("Select reminder catalogue entries."))
        Binding = self.env["fleetone.alertone.binding"]
        created = Binding.browse()
        for catalogue in self.catalogue_ids:
            existing = Binding.search(
                [
                    ("catalogue_id", "=", catalogue.id),
                    ("company_id", "=", self.company_id.id),
                ],
                limit=1,
            )
            if existing:
                created |= existing
                continue
            lead, soon, sla = PROFILE_DEFAULTS.get(catalogue.profile, (7, 1, 24))
            spec = json.loads(catalogue.spec_json)
            created |= Binding.create(
                {
                    "name": catalogue.name,
                    "catalogue_id": catalogue.id,
                    "company_id": self.company_id.id,
                    "evaluator_id": self.evaluator_id.id,
                    "assigned_user_id": self.assigned_user_id.id,
                    "recipient_group_ids": [(6, 0, self.recipient_group_ids.ids)],
                    "timezone": self.timezone,
                    "evaluation_minutes": (
                        1
                        if catalogue.code
                        in ("FO-RMD-117", "FO-RMD-118", "FO-RMD-119", "FO-RMD-120")
                        else 5 if catalogue.profile == "TRIP" else 15
                    ),
                    "lead_days": lead,
                    "soon_days": soon,
                    "sla_hours": spec.get("default_sla", sla),
                    "external_reminder_reviewed": self.external_reminder_reviewed,
                    "overlap_note": self.overlap_note,
                }
            )
        return {
            "type": "ir.actions.act_window",
            "name": _("Prepared Company Bindings"),
            "res_model": Binding._name,
            "view_mode": "list,form",
            "domain": [("id", "in", created.ids)],
        }
