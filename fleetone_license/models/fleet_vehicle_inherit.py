# -*- coding: utf-8 -*-
"""Fleet Vehicle integration for Unit License & Permit.

`fleet.vehicle` remains the only Unit master.  The old
`fleetone_vehicle_master_id` API is retained as a read-only self alias instead
of reviving the rejected duplicate vehicle master.
"""

from datetime import date

from odoo import _, api, fields, models
from odoo.exceptions import UserError


class FleetVehicle(models.Model):
    _inherit = "fleet.vehicle"

    fleetone_license_ids = fields.One2many(
        "fleetone.unit.license",
        "vehicle_id",
        string="Unit License / Permit Register",
        readonly=True,
    )
    fleetone_vehicle_master_id = fields.Many2one(
        "fleet.vehicle",
        string="FleetOne Unit Master",
        compute="_compute_fleetone_vehicle_master_alias",
        readonly=True,
        help="Compatibility alias. FleetOne uses this same fleet.vehicle record as the Unit master.",
    )

    # Original #9 Unit License summaries.
    fleetone_license_count = fields.Integer(compute="_compute_fleetone_license_summary")
    fleetone_active_license_count = fields.Integer(compute="_compute_fleetone_license_summary")
    fleetone_expired_license_count = fields.Integer(compute="_compute_fleetone_license_summary")
    fleetone_expiring_license_count = fields.Integer(compute="_compute_fleetone_license_summary")
    fleetone_missing_attachment_count = fields.Integer(compute="_compute_fleetone_license_summary")
    fleetone_next_license_expiry = fields.Date(compute="_compute_fleetone_license_summary")
    fleetone_last_license_expiry = fields.Date(compute="_compute_fleetone_license_summary")
    fleetone_has_license = fields.Boolean(compute="_compute_fleetone_license_summary")
    fleetone_has_expired_license = fields.Boolean(compute="_compute_fleetone_license_summary")
    fleetone_has_expiring_license = fields.Boolean(compute="_compute_fleetone_license_summary")
    fleetone_has_missing_attachment = fields.Boolean(compute="_compute_fleetone_license_summary")
    fleetone_primary_license_id = fields.Many2one(
        "fleetone.unit.license",
        compute="_compute_fleetone_license_summary",
    )
    fleetone_primary_license_status = fields.Selection(
        related="fleetone_primary_license_id.status",
        readonly=True,
        depends=['fleetone_license_ids', 'fleetone_license_ids.active', 'fleetone_license_ids.state', 'fleetone_license_ids.expiry_date', 'fleetone_license_ids.status', 'fleetone_license_ids.reminder_days', 'fleetone_license_ids.missing_attachment'],
    )
    fleetone_license_overall_status = fields.Selection(
        [
            ("none", "No Documents"),
            ("compliant", "Compliant"),
            ("warning", "Attention"),
            ("non_compliant", "Non-Compliant"),
        ],
        compute="_compute_fleetone_license_summary",
    )

    # Reclaimed addon #8 vehicle-license and permit handoff.
    vehicle_license_ids = fields.One2many(
        "fleetone.vehicle.license",
        "vehicle_id",
        string="Vehicle Licenses",
        readonly=True,
    )
    permit_ids = fields.One2many(
        "fleetone.permit",
        "vehicle_id",
        string="Permits",
        readonly=True,
    )
    vehicle_license_count = fields.Integer(compute="_compute_fleetone_license_cert_counts")
    permit_count = fields.Integer(compute="_compute_fleetone_license_cert_counts")
    total_license_cert_count = fields.Integer(compute="_compute_fleetone_license_cert_counts")
    expired_vehicle_license_count = fields.Integer(compute="_compute_fleetone_license_cert_counts")
    expiring_vehicle_license_count = fields.Integer(compute="_compute_fleetone_license_cert_counts")
    expired_permit_count = fields.Integer(compute="_compute_fleetone_license_cert_counts")
    expiring_permit_count = fields.Integer(compute="_compute_fleetone_license_cert_counts")
    has_expired_vehicle_documents = fields.Boolean(compute="_compute_fleetone_license_cert_counts")
    has_expiring_vehicle_documents = fields.Boolean(compute="_compute_fleetone_license_cert_counts")

    primary_vehicle_license_id = fields.Many2one(
        "fleetone.vehicle.license",
        compute="_compute_primary_vehicle_documents",
    )
    primary_vehicle_license_expiry_date = fields.Date(
        related="primary_vehicle_license_id.expiry_date",
        readonly=True,
        depends=['vehicle_license_ids', 'vehicle_license_ids.active', 'vehicle_license_ids.expiry_date'],
    )
    primary_permit_id = fields.Many2one(
        "fleetone.permit",
        compute="_compute_primary_vehicle_documents",
    )
    primary_permit_expiry_date = fields.Date(
        related="primary_permit_id.expiry_date",
        readonly=True,
        depends=['permit_ids', 'permit_ids.active', 'permit_ids.expiry_date'], string='Primary Permit Expiry',
    )

    fleetone_license_cert_status = fields.Selection(
        [
            ("no_record", "No Record"),
            ("compliant", "Compliant"),
            ("warning", "Warning"),
            ("non_compliant", "Non-Compliant"),
        ],
        compute="_compute_fleetone_license_cert_status",
    )
    is_vehicle_document_compliant = fields.Boolean(
        compute="_compute_fleetone_license_cert_status"
    )
    fleetone_license_cert_note = fields.Char(
        compute="_compute_fleetone_license_cert_status"
    )

    def _compute_fleetone_vehicle_master_alias(self):
        for vehicle in self:
            vehicle.fleetone_vehicle_master_id = vehicle

    def _unit_document_records(self):
        self.ensure_one()
        return self.env["fleetone.unit.license"].search([("vehicle_id", "=", self.id)])

    @api.depends('fleetone_license_ids', 'fleetone_license_ids.active', 'fleetone_license_ids.state', 'fleetone_license_ids.expiry_date', 'fleetone_license_ids.status', 'fleetone_license_ids.reminder_days', 'fleetone_license_ids.missing_attachment')
    def _compute_fleetone_license_summary(self):
        for vehicle in self:
            records = vehicle._unit_document_records()
            active_records = records.filtered(lambda r: r.active and r.state not in ("cancel",))
            expired = active_records.filtered("is_expired")
            expiring = active_records.filtered("is_expiring_soon")
            missing = active_records.filtered("missing_attachment")
            dates = sorted([d for d in active_records.mapped("expiry_date") if d])
            primary = (
                expired.sorted(key=lambda r: (r.expiry_date or date.max, r.id))[:1]
                or expiring.sorted(key=lambda r: (r.expiry_date or date.max, r.id))[:1]
                or active_records.sorted(key=lambda r: (r.expiry_date or date.max, r.id))[:1]
            )

            vehicle.fleetone_license_count = len(records)
            vehicle.fleetone_active_license_count = len(active_records)
            vehicle.fleetone_expired_license_count = len(expired)
            vehicle.fleetone_expiring_license_count = len(expiring)
            vehicle.fleetone_missing_attachment_count = len(missing)
            vehicle.fleetone_next_license_expiry = dates[0] if dates else False
            vehicle.fleetone_last_license_expiry = dates[-1] if dates else False
            vehicle.fleetone_has_license = bool(records)
            vehicle.fleetone_has_expired_license = bool(expired)
            vehicle.fleetone_has_expiring_license = bool(expiring)
            vehicle.fleetone_has_missing_attachment = bool(missing)
            vehicle.fleetone_primary_license_id = primary[:1].id if primary else False

            if not records:
                status = "none"
            elif expired or missing:
                status = "non_compliant"
            elif expiring:
                status = "warning"
            else:
                status = "compliant"
            vehicle.fleetone_license_overall_status = status

    def _compute_fleetone_license_cert_counts(self):
        VehicleLicense = self.env["fleetone.vehicle.license"]
        Permit = self.env["fleetone.permit"]
        for vehicle in self:
            vehicle_licenses = VehicleLicense.search([("vehicle_id", "=", vehicle.id)])
            permits = Permit.search([("vehicle_id", "=", vehicle.id)])

            expired_licenses = vehicle_licenses.filtered(lambda r: r.expiry_status == "expired")
            expiring_licenses = vehicle_licenses.filtered(lambda r: r.expiry_status == "expiring")
            expired_permits = permits.filtered(lambda r: r.expiry_status == "expired")
            expiring_permits = permits.filtered(lambda r: r.expiry_status == "expiring")

            vehicle.vehicle_license_count = len(vehicle_licenses)
            vehicle.permit_count = len(permits)
            vehicle.total_license_cert_count = len(vehicle_licenses) + len(permits)
            vehicle.expired_vehicle_license_count = len(expired_licenses)
            vehicle.expiring_vehicle_license_count = len(expiring_licenses)
            vehicle.expired_permit_count = len(expired_permits)
            vehicle.expiring_permit_count = len(expiring_permits)
            vehicle.has_expired_vehicle_documents = bool(expired_licenses or expired_permits)
            vehicle.has_expiring_vehicle_documents = bool(expiring_licenses or expiring_permits)

    @api.depends("vehicle_license_ids", "vehicle_license_ids.active", "vehicle_license_ids.expiry_date", "permit_ids", "permit_ids.active", "permit_ids.expiry_date")
    def _compute_primary_vehicle_documents(self):
        VehicleLicense = self.env["fleetone.vehicle.license"]
        Permit = self.env["fleetone.permit"]
        for vehicle in self:
            license_records = VehicleLicense.search(
                [("vehicle_id", "=", vehicle.id), ("active", "=", True)],
                order="expiry_date asc, id desc",
            )
            permit_records = Permit.search(
                [("vehicle_id", "=", vehicle.id), ("active", "=", True)],
                order="expiry_date asc, id desc",
            )
            vehicle.primary_vehicle_license_id = license_records[:1]
            vehicle.primary_permit_id = permit_records[:1]

    def _compute_fleetone_license_cert_status(self):
        for vehicle in self:
            vehicle._compute_fleetone_license_cert_counts()
            if not vehicle.total_license_cert_count:
                status = "no_record"
                note = _("No Unit License / Permit records.")
            elif vehicle.has_expired_vehicle_documents:
                status = "non_compliant"
                note = _("One or more Unit documents are expired.")
            elif vehicle.has_expiring_vehicle_documents:
                status = "warning"
                note = _("One or more Unit documents are approaching expiry.")
            else:
                status = "compliant"
                note = _("Current Unit document register has no expiry exception.")
            vehicle.fleetone_license_cert_status = status
            vehicle.is_vehicle_document_compliant = status == "compliant"
            vehicle.fleetone_license_cert_note = note

    def action_open_fleetone_vehicle_master(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("FleetOne Unit"),
            "res_model": "fleet.vehicle",
            "res_id": self.id,
            "view_mode": "form",
            "target": "current",
        }

    def _unit_document_action(self, title, domain):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": title,
            "res_model": "fleetone.unit.license",
            "view_mode": "list,form",
            "domain": [("vehicle_id", "=", self.id)] + list(domain),
            "context": {"default_vehicle_id": self.id},
        }

    def action_open_fleetone_licenses(self):
        return self._unit_document_action(_("Unit Licenses & Permits"), [])

    def action_open_fleetone_expired_licenses(self):
        return self._unit_document_action(_("Expired Unit Documents"), [("is_expired", "=", True)])

    def action_open_fleetone_expiring_licenses(self):
        return self._unit_document_action(_("Expiring Unit Documents"), [("is_expiring_soon", "=", True)])

    def action_open_fleetone_missing_attachment_licenses(self):
        self.ensure_one()
        records = self._unit_document_records().filtered("missing_attachment")
        return self._unit_document_action(_("Missing Document Evidence"), [("id", "in", records.ids)])

    def action_create_fleetone_license(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("New Vehicle License"),
            "res_model": "fleetone.vehicle.license",
            "view_mode": "form",
            "target": "current",
            "context": {"default_vehicle_id": self.id},
        }

    def action_open_primary_fleetone_license(self):
        self.ensure_one()
        if not self.fleetone_primary_license_id:
            return False
        return self.fleetone_primary_license_id.action_open_specialized_record()

    def action_schedule_fleetone_license_renewal(self):
        self.ensure_one()
        if not self.fleetone_primary_license_id:
            raise UserError(_("No Unit License / Permit is available for renewal."))
        return self.fleetone_primary_license_id.action_open_renewal_wizard()

    def action_view_vehicle_licenses(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Vehicle Licenses"),
            "res_model": "fleetone.vehicle.license",
            "view_mode": "list,form",
            "domain": [("vehicle_id", "=", self.id)],
            "context": {"default_vehicle_id": self.id},
        }

    def action_view_permits(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Permits"),
            "res_model": "fleetone.permit",
            "view_mode": "list,form",
            "domain": [("vehicle_id", "=", self.id)],
            "context": {"default_vehicle_id": self.id},
        }

    def action_create_vehicle_license(self):
        return self.action_create_fleetone_license()

    def action_create_permit(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("New Permit"),
            "res_model": "fleetone.permit",
            "view_mode": "form",
            "target": "current",
            "context": {"default_vehicle_id": self.id},
        }

    def action_open_primary_vehicle_license(self):
        self.ensure_one()
        if not self.primary_vehicle_license_id:
            return False
        return {
            "type": "ir.actions.act_window",
            "res_model": "fleetone.vehicle.license",
            "res_id": self.primary_vehicle_license_id.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_open_primary_permit(self):
        self.ensure_one()
        if not self.primary_permit_id:
            return False
        return {
            "type": "ir.actions.act_window",
            "res_model": "fleetone.permit",
            "res_id": self.primary_permit_id.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_sync_fleetone_vehicle_document_defaults(self):
        self.ensure_one()
        # Existing records intentionally keep their historical identity. This
        # action only refreshes computed summaries; it does not rewrite history.
        self._compute_fleetone_license_summary()
        self._compute_fleetone_license_cert_counts()
        self._compute_primary_vehicle_documents()
        self._compute_fleetone_license_cert_status()
        return True

