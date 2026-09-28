# -*- coding: utf-8 -*-
"""Canonical Driver-profile integration for Driver Certification."""

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class FleetOneDriverCertificationEnterprise(models.Model):
    _inherit = "fleetone.driver.certification"

    driver_id = fields.Many2one(
        "fleetone.driver",
        string="Driver Profile",
        required=True,
        index=True,
        ondelete="restrict",
        tracking=True,
        help="Canonical FleetOne Driver profile that owns this certification.",
    )

    @api.onchange("driver_id")
    def _onchange_driver_id(self):
        for record in self:
            if record.driver_id:
                record.employee_id = record.driver_id.employee_id
                record.partner_id = record.driver_id.partner_id
                record.company_id = record.driver_id.company_id

    @api.onchange("certification_type_id")
    def _onchange_certification_type_id(self):
        for record in self:
            cert_type = record.certification_type_id
            if not cert_type:
                continue
            record.certification_category = cert_type.category
            record.result_status = cert_type.default_result_status
            record.medical_status = cert_type.default_medical_status
            record.reminder_days = cert_type.default_reminder_days
            record.mandatory = cert_type.mandatory
            record.renewable = cert_type.renewable
            record.training_required = cert_type.training_required
            record.medical_followup_required = cert_type.medical_followup_required
            record.issuer_partner_id = cert_type.issuer_partner_id
            record.authority_partner_id = cert_type.authority_partner_id
            record.provider_partner_id = cert_type.provider_partner_id
            record.country_id = cert_type.country_id

    @api.constrains("driver_id", "employee_id", "company_id")
    def _check_driver_profile_consistency(self):
        for record in self:
            driver = record.driver_id
            if not driver:
                raise ValidationError(_("A FleetOne Driver Profile is required."))
            if not driver.is_driver:
                raise ValidationError(_("The selected FleetOne profile is not marked as a Driver."))
            if driver.company_id != record.company_id:
                raise ValidationError(_("Driver Profile and Certification must belong to the same company."))
            if driver.employee_id and record.employee_id != driver.employee_id:
                raise ValidationError(_("Employee does not match the selected FleetOne Driver Profile."))

    @api.model
    def _resolve_driver_from_vals(self, vals):
        Driver = self.env["fleetone.driver"]
        if vals.get("driver_id"):
            return Driver.browse(vals["driver_id"])
        if vals.get("employee_id"):
            return Driver.search([("employee_id", "=", vals["employee_id"])], limit=1)
        return Driver

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            driver = self._resolve_driver_from_vals(vals)
            if not driver:
                raise ValidationError(
                    _("Create or link the FleetOne Driver Profile before creating a certification.")
                )
            vals["driver_id"] = driver.id
            vals["employee_id"] = driver.employee_id.id
            vals.setdefault("partner_id", driver.partner_id.id)
            vals["company_id"] = driver.company_id.id
            if vals.get("certification_type_id"):
                cert_type = self.env["fleetone.certification.type"].browse(vals["certification_type_id"])
                vals.setdefault("reminder_days", cert_type.default_reminder_days)
                vals.setdefault("mandatory", cert_type.mandatory)
                vals.setdefault("renewable", cert_type.renewable)
        return super().create(vals_list)

    def write(self, vals):
        vals = dict(vals)
        if "result_status" in vals and not self._lc_has_internal_lifecycle_token():
            from odoo.exceptions import UserError
            raise UserError(_("Certification Result is action-controlled. Use the Pending / Pass / Fail buttons."))
        if "driver_id" in vals:
            driver = self.env["fleetone.driver"].browse(vals["driver_id"])
            vals["employee_id"] = driver.employee_id.id
            vals["partner_id"] = driver.partner_id.id
            vals["company_id"] = driver.company_id.id
        return super().write(vals)

    def action_open_driver(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("FleetOne Driver"),
            "res_model": "fleetone.driver",
            "res_id": self.driver_id.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_open_record(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": self.display_name,
            "res_model": self._name,
            "res_id": self.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_receive_document(self):
        self._lc_require_officer()
        return super().action_receive_document()

    def action_mark_pending_result(self):
        self._lc_require_officer()
        self._lc_internal().write({"result_status": "pending"})
        return True

    def action_mark_passed(self):
        self._lc_require_officer()
        self._lc_internal().write({"result_status": "pass", "state": "active"})
        self._lc_post_lifecycle_message(_("Certification marked Passed and Active."))
        return True

    def action_mark_failed(self):
        self._lc_require_officer()
        self._lc_internal().write({"result_status": "fail", "state": "suspended"})
        self._lc_post_lifecycle_message(_("Certification marked Failed and Suspended."))
        return True

