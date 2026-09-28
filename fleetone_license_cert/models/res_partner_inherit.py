# -*- coding: utf-8 -*-
"""Partner roles for issuers, authorities, providers and emergency contacts.

Vehicle-specific role/count contracts from the original active addon are kept as
forward-compatible API fields, but addon #8 does not instantiate the vehicle
license/permit engine.  Addon #9 can extend the same fields when its models are
present.
"""

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class ResPartner(models.Model):
    _inherit = "res.partner"

    is_license_cert_issuer = fields.Boolean(string="License/Cert Issuer")
    is_license_cert_authority = fields.Boolean(string="License/Cert Authority")
    is_license_cert_provider = fields.Boolean(string="License/Cert Provider")
    is_license_cert_vendor = fields.Boolean(string="License/Cert Vendor")
    is_vehicle_license_owner = fields.Boolean(
        string="Vehicle License Owner",
        help="Forward-compatible role consumed by FleetOne License (#9).",
    )
    is_driver_emergency_contact = fields.Boolean(string="Driver Emergency Contact")
    license_cert_reference = fields.Char(string="License/Cert Reference", index=True)
    license_cert_code = fields.Char(string="License/Cert Partner Code", index=True)
    license_cert_notes = fields.Text(string="License/Cert Notes")
    license_cert_active = fields.Boolean(string="Active for License/Cert Use", default=True)

    vehicle_license_count = fields.Integer(compute="_compute_license_cert_counts")
    permit_count = fields.Integer(compute="_compute_license_cert_counts")
    driver_license_count = fields.Integer(compute="_compute_license_cert_counts")
    driver_certification_count = fields.Integer(compute="_compute_license_cert_counts")
    total_license_cert_record_count = fields.Integer(compute="_compute_license_cert_counts")
    has_license_cert_role = fields.Boolean(compute="_compute_has_license_cert_role", store=True)

    driver_medical_count = fields.Integer(compute="_compute_license_cert_counts")
    driver_training_count = fields.Integer(compute="_compute_license_cert_counts")

    @api.depends(
        "is_license_cert_issuer",
        "is_license_cert_authority",
        "is_license_cert_provider",
        "is_license_cert_vendor",
        "is_vehicle_license_owner",
        "is_driver_emergency_contact",
    )
    def _compute_has_license_cert_role(self):
        for partner in self:
            partner.has_license_cert_role = any(
                [
                    partner.is_license_cert_issuer,
                    partner.is_license_cert_authority,
                    partner.is_license_cert_provider,
                    partner.is_license_cert_vendor,
                    partner.is_vehicle_license_owner,
                    partner.is_driver_emergency_contact,
                ]
            )

    def _count_dynamic_model(self, model_name, domain):
        if model_name not in self.env.registry.models:
            return 0
        return self.env[model_name].search_count(domain)

    def _compute_license_cert_counts(self):
        for partner in self:
            role_domain = [
                "|", "|", "|",
                ("issuer_partner_id", "=", partner.id),
                ("authority_partner_id", "=", partner.id),
                ("partner_id", "=", partner.id),
                ("emergency_contact_id", "=", partner.id),
            ]
            partner.driver_license_count = self.env["fleetone.driver.license"].search_count(role_domain)
            cert_domain = [
                "|", "|", "|",
                ("issuer_partner_id", "=", partner.id),
                ("authority_partner_id", "=", partner.id),
                ("provider_partner_id", "=", partner.id),
                ("partner_id", "=", partner.id),
            ]
            partner.driver_certification_count = self.env["fleetone.driver.certification"].search_count(cert_domain)
            partner.driver_medical_count = self.env["fleetone.driver.medical"].search_count(
                [("issuing_partner_id", "=", partner.id)]
            )
            partner.driver_training_count = self.env["fleetone.driver.training"].search_count(
                [("provider_partner_id", "=", partner.id)]
            )
            partner.vehicle_license_count = self._count_dynamic_model(
                "fleetone.vehicle.license",
                [
                    "|", "|", "|",
                    ("issuer_partner_id", "=", partner.id),
                    ("authority_partner_id", "=", partner.id),
                    ("ownership_partner_id", "=", partner.id),
                    ("vendor_id", "=", partner.id),
                ],
            )
            partner.permit_count = self._count_dynamic_model(
                "fleetone.permit",
                [
                    "|", "|", "|",
                    ("issuer_partner_id", "=", partner.id),
                    ("authority_partner_id", "=", partner.id),
                    ("ownership_partner_id", "=", partner.id),
                    ("vendor_id", "=", partner.id),
                ],
            )
            partner.total_license_cert_record_count = (
                partner.vehicle_license_count
                + partner.permit_count
                + partner.driver_license_count
                + partner.driver_certification_count
                + partner.driver_medical_count
                + partner.driver_training_count
            )

    @api.constrains("license_cert_code")
    def _check_license_cert_code(self):
        for partner in self:
            if partner.license_cert_code and partner.license_cert_code != partner.license_cert_code.strip():
                raise ValidationError(_("License/Cert Partner Code cannot start or end with whitespace."))

    @api.constrains("license_cert_active", "has_license_cert_role")
    def _check_license_cert_active_role(self):
        # Inactive partners may retain historical roles; the flag prevents new operational selection.
        return True

    def _dynamic_action(self, model_name, title, domain):
        self.ensure_one()
        if model_name not in self.env.registry.models:
            return {
                "type": "ir.actions.client",
                "tag": "display_notification",
                "params": {
                    "title": _("FleetOne"),
                    "message": _("This vehicle licensing function becomes available with FleetOne License (#9)."),
                    "type": "info",
                    "sticky": False,
                },
            }
        return {"type": "ir.actions.act_window", "name": title, "res_model": model_name, "view_mode": "list,form", "domain": domain}

    def action_view_vehicle_licenses(self):
        return self._dynamic_action(
            "fleetone.vehicle.license",
            _("Vehicle Licenses"),
            ["|", "|", ("issuer_partner_id", "=", self.id), ("authority_partner_id", "=", self.id), ("ownership_partner_id", "=", self.id)],
        )

    def action_view_permits(self):
        return self._dynamic_action(
            "fleetone.permit",
            _("Permits"),
            ["|", "|", ("issuer_partner_id", "=", self.id), ("authority_partner_id", "=", self.id), ("ownership_partner_id", "=", self.id)],
        )

    def action_view_driver_licenses(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Driver Licenses"),
            "res_model": "fleetone.driver.license",
            "view_mode": "list,form",
            "domain": ["|", "|", ("issuer_partner_id", "=", self.id), ("authority_partner_id", "=", self.id), ("partner_id", "=", self.id)],
        }

    def action_view_driver_certifications(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Driver Certifications"),
            "res_model": "fleetone.driver.certification",
            "view_mode": "list,form",
            "domain": ["|", "|", ("issuer_partner_id", "=", self.id), ("authority_partner_id", "=", self.id), ("provider_partner_id", "=", self.id)],
        }

    def action_mark_as_issuer(self):
        self.write({"is_license_cert_issuer": True, "license_cert_active": True})
        return True

    def action_mark_as_authority(self):
        self.write({"is_license_cert_authority": True, "license_cert_active": True})
        return True

    def action_mark_as_provider(self):
        self.write({"is_license_cert_provider": True, "license_cert_active": True})
        return True

    def action_mark_as_vendor(self):
        self.write({"is_license_cert_vendor": True, "license_cert_active": True})
        return True

    def action_mark_as_owner(self):
        self.write({"is_vehicle_license_owner": True, "license_cert_active": True})
        return True

    def action_mark_as_emergency_contact(self):
        self.write({"is_driver_emergency_contact": True, "license_cert_active": True})
        return True

    def action_clear_license_cert_roles(self):
        self._require_license_cert_partner_manager()
        self.write(
            {
                "is_license_cert_issuer": False,
                "is_license_cert_authority": False,
                "is_license_cert_provider": False,
                "is_license_cert_vendor": False,
                "is_vehicle_license_owner": False,
                "is_driver_emergency_contact": False,
            }
        )
        return True

    def _license_cert_protected_partner_fields(self):
        return {
            "is_license_cert_issuer",
            "is_license_cert_authority",
            "is_license_cert_provider",
            "is_license_cert_vendor",
            "is_vehicle_license_owner",
            "is_driver_emergency_contact",
            "license_cert_reference",
            "license_cert_code",
            "license_cert_notes",
            "license_cert_active",
        }

    def _require_license_cert_partner_officer(self):
        user = self.env.user
        if not (
            self.env.is_superuser()
            or user.has_group("fleetone_license_cert.group_license_cert_officer")
            or user.has_group("fleetone_license_cert.group_license_cert_manager")
        ):
            from odoo.exceptions import AccessError
            raise AccessError(_("Only a FleetOne License/Certification Officer or Manager may change licensing roles on contacts."))
        return True

    def _require_license_cert_partner_manager(self):
        if not (self.env.is_superuser() or self.env.user.has_group("fleetone_license_cert.group_license_cert_manager")):
            from odoo.exceptions import AccessError
            raise AccessError(_("Only a FleetOne License/Certification Manager may clear licensing roles."))
        return True

    @api.model_create_multi
    def create(self, vals_list):
        protected = self._license_cert_protected_partner_fields()
        if any(protected.intersection(vals) for vals in vals_list):
            self._require_license_cert_partner_officer()
        return super().create(vals_list)

    def write(self, vals):
        if self._license_cert_protected_partner_fields().intersection(vals):
            self._require_license_cert_partner_officer()
        return super().write(vals)

