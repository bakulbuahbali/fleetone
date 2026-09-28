# -*- coding: utf-8 -*-
"""Enterprise ownership, identity-lock and specialization layer for Unit License."""

from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError


_CHILD_CREATE_CONTEXT = "_fleetone_unit_license_child_create"


class FleetoneUnitLicenseEnterprise(models.Model):
    _inherit = "fleetone.unit.license"

    _fleetone_unit_license_number_not_empty = models.Constraint(
        "CHECK(char_length(trim(license_number)) > 0)",
        "License / Permit Number must not be empty.",
    )
    _fleetone_unit_license_name_not_empty = models.Constraint(
        "CHECK(char_length(trim(name)) > 0)",
        "Document Name must not be empty.",
    )

    source_model = fields.Selection(
        selection=[
            ("fleetone.vehicle.license", "Vehicle License"),
            ("fleetone.permit", "Permit"),
        ],
        string="Specialized Record",
        compute="_compute_specialized_record",
        readonly=True,
    )
    source_record_id = fields.Integer(
        string="Specialized Record ID",
        compute="_compute_specialized_record",
        readonly=True,
    )

    def _compute_specialized_record(self):
        VehicleLicense = self.env["fleetone.vehicle.license"]
        Permit = self.env["fleetone.permit"]
        for record in self:
            vehicle_license = VehicleLicense.search([("unit_license_id", "=", record.id)], limit=1)
            permit = Permit.search([("unit_license_id", "=", record.id)], limit=1)
            if vehicle_license:
                record.source_model = "fleetone.vehicle.license"
                record.source_record_id = vehicle_license.id
            elif permit:
                record.source_model = "fleetone.permit"
                record.source_record_id = permit.id
            else:
                record.source_model = False
                record.source_record_id = 0

    @api.model_create_multi
    def create(self, vals_list):
        self._vl_require_officer()

        # Public creation on the historical combined model is preserved, but it
        # is routed to the canonical specialized model so no duplicate engine
        # is created.
        if not self.env.context.get(_CHILD_CREATE_CONTEXT):
            result = self.browse()
            for vals in vals_list:
                values = dict(vals)
                if values.get("permit_type_id"):
                    child = self.env["fleetone.permit"].create(values)
                else:
                    child = self.env["fleetone.vehicle.license"].create(values)
                result |= child.unit_license_id
            return result

        return super().create(vals_list)

    def write(self, vals):
        self._vl_require_officer()
        values = dict(vals)

        # FleetWise V6 explicitly locks Unit ID and License Type after the
        # License/Permit record has been established.
        locked = {"vehicle_id", "license_type_id", "permit_type_id", "code"}
        if locked.intersection(values) and not self._vl_has_identity_token():
            for record in self:
                for field_name in locked.intersection(values):
                    new_value = values.get(field_name) or False
                    old_value = record[field_name].id if record._fields[field_name].type == "many2one" else record[field_name]
                    if new_value != old_value:
                        raise UserError(
                            _(
                                "Unit and License/Permit Type are identity fields and cannot be changed after creation. "
                                "Create a replacement record instead."
                            )
                        )

        if "license_number" in values and values.get("license_number"):
            values["license_number"] = values["license_number"].strip()
        return super().write(values)

    def unlink(self):
        self._vl_require_manager()
        for record in self:
            if record.state != "draft" or record.attachment_count or record.activity_count:
                raise UserError(
                    _("Only draft Unit License records without evidence may be deleted. Archive history instead.")
                )
        return super().unlink()

    @api.constrains("driver_id", "company_id")
    def _check_driver_company(self):
        for record in self:
            if (
                record.driver_id
                and record.driver_id.company_id
                and record.company_id
                and record.driver_id.company_id != record.company_id
            ):
                raise ValidationError(_("Assigned Driver must belong to the same company as the Unit."))

    @api.constrains("vendor_id", "company_id")
    def _check_vendor_company(self):
        # Partners may be shared across companies; only explicit incompatible
        # company ownership is rejected.
        for record in self:
            if (
                record.vendor_id.company_id
                and record.company_id
                and record.vendor_id.company_id != record.company_id
            ):
                raise ValidationError(_("Vendor / Partner company must match the Unit company."))


    def action_activate_record(self):
        self._vl_require_officer()
        for record in self:
            if record.attachment_required and not record.has_attachment and not record.attachment_count:
                raise ValidationError(
                    _("Required documentary evidence must be attached before activation.")
                )
        return super().action_activate_record()

    def action_open_specialized_record(self):
        self.ensure_one()
        self._compute_specialized_record()
        if not self.source_model or not self.source_record_id:
            raise UserError(_("No specialized Vehicle License or Permit record is linked."))
        return {
            "type": "ir.actions.act_window",
            "name": _("License / Permit"),
            "res_model": self.source_model,
            "res_id": self.source_record_id,
            "view_mode": "form",
            "target": "current",
        }

    def action_open_renewal_wizard(self):
        self.ensure_one()
        self._vl_require_officer()
        return {
            "type": "ir.actions.act_window",
            "name": _("Renew Vehicle Document"),
            "res_model": "fleetone.vehicle.document.renewal.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {
                "default_unit_license_id": self.id,
                "default_issue_date": fields.Date.context_today(self),
                "default_effective_date": fields.Date.context_today(self),
                "default_expiry_date": self.expiry_date,
                "default_new_number": self.license_number,
                "default_amount": self.amount,
            },
        }

