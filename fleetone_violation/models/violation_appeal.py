# -*- coding: utf-8 -*-
"""Persistent appeal evidence with controlled review/decision actions."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError

from .common import internal_context, is_internal_violation_operation, require_violation_officer, require_violation_user, require_violation_viewer


class FleetOneViolationAppeal(models.Model):
    _name = "fleetone.violation.appeal"
    _description = "FleetOne Violation Appeal"
    _order = "appeal_date desc, id desc"
    _check_company_auto = True

    name = fields.Char(required=True, default="New", copy=False, readonly=True, index=True)
    violation_id = fields.Many2one("fleetone.driver.violation", required=True, ondelete="cascade", index=True)
    company_id = fields.Many2one("res.company", related="violation_id.company_id", store=True, readonly=True, index=True)
    driver_id = fields.Many2one("fleetone.driver", related="violation_id.driver_id", store=True, readonly=True)
    appeal_date = fields.Date(required=True, default=fields.Date.context_today, index=True)
    reason = fields.Text(required=True)
    requested_outcome = fields.Selection(
        [("dismiss","Dismiss Violation"),("reduce","Reduce Fine / Points"),("review","Review Evidence")],
        default="review", required=True,
    )
    state = fields.Selection(
        [("submitted","Submitted"),("under_review","Under Review"),("upheld","Upheld"),("reduced","Reduced"),("dismissed","Dismissed"),("withdrawn","Withdrawn")],
        default="submitted", required=True, readonly=True, copy=False, index=True,
    )
    fine_reduction = fields.Monetary(currency_field="currency_id", default=0.0)
    point_reduction = fields.Float(default=0.0)
    currency_id = fields.Many2one("res.currency", related="company_id.currency_id", store=True, readonly=True)
    decision_date = fields.Date(readonly=True, copy=False)
    decision_note = fields.Text()
    decided_user_id = fields.Many2one("res.users", readonly=True, copy=False)

    _uniq_violation_appeal_name_company = models.Constraint(
        "UNIQUE(name, company_id)", "Violation Appeal reference must be unique per company."
    )

    @api.model_create_multi
    def create(self, vals_list):
        if not is_internal_violation_operation(self.env):
            raise AccessError(_("Violation Appeals are submitted through the controlled Appeal wizard."))
        prepared=[]
        for incoming in vals_list:
            vals=dict(incoming)
            if vals.get("name","New") in (False,"New"):
                vals["name"]=self.env["ir.sequence"].next_by_code("fleetone.violation.appeal") or "New"
            if vals.get("state","submitted")!="submitted":
                raise AccessError(_("Appeals must be created in Submitted state."))
            prepared.append(vals)
        return super().create(prepared)

    def write(self, vals):
        vals=dict(vals); internal=is_internal_violation_operation(self.env)
        if internal: return super().write(vals)
        require_violation_officer(self.env)
        if any(record.state not in ("submitted","under_review") for record in self):
            raise AccessError(_("Decided Appeal evidence is immutable."))
        if "state" in vals or {"decision_date","decided_user_id"}.intersection(vals):
            raise AccessError(_("Use Appeal workflow actions to change decision state."))
        return super().write(vals)

    def unlink(self):
        raise AccessError(_("Appeal evidence is retained and cannot be deleted."))

    @api.constrains("fine_reduction","point_reduction")
    def _check_reductions(self):
        for record in self:
            if record.fine_reduction<0 or record.point_reduction<0:
                raise ValidationError(_("Appeal reductions cannot be negative."))

    def _decision(self,state,note):
        self.ensure_one()
        self.with_context(**internal_context()).write({
            "state":state,"decision_date":fields.Date.context_today(self),"decided_user_id":self.env.user.id,
            "decision_note":note or self.decision_note,
        })
        self.violation_id._create_event("appeal_decided",_("Appeal %(appeal)s decided: %(state)s.",appeal=self.name,state=state),reason=note)
        return True

    def action_start_review(self):
        require_violation_officer(self.env)
        for record in self:
            if record.state!="submitted": raise UserError(_("Only Submitted Appeals can enter review."))
            record.with_context(**internal_context()).write({"state":"under_review"})
            record.violation_id._create_event("appeal_review",_("Appeal moved Under Review."))
        return True

    def action_uphold(self):
        require_violation_officer(self.env)
        for record in self:
            if record.state not in ("submitted","under_review"): raise UserError(_("Only open Appeals can be upheld."))
            record._decision("upheld",record.decision_note)
            if record.violation_id.state=="appealed": record.violation_id._set_state("confirmed")
        return True

    def action_reduce(self):
        require_violation_officer(self.env)
        for record in self:
            if record.state not in ("submitted","under_review"): raise UserError(_("Only open Appeals can be reduced."))
            if record.fine_reduction<=0 and record.point_reduction<=0:
                raise ValidationError(_("Enter a Fine Reduction and/or Point Reduction before approving a reduced Appeal."))
            violation=record.violation_id
            violation._post_point_adjustment(record.point_reduction,_("Point reduction from Appeal %s") % record.name,f"APPEALPOINT:{record.id}")
            violation._post_fine_waiver(record.fine_reduction,_("Fine reduction from Appeal %s") % record.name,record.name)
            record._decision("reduced",record.decision_note)
            violation._set_state("settled" if violation.balance_amount<=0.00001 else "confirmed")
        return True

    def action_dismiss(self):
        require_violation_officer(self.env)
        for record in self:
            if record.state not in ("submitted","under_review"): raise UserError(_("Only open Appeals can dismiss a Violation."))
            violation=record.violation_id
            violation._post_point_adjustment(max(violation.effective_points,0.0),_("Points removed because Appeal %s dismissed the violation") % record.name,f"APPEALDISMISSPOINT:{record.id}")
            violation._post_fine_waiver(violation.balance_amount,_("Fine waived because Appeal %s dismissed the violation") % record.name,record.name)
            record._decision("dismissed",record.decision_note)
            violation._set_state("settled")
        return True

    def action_withdraw(self):
        require_violation_user(self.env)
        for record in self:
            if record.state!="submitted": raise UserError(_("Only a newly Submitted Appeal can be withdrawn."))
            record.sudo().with_context(**internal_context()).write({"state":"withdrawn","decision_date":fields.Date.context_today(self),"decided_user_id":self.env.user.id})
            if record.violation_id.state=="appealed": record.violation_id._set_state("confirmed")
            record.violation_id._create_event("appeal_decided",_("Appeal withdrawn."))
        return True

    def action_open_violation(self):
        self.ensure_one(); require_violation_viewer(self.env)
        return {"type":"ir.actions.act_window","name":_("Violation"),"res_model":"fleetone.driver.violation","res_id":self.violation_id.id,"view_mode":"form","target":"current"}
