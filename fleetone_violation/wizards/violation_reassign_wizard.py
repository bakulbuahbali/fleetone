# -*- coding: utf-8 -*-
from odoo import fields, models, _
from odoo.exceptions import UserError, ValidationError

from ..models.common import require_violation_manager


class FleetOneViolationReassignWizard(models.TransientModel):
    _name = "fleetone.violation.reassign.wizard"
    _description = "Reassign FleetOne Violation Responsibility"

    violation_id = fields.Many2one("fleetone.driver.violation", required=True, readonly=True)
    company_id = fields.Many2one("res.company", related="violation_id.company_id", readonly=True)
    responsible_user_id = fields.Many2one("res.users", required=True, domain="[('share', '=', False)]")
    driver_id = fields.Many2one("fleetone.driver", required=True, domain="[('company_id', '=', company_id)]")
    vehicle_id = fields.Many2one("fleet.vehicle", domain="[('company_id', '=', company_id)]")
    reason = fields.Text(required=True)

    def action_confirm(self):
        self.ensure_one(); require_violation_manager(self.env)
        violation=self.violation_id
        if violation.state in ("closed","cancelled"):
            raise UserError(_("A terminal Violation cannot be reassigned."))
        values={"responsible_user_id":self.responsible_user_id.id}
        identity_changed=self.driver_id!=violation.driver_id or self.vehicle_id!=violation.vehicle_id
        if identity_changed:
            if violation.state not in ("draft","review"):
                raise UserError(_("Driver/Unit identity can only be corrected before confirmation. After confirmation, reassign only the Case Owner."))
            values.update({"driver_id":self.driver_id.id,"vehicle_id":self.vehicle_id.id if self.vehicle_id else False,"trip_id":False,"assignment_id":False,"assignment_line_id":False,"driver_assignment_id":False,"tracker_unit_id":False,"tracker_location_id":False})
        violation.write(values)
        violation._create_event("reassigned",_("Violation responsibility reassigned."),reason=self.reason.strip())
        return {"type":"ir.actions.act_window_close"}
