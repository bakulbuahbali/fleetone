



# -*- coding: utf-8 -*-
"""FleetOne Vehicle / Unit Master enterprise controls.

The canonical operational Unit record remains Odoo's ``fleet.vehicle``.
FleetOne Base already owns the broad FleetWise-style foundation fields; this
addon adds vehicle-specific control, lifecycle, partner/vendor context, photo
navigation, controlled Unit-ID renumbering, and predecessor integration.
"""

import re

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError


_UNIT_ID_RE = re.compile(r"^[A-Z0-9][A-Z0-9._/-]{0,11}$")
_INTERNAL_WRITE_TOKEN = object()


class FleetVehicle(models.Model):
    _name = 'fleet.vehicle'
    _inherit = ["fleet.vehicle", "fleetone.security.audit.mixin"]

    # ------------------------------------------------------------------
    # Vehicle-owned Unit Master attributes
    # ------------------------------------------------------------------
    fleetone_unit_type = fields.Selection(
        [
            ("vehicle", "Vehicle"),
            ("equipment", "Equipment"),
            ("fixed_asset", "Fixed / Stationary Asset"),
        ],
        string="Unit Type",
        default="vehicle",
        required=True,
        tracking=True,
        copy=False,
        help=(
            "FleetWise-style Unit classification. This distinguishes road vehicles, "
            "mobile equipment, and fixed/stationary assets without creating a second master."
        ),
    )
    fleetone_vehicle_condition_id = fields.Many2one(
        "fleetone.vehicle.condition",
        string="Condition Code",
        ondelete="restrict",
        tracking=True,
        domain="[('company_id', 'in', [False, company_id]), ('active', '=', True)]",
        help="Current physical condition of the Unit.",
    )
    fleetone_vehicle_serial_number = fields.Char(
        string="Equipment Serial Number",
        tracking=True,
        help="Optional serial number when the equipment serial is distinct from VIN/SN.",
    )
    fleetone_in_service_date = fields.Date(
        string="In Service Date",
        tracking=True,
        help="Date the Unit entered operational service.",
    )
    fleetone_out_of_service_date = fields.Date(
        string="Out of Service Date",
        tracking=True,
        help="Most recent date the Unit was taken out of service.",
    )
    fleetone_front_tire_size = fields.Char(
        string="Front Tire Size",
        tracking=True,
    )
    fleetone_rear_tire_size = fields.Char(
        string="Rear Tire Size",
        tracking=True,
    )
    fleetone_tire_configuration = fields.Char(
        string="Tire / Axle Configuration",
        tracking=True,
        help="Human-readable tire and axle configuration used by fleet operations.",
    )

    # Partner roles stay on res.partner; no second partner master is created.
    fleetone_vehicle_owner_id = fields.Many2one(
        "res.partner", string="Owner", tracking=True, ondelete="restrict",
        domain="[('is_company', '=', True)]",
    )
    fleetone_vehicle_operator_id = fields.Many2one(
        "res.partner", string="Operator", tracking=True, ondelete="restrict",
        domain="[('is_company', '=', True)]",
    )
    fleetone_vehicle_lessor_id = fields.Many2one(
        "res.partner", string="Lessor", tracking=True, ondelete="restrict",
        domain="[('is_company', '=', True)]",
    )
    fleetone_vehicle_insurer_id = fields.Many2one(
        "res.partner", string="Insurer", tracking=True, ondelete="restrict",
        domain="[('is_company', '=', True)]",
        help="Summary insurer only; policy/claim workflow belongs to fleetone_insurance.",
    )
    fleetone_acquisition_vendor_id = fields.Many2one(
        "fleetone.vendor",
        string="Acquisition Vendor",
        tracking=True,
        ondelete="restrict",
        domain="[('company_id', '=', company_id), ('active', '=', True), ('is_vehicle_supplier', '=', True)]",
        help="FleetOne vendor profile that supplied this Unit.",
    )

    # Controlled lifecycle is distinct from configurable Unit Status Code.
    fleetone_vehicle_lifecycle_state = fields.Selection(
        [
            ("draft", "Draft"),
            ("active", "In Service"),
            ("out_of_service", "Out of Service"),
            ("retired", "Retired"),
            ("sold", "Sold / Disposed"),
        ],
        string="Lifecycle",
        default="draft",
        required=True,
        tracking=True,
        copy=False,
        help=(
            "Controlled lifecycle phase. Unit Status Code remains the configurable "
            "reporting/operational status from FleetOne Base."
        ),
    )
    fleetone_vehicle_lifecycle_note = fields.Text(
        string="Lifecycle Note",
        tracking=True,
    )

    # ------------------------------------------------------------------
    # Vehicle-owned relations and enterprise smart-button helpers
    # ------------------------------------------------------------------
    fleetone_picture_ids = fields.One2many(
        "fleetone.vehicle.picture", "vehicle_id", string="Unit Pictures"
    )
    fleetone_picture_count = fields.Integer(compute="_compute_fleetone_vehicle_counts")
    fleetone_attachment_count = fields.Integer(compute="_compute_fleetone_vehicle_counts")
    fleetone_cost_analytics_count = fields.Integer(compute="_compute_fleetone_vehicle_counts")
    fleetone_security_audit_count = fields.Integer(compute="_compute_fleetone_vehicle_counts")

    # Only these fields are owned by this addon and require FleetOne Manager
    # authority for ordinary writes. Base-owned fields retain Base ownership.
    _FLEETONE_VEHICLE_MANAGER_FIELDS = frozenset({
        "fleetone_unit_type",
        "fleetone_vehicle_condition_id",
        "fleetone_vehicle_serial_number",
        "fleetone_in_service_date",
        "fleetone_out_of_service_date",
        "fleetone_front_tire_size",
        "fleetone_rear_tire_size",
        "fleetone_tire_configuration",
        "fleetone_expected_gph_min",
        "fleetone_expected_gph_max",
        "fleetone_vehicle_owner_id",
        "fleetone_vehicle_operator_id",
        "fleetone_vehicle_lessor_id",
        "fleetone_vehicle_insurer_id",
        "fleetone_acquisition_vendor_id",
        "fleetone_vehicle_lifecycle_note",
    })


    # Base owns these fields, but once the Vehicle addon is installed they form
    # the controlled FleetOne Unit Master surface.  Guarding them here prevents
    # a plain Odoo Fleet Manager (without FleetOne Manager) from changing
    # FleetOne master data through RPC/import while keeping ownership in Base.
    _FLEETONE_BASE_UNIT_MASTER_FIELDS = frozenset({
        "fleetone_unit_id",
        "fleetone_class_id",
        "fleetone_status_id",
        "fleetone_department_id",
        "fleetone_location_id",
        "fleetone_customer_id",
        "fleetone_purchase_vendor_id",
        "fleetone_pm_group_id",
        "fleetone_cost_code_id",
        "fleetone_tax_code_id",
        "fleetone_terms_code_id",
        "fleetone_price_level_id",
        "fleetone_gvw",
        "fleetone_empty_weight",
        "fleetone_length",
        "fleetone_width",
        "fleetone_height",
        "fleetone_axle_count",
        "fleetone_primary_meter_type",
        "fleetone_hour_meter",
        "fleetone_other_meter",
        "fleetone_tank_capacity",
        "fleetone_expected_mpg_min",
        "fleetone_expected_mpg_max",
        "fleetone_highway_tax_code_id",
        "fleetone_highway_tax_logging",
        "fleetone_purchase_date",
        "fleetone_purchase_price",
        "fleetone_purchase_odometer",
        "fleetone_disposal_date",
        "fleetone_disposal_price",
        "fleetone_disposal_odometer",
        "fleetone_disposal_reason",
        "fleetone_insured_value",
        "fleetone_insurance_expiry",
        "fleetone_warranty_start",
        "fleetone_warranty_end",
        "fleetone_warranty_notes",
        "fleetone_standard_warranty_start",
        "fleetone_standard_warranty_end",
        "fleetone_standard_warranty_odometer_limit",
        "fleetone_standard_warranty_hour_limit",
        "fleetone_standard_warranty_reference",
        "fleetone_standard_warranty_terms",
        "fleetone_extended_warranty_start",
        "fleetone_extended_warranty_end",
        "fleetone_extended_warranty_odometer_limit",
        "fleetone_extended_warranty_hour_limit",
        "fleetone_extended_warranty_reference",
        "fleetone_extended_warranty_terms",
        "fleetone_udf_unit_1",
        "fleetone_udf_unit_2",
        "fleetone_udf_unit_3",
        "fleetone_udf_unit_4",
        "fleetone_udf_unit_5",
        "fleetone_udf_unit_6",
        "fleetone_udf_unit_7",
        "fleetone_udf_unit_8",
        "fleetone_udf_unit_9",
        "fleetone_internal_notes",
    })

    _FLEETONE_CONTROLLED_CREATE_FIELDS = (
        _FLEETONE_BASE_UNIT_MASTER_FIELDS
        | _FLEETONE_VEHICLE_MANAGER_FIELDS
        | frozenset({"fleetone_vehicle_lifecycle_state"})
    )

    # Native Odoo fields that become part of the controlled Unit Master once
    # a FleetOne Unit ID exists. They remain normal Odoo Fleet fields for
    # unmanaged vehicles, preserving coexistence with standard Fleet usage.
    _FLEETONE_NATIVE_UNIT_MASTER_FIELDS = frozenset({
        "model_id",
        "license_plate",
        "vin_sn",
        "model_year",
        "category_id",
        "color",
        "fuel_type",
        "transmission",
        "seats",
        "doors",
        "manager_id",
    })

    # ------------------------------------------------------------------
    # Security helpers
    # ------------------------------------------------------------------
    def _fleetone_vehicle_require_manager(self):
        if not self.env.user.has_group("fleetone_base.group_fleetone_manager"):
            raise AccessError(_("FleetOne Manager access is required for Unit Master changes."))
        return True

    def _fleetone_vehicle_internal_write(self, values):
        """Perform a protected lifecycle/identity update with an unforgeable token."""
        return self.with_context(_fleetone_vehicle_internal_token=_INTERNAL_WRITE_TOKEN).write(values)

    def _fleetone_vehicle_is_internal_write(self):
        return self.env.context.get("_fleetone_vehicle_internal_token") is _INTERNAL_WRITE_TOKEN

    # ------------------------------------------------------------------
    # ORM integrity and mutation guards
    # ------------------------------------------------------------------
    @api.model
    def _fleetone_vehicle_default_native_model(self):
        """Return the neutral native model used for Unit-ID-only creation.

        Odoo requires ``fleet.vehicle.model_id`` while FleetWise treats Unit ID
        as the only business-required Unit Master value.  The neutral model is
        a compatibility bridge inside Odoo's own Fleet model hierarchy; it is
        not a second FleetOne manufacturer/model master.
        """
        return self.env.ref(
            "fleetone_vehicle.fleetone_vehicle_model_unspecified",
            raise_if_not_found=False,
        )

    @api.model_create_multi
    def create(self, vals_list):
        master_action = bool(self.env.context.get("fleetone_vehicle_master_action"))

        # ORM defaults can be injected through ``default_*`` context keys.
        # Evaluate controlled defaults explicitly before calling super() so a
        # standard Fleet caller cannot smuggle FleetOne master values in later.
        controlled_context_defaults = {
            key[8:]
            for key, value in self.env.context.items()
            if key.startswith("default_")
            and key[8:] in self._FLEETONE_CONTROLLED_CREATE_FIELDS
            and value not in (False, None, "")
        }

        clean_vals = []
        for source_vals in vals_list:
            vals = dict(source_vals)
            controlled_values = set(vals) & self._FLEETONE_CONTROLLED_CREATE_FIELDS
            if master_action or controlled_values or controlled_context_defaults:
                self._fleetone_vehicle_require_manager()
            if master_action and not (vals.get("fleetone_unit_id") or self.env.context.get("default_fleetone_unit_id") or "").strip():
                raise ValidationError(_("Unit ID is required when creating a Unit from FleetOne."))

            # FleetWise Unit Master allows Unit ID as the only required
            # business input. Odoo's fleet.vehicle requires model_id, so the
            # FleetOne master action supplies a neutral native Odoo Fleet model
            # only when neither vals nor context already provides a real model.
            if master_action and not (vals.get("model_id") or self.env.context.get("default_model_id")):
                native_model = self._fleetone_vehicle_default_native_model()
                if not native_model:
                    raise ValidationError(_(
                        "FleetOne's neutral native Vehicle Model is missing. "
                        "Upgrade fleetone_vehicle to restore required master data."
                    ))
                vals["model_id"] = native_model.id

            if vals.get("fleetone_unit_id"):
                vals["fleetone_unit_id"] = vals["fleetone_unit_id"].strip().upper()
            clean_vals.append(vals)
        records = super().create(clean_vals)
        records._fleetone_vehicle_sync_acquisition_vendor_partner()
        return records

    def write(self, vals):
        vals = dict(vals)
        internal = self._fleetone_vehicle_is_internal_write()

        if "fleetone_unit_id" in vals and not internal:
            current_ids = {rec.fleetone_unit_id or "" for rec in self}
            new_value = (vals.get("fleetone_unit_id") or "").strip().upper()
            if any(current != new_value for current in current_ids):
                raise UserError(_("Use the Change Unit ID action; direct Unit ID editing is blocked."))

        if "fleetone_vehicle_lifecycle_state" in vals and not internal:
            if any(rec.fleetone_vehicle_lifecycle_state != vals.get("fleetone_vehicle_lifecycle_state") for rec in self):
                raise UserError(_("Use the lifecycle action buttons; direct lifecycle editing is blocked."))

        controlled_master_fields = self._FLEETONE_BASE_UNIT_MASTER_FIELDS | self._FLEETONE_VEHICLE_MANAGER_FIELDS
        if not internal and (set(vals) & controlled_master_fields):
            self._fleetone_vehicle_require_manager()

        managed_units = self.filtered("fleetone_unit_id")
        native_master_changes = set(vals) & self._FLEETONE_NATIVE_UNIT_MASTER_FIELDS
        if not internal and managed_units and native_master_changes:
            self._fleetone_vehicle_require_manager()

        if not internal and managed_units and "company_id" in vals:
            new_company_id = vals.get("company_id") or False
            if any(record.company_id.id != new_company_id for record in managed_units):
                raise UserError(_(
                    "Changing company on an existing FleetOne Unit is not allowed by ordinary editing. "
                    "Use a dedicated controlled transfer process when that business requirement is implemented."
                ))

        if not internal and managed_units and "active" in vals:
            self._fleetone_vehicle_require_manager()
            if vals.get("active") is False and any(
                record.fleetone_vehicle_lifecycle_state not in {"retired", "sold"}
                for record in managed_units
            ):
                raise ValidationError(_(
                    "Retire or mark the FleetOne Unit sold before archiving it. "
                    "Archiving must not bypass the controlled lifecycle."
                ))

        if vals.get("fleetone_unit_id"):
            vals["fleetone_unit_id"] = vals["fleetone_unit_id"].strip().upper()

        result = super().write(vals)
        if "fleetone_acquisition_vendor_id" in vals:
            self._fleetone_vehicle_sync_acquisition_vendor_partner()
        return result

    def unlink(self):
        """Protect FleetOne Unit history from destructive deletion.

        Standard unmanaged Odoo Fleet vehicles keep their native deletion
        behavior. Once a Unit ID is assigned, retirement/sale plus optional
        archive is the supported lifecycle; deleting the database identity is
        intentionally blocked for every interactive role.
        """
        if self.filtered("fleetone_unit_id"):
            raise UserError(_(
                "FleetOne managed Units cannot be deleted. "
                "Use Retire or Mark Sold and keep the Unit for historical reporting."
            ))
        return super().unlink()

    def copy(self, default=None):
        """Copy safely without duplicating a FleetOne business identity.

        Plain Odoo Fleet vehicles remain copyable by normal Fleet permissions.
        A managed FleetOne Unit is deliberately copied as an unmanaged draft and
        therefore requires FleetOne Manager authority through ``create()``.
        """
        self.ensure_one()
        defaults = dict(default or {})
        if self.fleetone_unit_id:
            defaults.setdefault("fleetone_unit_id", False)
            defaults.setdefault("fleetone_unit_type", "vehicle")
            defaults.setdefault("fleetone_vehicle_lifecycle_state", "draft")
            defaults.setdefault("fleetone_in_service_date", False)
            defaults.setdefault("fleetone_out_of_service_date", False)
            defaults.setdefault("fleetone_acquisition_vendor_id", False)
            defaults.setdefault("fleetone_vehicle_lifecycle_note", False)
        return super().copy(defaults)

    @api.constrains("fleetone_unit_id")
    def _check_fleetone_vehicle_unit_id_character_set(self):
        for record in self:
            unit_id = (record.fleetone_unit_id or "").strip().upper()
            if unit_id and not _UNIT_ID_RE.fullmatch(unit_id):
                raise ValidationError(_(
                    "Unit ID must be 1-12 characters using A-Z, 0-9, dot, underscore, slash, or hyphen."
                ))

    @api.constrains("fleetone_in_service_date", "fleetone_out_of_service_date", "fleetone_disposal_date")
    def _check_fleetone_vehicle_lifecycle_dates(self):
        for record in self:
            if (
                record.fleetone_in_service_date
                and record.fleetone_out_of_service_date
                and record.fleetone_out_of_service_date < record.fleetone_in_service_date
            ):
                raise ValidationError(_("Out of Service Date cannot be earlier than In Service Date."))
            if (
                record.fleetone_in_service_date
                and record.fleetone_disposal_date
                and record.fleetone_disposal_date < record.fleetone_in_service_date
            ):
                raise ValidationError(_("Disposal Date cannot be earlier than In Service Date."))

    @api.constrains("fleetone_vehicle_condition_id", "company_id")
    def _check_fleetone_vehicle_condition_company(self):
        for record in self:
            condition = record.fleetone_vehicle_condition_id
            if condition.company_id and condition.company_id != record.company_id:
                raise ValidationError(_("Condition Code must be shared or belong to the Unit company."))

    @api.constrains("fleetone_acquisition_vendor_id", "company_id")
    def _check_fleetone_vehicle_vendor_company(self):
        for record in self:
            vendor = record.fleetone_acquisition_vendor_id
            if vendor and vendor.company_id != record.company_id:
                raise ValidationError(_("Acquisition Vendor must belong to the Unit company."))
            if vendor and not vendor.is_vehicle_supplier:
                raise ValidationError(_("Acquisition Vendor must be marked as a Vehicle/Asset Supplier."))

    @api.onchange("fleetone_acquisition_vendor_id")
    def _onchange_fleetone_acquisition_vendor_id(self):
        for record in self:
            if record.fleetone_acquisition_vendor_id:
                record.fleetone_purchase_vendor_id = record.fleetone_acquisition_vendor_id.partner_id

    def _fleetone_vehicle_sync_acquisition_vendor_partner(self):
        for record in self:
            vendor = record.fleetone_acquisition_vendor_id
            target_partner = vendor.partner_id if vendor else False
            if record.fleetone_purchase_vendor_id != target_partner:
                # Base owns fleetone_purchase_vendor_id; this sync only keeps the
                # predecessor Vendor profile and Base partner reference aligned.
                super(FleetVehicle, record).write({
                    "fleetone_purchase_vendor_id": target_partner.id if target_partner else False,
                })
        return True

    # ------------------------------------------------------------------
    # Lifecycle actions - real business transitions, manager controlled
    # ------------------------------------------------------------------
    def _fleetone_vehicle_find_status(self, category):
        self.ensure_one()
        return self.env["fleetone.unit.status"].search(
            [
                ("status_category", "=", category),
                "|",
                ("company_id", "=", self.company_id.id),
                ("company_id", "=", False),
            ],
            order="company_id desc, sequence, id",
            limit=1,
        )

    def _fleetone_vehicle_apply_transition(self, target_state, status_category, note=None):
        self._fleetone_vehicle_require_manager()
        today = fields.Date.context_today(self)
        for record in self:
            if not record.fleetone_unit_id:
                raise ValidationError(_("A FleetOne Unit ID is required before lifecycle activation."))
            if (
                target_state == "active"
                and record.fleetone_vehicle_condition_id
                and record.fleetone_vehicle_condition_id.blocks_operation
            ):
                raise ValidationError(_(
                    "This Condition Code blocks operation. Change the condition before putting the Unit in service."
                ))
            values = {"fleetone_vehicle_lifecycle_state": target_state}
            if note is not None:
                values["fleetone_vehicle_lifecycle_note"] = note
            if target_state == "active":
                values["fleetone_in_service_date"] = record.fleetone_in_service_date or today
                values["fleetone_out_of_service_date"] = False
            elif target_state == "out_of_service":
                values["fleetone_out_of_service_date"] = today
            elif target_state in {"retired", "sold"}:
                values["fleetone_out_of_service_date"] = record.fleetone_out_of_service_date or today
                values["fleetone_disposal_date"] = record.fleetone_disposal_date or today

            status = record._fleetone_vehicle_find_status(status_category)
            if status:
                values["fleetone_status_id"] = status.id

            old_state = record.fleetone_vehicle_lifecycle_state
            record._fleetone_vehicle_internal_write(values)
            record.message_post(body=_("FleetOne lifecycle changed from %s to %s.") % (old_state, target_state))
            record._log_security_event(
                name="FleetOne Unit lifecycle changed",
                event_type="config_change",
                severity="medium",
                summary=_("Unit lifecycle transition"),
                old_values={"lifecycle": old_state},
                new_values={"lifecycle": target_state},
            )
        return True

    def action_fleetone_put_in_service(self):
        return self._fleetone_vehicle_apply_transition("active", "active")

    def action_fleetone_out_of_service(self):
        return self._fleetone_vehicle_apply_transition("out_of_service", "out_of_service")

    def action_fleetone_retire(self):
        return self._fleetone_vehicle_apply_transition("retired", "out_of_service")

    def action_fleetone_mark_sold(self):
        return self._fleetone_vehicle_apply_transition("sold", "sold")

    def action_fleetone_reactivate(self):
        return self._fleetone_vehicle_apply_transition("active", "active")

    # ------------------------------------------------------------------
    # Controlled Unit ID action used only by the wizard
    # ------------------------------------------------------------------
    def _fleetone_after_unit_id_change(self, old_unit_id, new_unit_id, reason):
        """Stable downstream hook for snapshot/projection owners.

        Later addons (Maintenance History, Recall, etc.) may override this
        method and refresh their own current-ID projections without Vehicle
        writing into immutable predecessor tables directly.
        """
        return True

    def fleetone_change_unit_id(self, new_unit_id, reason):
        self.ensure_one()
        self._fleetone_vehicle_require_manager()
        old_unit_id = self.fleetone_unit_id or ""
        new_unit_id = (new_unit_id or "").strip().upper()
        reason = (reason or "").strip()

        if not new_unit_id:
            raise ValidationError(_("New Unit ID is required."))
        if not _UNIT_ID_RE.fullmatch(new_unit_id):
            raise ValidationError(_("New Unit ID does not match the FleetOne Unit ID format."))
        if old_unit_id and new_unit_id == old_unit_id:
            raise ValidationError(_("New Unit ID must be different from the current Unit ID."))
        if not reason:
            raise ValidationError(_("Reason is required for an audited Unit ID change."))

        duplicate = self.search_count([
            ("id", "!=", self.id),
            ("company_id", "=", self.company_id.id),
            ("fleetone_unit_id", "=", new_unit_id),
        ])
        if duplicate:
            raise ValidationError(_("Unit ID must be unique per company."))

        self._fleetone_vehicle_internal_write({"fleetone_unit_id": new_unit_id})
        self._fleetone_after_unit_id_change(old_unit_id, new_unit_id, reason)
        if old_unit_id:
            message = _("Unit ID changed from %s to %s. Reason: %s") % (old_unit_id, new_unit_id, reason)
            event_name = "FleetOne Unit ID changed"
        else:
            message = _("FleetOne Unit ID assigned: %s. Reason: %s") % (new_unit_id, reason)
            event_name = "FleetOne Unit ID assigned"
        self.message_post(body=message)
        self._log_security_event(
            name=event_name,
            event_type="config_change",
            severity="high",
            summary=_("Controlled Unit ID renumber"),
            details=reason,
            old_values={"fleetone_unit_id": old_unit_id},
            new_values={"fleetone_unit_id": new_unit_id},
        )
        return True

    # ------------------------------------------------------------------
    # Smart-button counts and navigation
    # ------------------------------------------------------------------
    def _compute_fleetone_vehicle_counts(self):
        Picture = self.env["fleetone.vehicle.picture"]
        Attachment = self.env["ir.attachment"]
        Cost = self.env["fleetone.cost.analytics"]
        Audit = self.env["fleetone.security.audit.log"]
        can_cost = any(self.env.user.has_group(xmlid) for xmlid in (
            "fleetone_cost.group_fleetone_cost_user",
            "fleetone_cost.group_fleetone_cost_manager",
            "fleetone_cost.group_fleetone_cost_admin",
        ))
        can_audit = any(self.env.user.has_group(xmlid) for xmlid in (
            "fleetone_security.group_fleetone_security_auditor",
            "fleetone_security.group_fleetone_security_manager",
            "fleetone_security.group_fleetone_security_admin",
        ))
        can_picture = Picture.has_access("read")
        for record in self:
            record.fleetone_picture_count = (Picture.search_count([("vehicle_id", "=", record.id)]) if can_picture else 0)
            record.fleetone_attachment_count = Attachment.search_count([
                ("res_model", "=", "fleet.vehicle"), ("res_id", "=", record.id)
            ])
            record.fleetone_cost_analytics_count = (
                Cost.search_count([("vehicle_id", "=", record.id)]) if can_cost else 0
            )
            record.fleetone_security_audit_count = (
                Audit.search_count([
                    ("target_model", "=", "fleet.vehicle"),
                    ("target_res_id", "=", record.id),
                ]) if can_audit else 0
            )

    def action_fleetone_open_pictures(self):
        self.ensure_one()
        action = self.env["ir.actions.actions"]._for_xml_id("fleetone_vehicle.action_fleetone_vehicle_picture")
        action["domain"] = [("vehicle_id", "=", self.id)]
        action["context"] = {"default_vehicle_id": self.id}
        return action

    def action_fleetone_open_attachments(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Unit Files"),
            "res_model": "ir.attachment",
            "view_mode": "list,form",
            "domain": [("res_model", "=", "fleet.vehicle"), ("res_id", "=", self.id)],
            "context": {"default_res_model": "fleet.vehicle", "default_res_id": self.id},
        }

    def action_fleetone_open_cost_analytics(self):
        self.ensure_one()
        action = self.env["ir.actions.actions"]._for_xml_id("fleetone_cost.action_fleetone_cost_analytics")
        action["domain"] = [("vehicle_id", "=", self.id)]
        return action

    def action_fleetone_open_security_audit(self):
        self.ensure_one()
        if not any(self.env.user.has_group(xmlid) for xmlid in (
            "fleetone_security.group_fleetone_security_auditor",
            "fleetone_security.group_fleetone_security_manager",
            "fleetone_security.group_fleetone_security_admin",
        )):
            raise AccessError(_("FleetOne Security audit access is required."))
        return {
            "type": "ir.actions.act_window",
            "name": _("Unit Security Audit"),
            "res_model": "fleetone.security.audit.log",
            "view_mode": "list,form",
            "domain": [("target_model", "=", "fleet.vehicle"), ("target_res_id", "=", self.id)],
            "context": {"create": False, "edit": False, "delete": False},
        }





