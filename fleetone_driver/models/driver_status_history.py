

# -*- coding: utf-8 -*-

from odoo import _, api, fields, models
from odoo.exceptions import AccessError


class FleetOneDriverStatusHistory(models.Model):
    """Immutable evidence for Driver lifecycle changes."""

    _name = "fleetone.driver.status.history"
    _description = "FleetOne Driver Status History"
    _order = "change_datetime desc, id desc"
    _rec_name = "driver_id"

    driver_id = fields.Many2one(
        "fleetone.driver",
        required=True,
        index=True,
        ondelete="restrict",
    )
    company_id = fields.Many2one(
        "res.company",
        related="driver_id.company_id",
        store=True,
        index=True,
        readonly=True,
    )
    previous_state = fields.Selection(
        [
            ("draft", "Draft"),
            ("active", "Active"),
            ("on_leave", "On Leave"),
            ("suspended", "Suspended"),
            ("terminated", "Terminated"),
        ],
        string="From Status",
        required=True,
        readonly=True,
    )
    to_state = fields.Selection(
        [
            ("draft", "Draft"),
            ("active", "Active"),
            ("on_leave", "On Leave"),
            ("suspended", "Suspended"),
            ("terminated", "Terminated"),
        ],
        string="To Status",
        required=True,
        readonly=True,
    )
    effective_date = fields.Date(required=True, readonly=True, index=True)
    change_datetime = fields.Datetime(
        default=fields.Datetime.now,
        required=True,
        readonly=True,
        index=True,
    )
    changed_by_id = fields.Many2one(
        "res.users",
        required=True,
        readonly=True,
    )
    reason = fields.Text(readonly=True)

    @api.model_create_multi
    def create(self, vals_list):
        if not self.env.su:
            raise AccessError(
                _("Driver lifecycle history can only be created by the controlled lifecycle service.")
            )
        return super().create(vals_list)

    def write(self, vals):
        if not self.env.su:
            raise AccessError(_("Driver lifecycle history is immutable."))
        return super().write(vals)

    def unlink(self):
        if not self.env.su:
            raise AccessError(_("Driver lifecycle history is immutable."))
        return super().unlink()

    def action_open_history(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Driver Lifecycle Event"),
            "res_model": self._name,
            "res_id": self.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_open_driver(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Driver"),
            "res_model": "fleetone.driver",
            "res_id": self.driver_id.id,
            "view_mode": "form",
            "target": "current",
        }



