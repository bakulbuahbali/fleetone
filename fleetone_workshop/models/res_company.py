# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class ResCompany(models.Model):
    _inherit = "res.company"

    fleetone_default_workshop_site_id = fields.Many2one(
        "fleetone.workshop.site", string="Default Workshop Site", ondelete="restrict",
        help="Default internal shop used when an Inside Repair Order is handed to Workshop execution.",
    )
    fleetone_workshop_default_shift_id = fields.Many2one(
        "fleetone.workshop.shift", string="Default Workshop Shift", ondelete="restrict",
        help="Default shift proposed by Workshop planning wizards.",
    )
    fleetone_workshop_overdue_activity = fields.Boolean(
        string="Create Overdue Workshop Activities", default=True,
        help="Schedule a coordinator activity when a Workshop Order passes its promised-ready time.",
    )

    @api.constrains("fleetone_default_workshop_site_id", "fleetone_workshop_default_shift_id")
    def _check_workshop_defaults(self):
        for company in self:
            site = company.fleetone_default_workshop_site_id
            shift = company.fleetone_workshop_default_shift_id
            if site and site.company_id != company:
                raise ValidationError(_("Default Workshop Site must belong to the same company."))
            if shift and (shift.company_id != company or (site and shift.site_id != site)):
                raise ValidationError(_("Default Workshop Shift must belong to the configured Workshop Site/company."))

