

# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import AccessError
from .demo_internal import is_internal


class FleetOneDemoGenerationLog(models.Model):
    _name = "fleetone.demo.generation.log"
    _description = "FleetOne Demo Generation Journal"
    _order = "id desc"

    dataset_id = fields.Many2one("fleetone.demo.dataset",required=True,ondelete="cascade",index=True)
    operation_revision = fields.Integer(required=True,index=True)
    operation_type = fields.Selection([
        ("preflight","Preflight"),("generate","Generate"),("validate","Validate"),
        ("journey","Journey"),("reset","Reset"),("rebuild","Rebuild"),("archive","Archive"),
    ], required=True,index=True)
    step = fields.Char(required=True,index=True)
    result = fields.Selection([
        ("started","Started"),("pass","Pass"),("warn","Warn"),("fail","Fail"),
    ], required=True,index=True)
    message = fields.Text()
    event_at = fields.Datetime(default=fields.Datetime.now,required=True,readonly=True)

    @api.model_create_multi
    def create(self, vals_list):
        if not is_internal(self.env):
            raise AccessError(_("Generation Journal is created only by FleetOne Demo services."))
        return super().create(vals_list)

    def write(self, vals):
        raise AccessError(_("Generation Journal is immutable."))

    def unlink(self):
        raise AccessError(_("Generation Journal is retained."))


