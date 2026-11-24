# -*- coding: utf-8 -*-
"""Enterprise lifecycle controls for serialized FleetOne components.

The original registry model remains the physical component master.  This file
contains the business operations that deliberately cannot be expressed as
ordinary field edits: receive, install, remove, replace, and scrap.
"""

from datetime import timedelta

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError


_INTERNAL_LIFECYCLE_CONTEXT = "_fleetone_component_lifecycle_internal"
_LIFECYCLE_FIELDS = {
    "state",
    "vehicle_id",
    "install_date",
    "remove_date",
    "install_note",
    "remove_note",
    "install_odometer_km",
    "remove_odometer_km",
    "install_hours",
    "remove_hours",
}
_IDENTITY_FIELDS = {"company_id", "template_id"}


class FleetOneComponentRegistryEnterprise(models.Model):
    _inherit = "fleetone.component.registry"

    meter_ids = fields.One2many(
        "fleetone.component.meter",
        "registry_id",
        string="Component Readings",
        help="Component-specific runtime/usage readings. Vehicle meter replacement/history remains owned by fleetone_meter.",
    )
    meter_count = fields.Integer(string="Reading Count", compute="_compute_meter_count")
    last_lifecycle_event_id = fields.Many2one(
        "fleetone.component.event",
        string="Last Lifecycle Event",
        compute="_compute_last_lifecycle_event",
        help="Latest immutable lifecycle evidence for this physical component.",
    )

    def _compute_meter_count(self):
        Meter = self.env["fleetone.component.meter"]
        for record in self:
            record.meter_count = Meter.search_count([("registry_id", "=", record.id)])

    def _compute_last_lifecycle_event(self):
        Event = self.env["fleetone.component.event"]
        for record in self:
            record.last_lifecycle_event_id = Event.search(
                [("registry_id", "=", record.id), ("event_type", "in", ["receive", "install", "remove", "replace", "scrap"])],
                order="event_date desc, id desc",
                limit=1,
            )

    # ------------------------------------------------------------------
    # Backend authorization helpers
    # ------------------------------------------------------------------
    def _require_component_installer(self):
        if not self.env.user.has_group("fleetone_component.group_fleetone_component_installer"):
            raise AccessError(_("Only a FleetOne Component Installer or Manager may execute component lifecycle operations."))

    def _require_component_manager(self):
        if not self.env.user.has_group("fleetone_component.group_fleetone_component_manager"):
            raise AccessError(_("Only a FleetOne Component Manager may execute this operation."))

    def _validate_managed_vehicle(self, vehicle):
        if not vehicle:
            raise ValidationError(_("A FleetOne Unit is required."))
        if not vehicle.fleetone_unit_id:
            raise ValidationError(_("The selected vehicle is not a managed FleetOne Unit because Unit ID is empty."))
        if vehicle.company_id != self.company_id:
            raise ValidationError(_("Component and Unit must belong to the same company."))
        if vehicle.fleetone_vehicle_lifecycle_state in {"retired", "sold"}:
            raise ValidationError(_("Components cannot be installed on a retired or sold Unit."))

    def _lifecycle_write(self, values):
        return self.with_context(**{_INTERNAL_LIFECYCLE_CONTEXT: True}).write(values)

    def _create_lifecycle_event(
        self,
        event_type,
        *,
        vehicle=False,
        event_date=False,
        odometer_km=0.0,
        hour_meter=0.0,
        summary=False,
        note=False,
        replaced_registry=False,
    ):
        self.ensure_one()
        values = {
            "company_id": self.company_id.id,
            "registry_id": self.id,
            "template_id": self.template_id.id,
            "vehicle_id": vehicle.id if vehicle else False,
            "event_date": event_date or fields.Datetime.now(),
            "event_type": event_type,
            "odometer_km": odometer_km or 0.0,
            "hour_meter": hour_meter or 0.0,
            "description": summary or dict(self.env["fleetone.component.event"]._fields["event_type"].selection).get(event_type),
            "note": note or False,
            "replaced_registry_id": replaced_registry.id if replaced_registry else False,
        }
        return self.env["fleetone.component.event"].with_context(
            **{_INTERNAL_LIFECYCLE_CONTEXT: True}
        ).create(values)

    # ------------------------------------------------------------------
    # Controlled lifecycle
    # ------------------------------------------------------------------
    def action_set_in_stock(self):
        self._require_component_installer()
        for record in self:
            if record.state not in {"draft", "removed"}:
                raise UserError(_("Only Draft or Removed components can be received into stock."))
            record._lifecycle_write({
                "state": "in_stock",
                "vehicle_id": False,
                "remove_date": False if record.state == "draft" else record.remove_date,
            })
            record._create_lifecycle_event(
                "receive",
                summary=_("Component received / available"),
            )
        return True

    def _action_install_component(self, vehicle, install_date=None, odometer_km=0.0, hour_meter=0.0, note=False):
        self.ensure_one()
        self._require_component_installer()
        self._validate_managed_vehicle(vehicle)
        if self.state not in {"in_stock", "removed"}:
            raise UserError(_("Only In Stock or Removed components can be installed."))
        install_date = install_date or fields.Date.context_today(self)
        values = {
            "state": "installed",
            "vehicle_id": vehicle.id,
            "install_date": install_date,
            "remove_date": False,
            "install_note": note or False,
            "remove_note": False,
            "install_odometer_km": odometer_km or 0.0,
            "remove_odometer_km": 0.0,
            "install_hours": hour_meter or 0.0,
            "remove_hours": 0.0,
        }
        if not self.warranty_start_date:
            values["warranty_start_date"] = install_date
        self._lifecycle_write(values)
        event = self._create_lifecycle_event(
            "install",
            vehicle=vehicle,
            event_date=fields.Datetime.now(),
            odometer_km=odometer_km,
            hour_meter=hour_meter,
            summary=_("Installed on %s") % vehicle.display_name,
            note=note,
        )
        return event

    def _action_remove_component(self, remove_date=None, odometer_km=0.0, hour_meter=0.0, reason=False, note=False):
        self.ensure_one()
        self._require_component_installer()
        if self.state != "installed" or not self.vehicle_id:
            raise UserError(_("Only an installed component can be removed."))
        vehicle = self.vehicle_id
        remove_date = remove_date or fields.Date.context_today(self)
        if self.install_date and remove_date < self.install_date:
            raise ValidationError(_("Removal date cannot be earlier than installation date."))
        if odometer_km and self.install_odometer_km and odometer_km < self.install_odometer_km:
            raise ValidationError(_("Removal odometer cannot be lower than installation odometer."))
        if hour_meter and self.install_hours and hour_meter < self.install_hours:
            raise ValidationError(_("Removal hour meter cannot be lower than installation hour meter."))
        detail = "\n".join([part for part in [reason and _("Reason: %s") % reason, note] if part])
        self._lifecycle_write({
            "state": "removed",
            "vehicle_id": False,
            "remove_date": remove_date,
            "remove_note": detail or False,
            "remove_odometer_km": odometer_km or 0.0,
            "remove_hours": hour_meter or 0.0,
        })
        event = self._create_lifecycle_event(
            "remove",
            vehicle=vehicle,
            odometer_km=odometer_km,
            hour_meter=hour_meter,
            summary=_("Removed from %s") % vehicle.display_name,
            note=detail,
        )
        return event

    def _action_replace_component(self, new_registry, event_date=None, odometer_km=0.0, hour_meter=0.0, reason=False, note=False):
        """Atomically remove this component and install its replacement."""
        self.ensure_one()
        new_registry.ensure_one()
        self._require_component_installer()
        if self.state != "installed" or not self.vehicle_id:
            raise UserError(_("The component being replaced must currently be installed."))
        if new_registry == self:
            raise ValidationError(_("A component cannot replace itself."))
        if new_registry.company_id != self.company_id:
            raise ValidationError(_("Old and replacement components must belong to the same company."))
        if new_registry.state not in {"in_stock", "removed"}:
            raise ValidationError(_("The replacement component must be In Stock or Removed."))
        if self.category_id and new_registry.category_id and self.category_id != new_registry.category_id:
            raise ValidationError(_("Replacement components must belong to the same component category."))
        vehicle = self.vehicle_id
        operation_date = event_date or fields.Date.context_today(self)
        details = "\n".join([part for part in [reason and _("Reason: %s") % reason, note] if part])

        self._action_remove_component(operation_date, odometer_km, hour_meter, reason, note)
        new_registry._action_install_component(vehicle, operation_date, odometer_km, hour_meter, note)
        self._create_lifecycle_event(
            "replace",
            vehicle=vehicle,
            odometer_km=odometer_km,
            hour_meter=hour_meter,
            summary=_("Replaced by %s") % new_registry.display_name,
            note=details,
            replaced_registry=new_registry,
        )
        new_registry._create_lifecycle_event(
            "replace",
            vehicle=vehicle,
            odometer_km=odometer_km,
            hour_meter=hour_meter,
            summary=_("Replaced %s") % self.display_name,
            note=details,
            replaced_registry=self,
        )
        return new_registry

    def action_mark_scrapped(self):
        self._require_component_manager()
        for record in self:
            if record.state == "installed":
                raise UserError(_("Remove the component from its Unit before scrapping it."))
            if record.state == "scrapped":
                continue
            record._lifecycle_write({"state": "scrapped", "vehicle_id": False})
            record._create_lifecycle_event("scrap", summary=_("Component scrapped / retired"))
        return True

    # ------------------------------------------------------------------
    # UI actions
    # ------------------------------------------------------------------
    def action_open_install_wizard(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Install Component"),
            "res_model": "fleetone.component.install.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {"default_registry_id": self.id},
        }

    def action_open_remove_wizard(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Remove Component"),
            "res_model": "fleetone.component.remove.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {"default_registry_id": self.id},
        }

    def action_open_replace_wizard(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Replace Component"),
            "res_model": "fleetone.component.replace.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {"default_old_registry_id": self.id},
        }

    def action_view_meters(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Component Readings"),
            "res_model": "fleetone.component.meter",
            "view_mode": "list,form",
            "domain": [("registry_id", "=", self.id)],
            "context": {"default_registry_id": self.id},
        }

    def action_new_meter_reading(self):
        self.ensure_one()
        self._require_component_installer()
        return {
            "type": "ir.actions.act_window",
            "name": _("New Component Reading"),
            "res_model": "fleetone.component.meter",
            "view_mode": "form",
            "target": "new",
            "context": {"default_registry_id": self.id},
        }

    # ------------------------------------------------------------------
    # Security and identity protection
    # ------------------------------------------------------------------
    def write(self, vals):
        internal = self.env.context.get(_INTERNAL_LIFECYCLE_CONTEXT)
        if not internal and _LIFECYCLE_FIELDS.intersection(vals):
            raise AccessError(_("Component lifecycle fields can only be changed by the Receive/Install/Remove/Replace/Scrap actions."))
        if not internal and _IDENTITY_FIELDS.intersection(vals):
            protected = self.filtered(lambda r: r.state != "draft" or r.event_count)
            if protected:
                raise AccessError(_("Company and Component Code/Template become immutable after the component enters lifecycle history."))
        return super().write(vals)

    def unlink(self):
        self._require_component_manager()
        blocked = self.filtered(lambda r: r.state != "draft" or r.event_count or r.meter_count or r.attachment_count)
        if blocked:
            raise UserError(_("Components with lifecycle, readings, or document history cannot be deleted. Archive them instead."))
        return super().unlink()

    # ------------------------------------------------------------------
    # Bounded component reminders. These do not implement Unit PM.
    # ------------------------------------------------------------------
    @api.model
    def _cron_warranty_expiry_reminder(self):
        activity_type = self.env.ref("fleetone_component.mail_activity_type_component_warranty_expiry", raise_if_not_found=False)
        if not activity_type:
            return 0
        today = fields.Date.context_today(self)
        horizon = today + timedelta(days=30)
        records = self.search([
            ("active", "=", True),
            ("warranty_end_date", "!=", False),
            ("warranty_end_date", ">=", today),
            ("warranty_end_date", "<=", horizon),
        ])
        created = 0
        for record in records:
            existing = record.activity_ids.filtered(
                lambda a: a.activity_type_id == activity_type and a.summary == _("Component warranty is approaching expiry")
            )
            if not existing:
                record.activity_schedule(
                    "fleetone_component.mail_activity_type_component_warranty_expiry",
                    date_deadline=record.warranty_end_date,
                    summary=_("Component warranty is approaching expiry"),
                    note=_("Review warranty coverage for %s before %s.") % (record.display_name, record.warranty_end_date),
                )
                created += 1
        return created

    @api.model
    def _cron_component_pm_reminder(self):
        """Preserve original component-service reminders without owning Unit PM.

        Only date-based component-template service policies are evaluated here.
        FleetOne Unit PM schedules/due logic remains owned by ``fleetone_pm``.
        """
        activity_type = self.env.ref("fleetone_component.mail_activity_type_component_pm_advance", raise_if_not_found=False)
        if not activity_type:
            return 0
        today = fields.Date.context_today(self)
        records = self.search([
            ("active", "=", True),
            ("state", "=", "installed"),
            ("template_id.pm_enabled", "=", True),
            ("template_id.pm_interval_type", "in", ["days", "mixed"]),
            ("template_id.pm_interval_days", ">", 0),
            ("install_date", "!=", False),
        ])
        created = 0
        for record in records:
            due_date = record.install_date + timedelta(days=record.template_id.pm_interval_days)
            advance = record.template_id.pm_due_advance_days or 0
            if today >= due_date - timedelta(days=advance) and today <= due_date:
                summary = _("Component service interval is approaching")
                existing = record.activity_ids.filtered(lambda a: a.activity_type_id == activity_type and a.summary == summary)
                if not existing:
                    record.activity_schedule(
                        "fleetone_component.mail_activity_type_component_pm_advance",
                        date_deadline=due_date,
                        summary=summary,
                        note=record.template_id.pm_notes or _("Component template service policy reached its advance window."),
                    )
                    created += 1
        return created

    def action_open_registry(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Component Registry"),
            "res_model": "fleetone.component.registry",
            "res_id": self.id,
            "view_mode": "form",
            "target": "current",
        }

    @api.model_create_multi
    def create(self, vals_list):
        if not self.env.context.get(_INTERNAL_LIFECYCLE_CONTEXT):
            for values in vals_list:
                requested_state = values.get("state")
                if values.get("vehicle_id") or requested_state not in (None, False, "draft"):
                    raise AccessError(_("New physical components must start in Draft. Use Receive and Install actions for lifecycle changes."))
                if any(values.get(field) for field in _LIFECYCLE_FIELDS - {"state", "vehicle_id"}):
                    raise AccessError(_("Lifecycle dates, readings, and notes are established by controlled lifecycle actions."))
        return super().create(vals_list)

    @api.constrains("company_id", "template_id", "vehicle_id")
    def _check_component_company_consistency(self):
        for record in self:
            if record.template_id.company_id and record.template_id.company_id != record.company_id:
                raise ValidationError(_("Component Registry and Component Template must belong to the same company or use a shared template."))
            if record.vehicle_id and record.vehicle_id.company_id != record.company_id:
                raise ValidationError(_("Installed component and Unit must belong to the same company."))

    @api.depends(
        "state",
        "install_odometer_km",
        "remove_odometer_km",
        "install_hours",
        "remove_hours",
        "current_vehicle_odometer_km",
        "meter_ids.value",
        "meter_ids.meter_type",
        "meter_ids.reading_date",
    )
    def _compute_usage(self):
        for record in self:
            if record.install_odometer_km:
                end_km = record.current_vehicle_odometer_km if record.state == "installed" else record.remove_odometer_km
                record.usage_km = max(0.0, (end_km or 0.0) - record.install_odometer_km)
            else:
                record.usage_km = 0.0

            if not record.install_hours:
                record.usage_hours = 0.0
                continue
            if record.state in {"removed", "scrapped"}:
                end_hours = record.remove_hours or 0.0
            else:
                readings = record.meter_ids.filtered(
                    lambda reading: reading.meter_type in {"hours", "engine_hours", "runtime"}
                ).sorted(key=lambda reading: (reading.reading_date or fields.Datetime.now(), reading.id), reverse=True)
                end_hours = readings[:1].value if readings else record.install_hours
            record.usage_hours = max(0.0, (end_hours or 0.0) - record.install_hours)

    @api.depends(
        "warranty_start_date",
        "warranty_end_date",
        "warranty_limit_km",
        "warranty_limit_hours",
        "usage_km",
        "usage_hours",
        "warranty_policy_id.expiry_rule",
    )
    def _compute_warranty_status(self):
        today = fields.Date.context_today(self)
        global_rule = self.env["ir.config_parameter"].sudo().get_param(
            "fleetone_component.warranty_expiry_rule", "any"
        )
        for record in self:
            checks = {}
            if record.warranty_end_date:
                checks["date"] = today > record.warranty_end_date
            if record.warranty_limit_km:
                checks["km"] = record.usage_km >= record.warranty_limit_km
            if record.warranty_limit_hours:
                checks["hours"] = record.usage_hours >= record.warranty_limit_hours
            if not checks:
                record.warranty_status = "unknown"
                record.warranty_expiry_reason = False
                continue

            rule = record.warranty_policy_id.expiry_rule or global_rule or "any"
            if rule == "all":
                expired = all(checks.values())
            elif rule == "date_only":
                expired = checks.get("date", False)
            elif rule == "km_only":
                expired = checks.get("km", False)
            elif rule == "hours_only":
                expired = checks.get("hours", False)
            else:
                expired = any(checks.values())
            reasons = [name for name, failed in checks.items() if failed]
            record.warranty_status = "expired" if expired else "in_warranty"
            record.warranty_expiry_reason = ",".join(reasons) if expired else False




