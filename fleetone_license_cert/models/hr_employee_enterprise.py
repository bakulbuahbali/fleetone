# -*- coding: utf-8 -*-
"""Additional HR navigation for medical and training evidence."""

from odoo import _, api, fields, models


class HrEmployeeLicenseCertEnterprise(models.Model):
    _inherit = "hr.employee"

    driver_medical_ids = fields.One2many("fleetone.driver.medical", "employee_id", string="Driver Medical")
    driver_training_ids = fields.One2many("fleetone.driver.training", "employee_id", string="Driver Training")
    driver_medical_count = fields.Integer(compute="_compute_fleetone_extended_license_cert_counts")
    driver_training_count = fields.Integer(compute="_compute_fleetone_extended_license_cert_counts")

    @api.depends("driver_medical_ids", "driver_training_ids")
    def _compute_fleetone_extended_license_cert_counts(self):
        for employee in self:
            employee.driver_medical_count = len(employee.driver_medical_ids)
            employee.driver_training_count = len(employee.driver_training_ids)

    def action_view_driver_medical(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Medical / Screening"),
            "res_model": "fleetone.driver.medical",
            "view_mode": "list,form",
            "domain": [("employee_id", "=", self.id)],
            "context": {"default_employee_id": self.id, "default_driver_id": self.fleetone_driver_id.id if self.fleetone_driver_id else False, "default_company_id": self.company_id.id},
        }

    def action_view_driver_training(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Driver Training"),
            "res_model": "fleetone.driver.training",
            "view_mode": "list,form",
            "domain": [("employee_id", "=", self.id)],
            "context": {"default_employee_id": self.id, "default_driver_id": self.fleetone_driver_id.id if self.fleetone_driver_id else False, "default_company_id": self.company_id.id},
        }

    def action_create_driver_license(self):
        self.ensure_one()
        action = super().action_create_driver_license()
        context = dict(action.get("context") or {})
        if self.fleetone_driver_id:
            context["default_driver_id"] = self.fleetone_driver_id.id
        action["context"] = context
        return action

    def action_create_driver_certification(self):
        self.ensure_one()
        action = super().action_create_driver_certification()
        context = dict(action.get("context") or {})
        if self.fleetone_driver_id:
            context["default_driver_id"] = self.fleetone_driver_id.id
        action["context"] = context
        return action

