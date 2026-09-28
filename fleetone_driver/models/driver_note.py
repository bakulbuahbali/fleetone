
# -*- coding: utf-8 -*-

from odoo import _, api, fields, models
from odoo.exceptions import AccessError, ValidationError


class FleetOneDriverNote(models.Model):
    """Structured, dated notes so prior Employee Master notes are not overwritten."""

    _name = "fleetone.driver.note"
    _description = "FleetOne Driver Note"
    _order = "note_date desc, id desc"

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
    note_date = fields.Datetime(
        default=fields.Datetime.now,
        required=True,
        index=True,
        tracking=False,
    )
    note_type = fields.Selection(
        [
            ("general", "General"),
            ("employment", "Employment"),
            ("operations", "Operations"),
            ("safety", "Safety"),
            ("compliance", "Compliance"),
        ],
        default="general",
        required=True,
        index=True,
    )
    subject = fields.Char(required=True, index=True)
    note = fields.Text(required=True)
    author_id = fields.Many2one(
        "res.users",
        default=lambda self: self.env.user,
        required=True,
        readonly=True,
    )
    attachment_ids = fields.Many2many(
        "ir.attachment",
        "fleetone_driver_note_attachment_rel",
        "note_id",
        "attachment_id",
        string="Attachments",
    )

    @api.constrains("note")
    def _check_note(self):
        for record in self:
            if not (record.note or "").strip():
                raise ValidationError(_("Driver Note cannot be empty."))

    def unlink(self):
        if not (
            self.env.su
            or self.env.user.has_group("fleetone_driver.group_driver_manager")
            or self.env.user.has_group("base.group_system")
        ):
            raise AccessError(_("Only a Driver Manager may delete a structured Driver Note."))
        return super().unlink()

    def action_open_note(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Driver Note"),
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

