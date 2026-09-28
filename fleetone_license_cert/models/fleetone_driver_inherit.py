# -*- coding: utf-8 -*-
"""Compliance navigation on the canonical FleetOne Driver Master."""

from odoo import _, api, fields, models


class FleetOneDriver(models.Model):
    _inherit = "fleetone.driver"

    license_ids = fields.One2many("fleetone.driver.license", "driver_id", string="Licenses")
    certification_ids = fields.One2many("fleetone.driver.certification", "driver_id", string="Certifications")
    medical_ids = fields.One2many("fleetone.driver.medical", "driver_id", string="Medical / Screening")
    training_ids = fields.One2many("fleetone.driver.training", "driver_id", string="Training")

    license_count = fields.Integer(compute="_compute_license_cert_overview")
    certification_count = fields.Integer(compute="_compute_license_cert_overview")
    medical_count = fields.Integer(compute="_compute_license_cert_overview")
    training_count = fields.Integer(compute="_compute_license_cert_overview")
    expiring_license_cert_count = fields.Integer(compute="_compute_license_cert_overview")
    expired_license_cert_count = fields.Integer(compute="_compute_license_cert_overview")
    license_cert_compliance_status = fields.Selection(
        [
            ("no_record", "No Record"),
            ("compliant", "Compliant"),
            ("warning", "Warning"),
            ("non_compliant", "Non-Compliant"),
        ],
        compute="_compute_license_cert_overview",
        search="_search_license_cert_compliance_status",
        string="License / Certification Status",
    )
    license_cert_operationally_compliant = fields.Boolean(
        compute="_compute_license_cert_overview",
        search="_search_license_cert_operationally_compliant",
        string="License / Certification Compliant",
        help="A forward-compatible signal for Assignment/Trip. It does not rewrite Driver lifecycle eligibility.",
    )

    @api.depends(
        "license_ids.state",
        "license_ids.expiry_status",
        "license_ids.compliance_status",
        "certification_ids.state",
        "certification_ids.expiry_status",
        "certification_ids.compliance_status",
        "medical_ids.result_state",
        "medical_ids.validity_state",
        "training_ids.state",
        "training_ids.is_expired",
    )
    def _compute_license_cert_overview(self):
        for driver in self:
            driver.license_count = len(driver.license_ids)
            driver.certification_count = len(driver.certification_ids)
            driver.medical_count = len(driver.medical_ids)
            driver.training_count = len(driver.training_ids)

            expiring = len(driver.license_ids.filtered(lambda rec: rec.expiry_status == "expiring"))
            expiring += len(driver.certification_ids.filtered(lambda rec: rec.expiry_status == "expiring"))
            expiring += len(driver.medical_ids.filtered(lambda rec: rec.validity_state == "expiring"))

            expired = len(driver.license_ids.filtered(lambda rec: rec.expiry_status == "expired"))
            expired += len(driver.certification_ids.filtered(lambda rec: rec.expiry_status == "expired"))
            expired += len(driver.medical_ids.filtered(lambda rec: rec.validity_state == "expired"))
            expired += len(driver.training_ids.filtered(lambda rec: rec.state == "done" and rec.is_expired))

            hard_non_compliant = bool(
                driver.license_ids.filtered(lambda rec: rec.compliance_status == "non_compliant")
                or driver.certification_ids.filtered(lambda rec: rec.compliance_status == "non_compliant")
                or driver.medical_ids.filtered(lambda rec: rec.result_state == "unfit")
                or expired
            )
            warning = bool(
                expiring
                or driver.license_ids.filtered(lambda rec: rec.compliance_status == "warning")
                or driver.certification_ids.filtered(lambda rec: rec.compliance_status == "warning")
                or driver.medical_ids.filtered(lambda rec: rec.result_state in ("restricted", "inconclusive"))
            )
            total = driver.license_count + driver.certification_count + driver.medical_count + driver.training_count

            driver.expiring_license_cert_count = expiring
            driver.expired_license_cert_count = expired
            if not total:
                driver.license_cert_compliance_status = "no_record"
                driver.license_cert_operationally_compliant = False
            elif hard_non_compliant:
                driver.license_cert_compliance_status = "non_compliant"
                driver.license_cert_operationally_compliant = False
            elif warning:
                driver.license_cert_compliance_status = "warning"
                driver.license_cert_operationally_compliant = True
            else:
                driver.license_cert_compliance_status = "compliant"
                driver.license_cert_operationally_compliant = True

    @api.model
    def _license_cert_status_driver_ids(self):
        """Return driver-id sets for each aggregate compliance status.

        The overview fields intentionally remain non-stored because expiry
        compliance changes with time. Search domains therefore resolve the
        same business rules against the underlying stored evidence models.
        """
        def _driver_ids(model_name, domain=None):
            records = self.env[model_name].search(domain or [])
            return set(records.mapped("driver_id").ids)

        all_driver_ids = set(self.search([]).ids)
        with_record_ids = set()
        for model_name in (
            "fleetone.driver.license",
            "fleetone.driver.certification",
            "fleetone.driver.medical",
            "fleetone.driver.training",
        ):
            with_record_ids |= _driver_ids(model_name)

        non_compliant_ids = set()
        non_compliant_ids |= _driver_ids(
            "fleetone.driver.license",
            [("compliance_status", "=", "non_compliant")],
        )
        non_compliant_ids |= _driver_ids(
            "fleetone.driver.certification",
            [("compliance_status", "=", "non_compliant")],
        )
        non_compliant_ids |= _driver_ids(
            "fleetone.driver.medical",
            [("result_state", "=", "unfit")],
        )
        non_compliant_ids |= _driver_ids(
            "fleetone.driver.license",
            [("expiry_status", "=", "expired")],
        )
        non_compliant_ids |= _driver_ids(
            "fleetone.driver.certification",
            [("expiry_status", "=", "expired")],
        )
        non_compliant_ids |= _driver_ids(
            "fleetone.driver.medical",
            [("validity_state", "=", "expired")],
        )
        non_compliant_ids |= _driver_ids(
            "fleetone.driver.training",
            [("state", "=", "done"), ("is_expired", "=", True)],
        )

        warning_candidate_ids = set()
        warning_candidate_ids |= _driver_ids(
            "fleetone.driver.license",
            [("expiry_status", "=", "expiring")],
        )
        warning_candidate_ids |= _driver_ids(
            "fleetone.driver.certification",
            [("expiry_status", "=", "expiring")],
        )
        warning_candidate_ids |= _driver_ids(
            "fleetone.driver.medical",
            [("validity_state", "=", "expiring")],
        )
        warning_candidate_ids |= _driver_ids(
            "fleetone.driver.license",
            [("compliance_status", "=", "warning")],
        )
        warning_candidate_ids |= _driver_ids(
            "fleetone.driver.certification",
            [("compliance_status", "=", "warning")],
        )
        warning_candidate_ids |= _driver_ids(
            "fleetone.driver.medical",
            [("result_state", "in", ("restricted", "inconclusive"))],
        )

        warning_ids = warning_candidate_ids - non_compliant_ids
        compliant_ids = with_record_ids - non_compliant_ids - warning_ids
        no_record_ids = all_driver_ids - with_record_ids

        return {
            "no_record": no_record_ids,
            "compliant": compliant_ids,
            "warning": warning_ids,
            "non_compliant": non_compliant_ids,
        }

    @api.model
    def _search_license_cert_compliance_status(self, operator, value):
        """Enable Odoo domains on the non-stored aggregate status field."""
        supported = {"=", "!=", "in", "not in"}
        if operator not in supported:
            return NotImplemented

        values = value if isinstance(value, (list, tuple, set)) else [value]
        requested = {
            item
            for item in values
            if item in {"no_record", "compliant", "warning", "non_compliant"}
        }
        status_ids = self._license_cert_status_driver_ids()

        matched_ids = set()
        for status in requested:
            matched_ids |= status_ids[status]

        negative = operator in {"!=", "not in"}
        if negative:
            return [("id", "not in", list(matched_ids))]
        return [("id", "in", list(matched_ids))]

    @api.model
    def _search_license_cert_operationally_compliant(self, operator, value):
        """Search the downstream boolean using the canonical status semantics."""
        supported = {"=", "!=", "in", "not in"}
        if operator not in supported:
            return NotImplemented

        values = value if isinstance(value, (list, tuple, set)) else [value]
        bool_values = {bool(item) for item in values}
        statuses = set()
        if True in bool_values:
            statuses.update({"compliant", "warning"})
        if False in bool_values:
            statuses.update({"no_record", "non_compliant"})

        # Reuse the status search implementation rather than duplicate the
        # aggregate compliance rules.
        if operator in {"!=", "not in"}:
            return [("license_cert_compliance_status", "not in", list(statuses))]
        return [("license_cert_compliance_status", "in", list(statuses))]

    def _license_cert_action(self, model, title):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": title,
            "res_model": model,
            "view_mode": "list,form",
            "domain": [("driver_id", "=", self.id)],
            "context": {"default_driver_id": self.id, "default_company_id": self.company_id.id},
        }

    def action_view_driver_licenses(self):
        return self._license_cert_action("fleetone.driver.license", _("Driver Licenses"))

    def action_view_driver_certifications(self):
        return self._license_cert_action("fleetone.driver.certification", _("Driver Certifications"))

    def action_view_driver_medical(self):
        return self._license_cert_action("fleetone.driver.medical", _("Medical / Screening"))

    def action_view_driver_training(self):
        return self._license_cert_action("fleetone.driver.training", _("Driver Training"))

