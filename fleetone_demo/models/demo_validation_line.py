# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import AccessError
from .demo_internal import is_internal


class FleetOneDemoValidationLine(models.Model):
    _name = "fleetone.demo.validation.line"
    _description = "FleetOne Demo Validation Evidence"
    _order = "severity desc,category,check_code,id"

    dataset_id = fields.Many2one("fleetone.demo.dataset",required=True,ondelete="cascade",index=True)
    validation_token = fields.Char(required=True,readonly=True,index=True)
    category = fields.Char(required=True,index=True)
    severity = fields.Selection([
        ("info","Info"),("warning","Warning"),("blocking","Blocking"),
    ], default="info",required=True,index=True)
    check_code = fields.Char(required=True,index=True)
    result = fields.Selection([
        ("pass","PASS"),("warn","WARN"),("fail","FAIL"),("gap","GAP"),
    ], required=True,index=True)
    model_name = fields.Char()
    record_id = fields.Integer()
    message = fields.Text(required=True)
    suggested_action = fields.Text()
    created_at = fields.Datetime(default=fields.Datetime.now,readonly=True)

    _uniq_revision_check = models.Constraint(
        "UNIQUE(dataset_id,validation_token,check_code)",
        "A validation check code may appear only once per Dataset validation revision."
    )

    @api.model_create_multi
    def create(self, vals_list):
        if not is_internal(self.env):
            raise AccessError(_("Validation evidence is created only by Validate Dataset."))
        return super().create(vals_list)

    def write(self, vals):
        raise AccessError(_("Validation evidence is immutable."))

    def unlink(self):
        if not is_internal(self.env):
            raise AccessError(_("Validation evidence is controlled by Validate Dataset."))
        return super().unlink()







