# -*- coding: utf-8 -*-
from odoo import fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    fleetone_default_workshop_site_id = fields.Many2one(related="company_id.fleetone_default_workshop_site_id", readonly=False)
    fleetone_workshop_default_shift_id = fields.Many2one(related="company_id.fleetone_workshop_default_shift_id", readonly=False)
    fleetone_workshop_overdue_activity = fields.Boolean(related="company_id.fleetone_workshop_overdue_activity", readonly=False)

