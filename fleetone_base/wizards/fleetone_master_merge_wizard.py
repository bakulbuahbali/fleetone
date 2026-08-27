# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError


class FleetOneMasterMergeWizard(models.TransientModel):
    """FleetWise-style Replace & Delete workflow with backend authorization."""

    _name = "fleetone.master.merge.wizard"
    _description = "FleetOne Replace and Delete Master Code"

    source_ref = fields.Reference(
        string="Source Code",
        selection="_selection_master_models",
        required=True,
        readonly=True,
    )
    replacement_ref = fields.Reference(
        string="Replacement Code",
        selection="_selection_master_models",
        required=True,
    )
    reason = fields.Char(string="Reason", required=True)

    @api.model
    def _selection_master_models(self):
        names = [
            "fleetone.class.code", "fleetone.cost.code", "fleetone.department",
            "fleetone.highway.tax.code", "fleetone.location", "fleetone.pm.group",
            "fleetone.price.level", "fleetone.tax.code", "fleetone.terms.code",
            "fleetone.unit.status",
        ]
        result = []
        for name in names:
            if name in self.env:
                result.append((name, self.env[name]._description))
        return result

    def action_replace_and_delete(self):
        self.ensure_one()
        if not self.env.user.has_group("fleetone_base.group_fleetone_manager"):
            raise AccessError(_("Only FleetOne Managers can replace/delete master codes."))
        if not self.source_ref or not self.replacement_ref:
            raise UserError(_("Source and replacement codes are required."))
        if self.source_ref._name != self.replacement_ref._name:
            raise UserError(_("Source and replacement must use the same master model."))
        self.source_ref.action_merge_master_code(self.replacement_ref)
        return {"type": "ir.actions.act_window_close"}
