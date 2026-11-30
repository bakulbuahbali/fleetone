# -*- coding: utf-8 -*-
"""Registered QueryOne bridge for a *bounded* FleetOne AD-03 demo dataset.

No SQL write, no sudo, no arbitrary method dispatch, no direct stage/lifecycle
write. Every stage/lifecycle change goes through the FleetOne governance wizard.
"""

from odoo import _, models
from odoo.exceptions import AccessError, UserError, ValidationError


# (unit ID, plate, brand, model, class code, unit type,
#  condition, department, location, PM group, target lifecycle)
UNITS = (
    ("FO-TRK-001", "B 7101 KXA", "Hino", "500", "HD", "vehicle", "GOOD", "OPS", "YARD", "B", "active"),
    ("FO-TRK-002", "B 7102 KXA", "Isuzu", "GIGA", "HD", "vehicle", "EXCELLENT", "OPS", "YARD", "B", "active"),
    ("FO-TRK-003", "B 7103 KXA", "Mitsubishi Fuso", "Fighter", "HD", "vehicle", "GOOD", "OPS", "YARD", "B", "active"),
    ("FO-TRK-004", "B 7104 KXA", "Volvo", "FM", "HD", "vehicle", "GOOD", "OPS", "SITE", "B", "active"),
    ("FO-VAN-005", "B 7105 KXA", "Toyota", "Hiace", "LD", "vehicle", "EXCELLENT", "OPS", "YARD", "A", "active"),
    ("FO-PKP-006", "B 7106 KXA", "Toyota", "Hilux", "LD", "vehicle", "GOOD", "OPS", "YARD", "A", "active"),
    ("FO-TRL-007", "B 7107 KXA", "Trailer", "Flatbed Trailer", "TRL", "vehicle", "FAIR", "MNT", "WS", "INSP", "out_of_service"),
    ("FO-EQP-008", "EQP-008", "Equipment", "Wheel Loader", "EQP", "equipment", "FAIR", "OPS", "SITE", "INSP", "draft"),
)

STAGE_CODES = ("new_request", "to_order", "ordered", "registered")
COLUMNS = [
    {"name": label, "type_code": "char"}
    for label in ("Unit ID", "License Plate", "Make / Model", "Class", "Condition", "Lifecycle", "Location", "Action")
]


def _plate_key(value):
    return "".join((value or "").upper().split())


class QueryOneAd03HandlerRegistry(models.AbstractModel):
    _inherit = "queryone.handler.registry"

    def _get_handlers(self):
        handlers = super()._get_handlers()
        handlers.update({
            "fleetone.ad03.vehicle_seed_v1": {
                "model": "fleetone.queryone.ad03.builder",
                "method": "_queryone_handler_seed_ad03_vehicle_list",
                "risk_level": "medium",
                # Never enable reset for fleet.vehicle: managed records are
                # deliberately non-deletable under FleetOne governance.
                "reset_safe": False,
            },
        })
        return handlers


class FleetOneAd03Builder(models.AbstractModel):
    _name = "fleetone.queryone.ad03.builder"
    _description = "FleetOne AD03 Registered Demo Data Builder"

    def _queryone_handler_seed_ad03_vehicle_list(self, *, parameters, preview, max_rows):
        """QueryOne-approved entry point; idempotent, company scoped, fail closed."""
        self._check_authority(parameters)
        if int(max_rows) < len(UNITS):
            raise UserError(_("QueryOne row limit must be at least 8 for AD-03."))

        refs = self._preflight()
        if not preview:
            # Serialize edits to existing records and re-read before enriching.
            existing = self.env["fleet.vehicle"].browse(sorted(v.id for v in refs["existing"].values()))
            if existing:
                existing._fleetone_lock_identity()
                existing.invalidate_recordset()
            refs = self._preflight()
        if preview:
            rows = []
            for item in UNITS:
                vehicle = refs["existing"].get(item[0])
                if vehicle:
                    vals = self._missing_values(vehicle, item, refs)
                    rows.append(self._actual_row(vehicle, self._result_action(vehicle, item, refs, "FILL EMPTY" if vals else "REUSE")))
                else:
                    rows.append(self._display_row(item, "CREATE (planned)"))
            return {
                "affected_rows": 0,
                "row_count": len(rows),
                "columns": COLUMNS,
                "rows": rows,
                "message": _("AD-03 PREVIEW ONLY: %(new)s to create, %(reuse)s to reuse; no data written.")
                % {"new": sum(not refs["existing"].get(item[0]) for item in UNITS),
                   "reuse": sum(bool(refs["existing"].get(item[0])) for item in UNITS)},
            }

        provenance = []
        affected = 0
        brand_cache = {}
        model_cache = {}
        vehicles = []
        for item in UNITS:
            unit_id, plate, brand_name, model_name, cls, unit_type, condition, department, location, pm, lifecycle = item
            existing = refs["existing"].get(unit_id)
            if existing:
                vehicle = existing
                vals = self._missing_values(vehicle, item, refs)
                if vals:
                    vehicle.write(vals)
                    affected += 1
                action = self._result_action(vehicle, item, refs, "ENRICHED" if vals else "REUSED")
                provenance.append(self._provenance("fleet.vehicle", vehicle, f"FOAD03:C{self.env.company.id}:VEH:{unit_id}", "updated" if vals else "reused"))
            else:
                brand = brand_cache.get(brand_name)
                if not brand:
                    brand, made = self._brand(brand_name)
                    brand_cache[brand_name] = brand
                    if made:
                        affected += 1
                        provenance.append(self._provenance("fleet.vehicle.model.brand", brand,
                                                            f"FOAD03:C{self.env.company.id}:BRAND:{brand_name}", "created"))
                model_key = (brand_name, model_name)
                model = model_cache.get(model_key)
                if not model:
                    model, made = self._vehicle_model(brand, model_name)
                    model_cache[model_key] = model
                    if made:
                        affected += 1
                        provenance.append(self._provenance("fleet.vehicle.model", model,
                                                            f"FOAD03:C{self.env.company.id}:MODEL:{brand_name}:{model_name}", "created"))

                values = {
                    "company_id": self.env.company.id,
                    "model_id": model.id,
                    "state_id": refs["stages"]["new_request"].id,
                    "license_plate": plate,
                    "fleetone_unit_id": unit_id,
                    "fleetone_unit_type": unit_type,
                    "fleetone_class_id": refs["class"][cls].id,
                    "fleetone_vehicle_condition_id": refs["condition"][condition].id,
                    "fleetone_department_id": refs["department"][department].id,
                    "fleetone_location_id": refs["location"][location].id,
                    "fleetone_pm_group_id": refs["pm"][pm].id,
                    "fleetone_primary_meter_type": "hours" if unit_type == "equipment" else "odometer",
                    "fleetone_internal_notes": "FO-AD-03 / 2026-11-24. Synthetic training data.",
                }
                vehicle = self.env["fleet.vehicle"].with_context(
                    fleetone_vehicle_master_action=True
                ).create(values)
                if lifecycle != "draft":
                    self._onboard_and_transition(vehicle, refs["stages"], lifecycle)
                affected += 1
                provenance.append(self._provenance("fleet.vehicle", vehicle,
                                                    f"FOAD03:C{self.env.company.id}:VEH:{unit_id}", "created"))
                action = "CREATED"
            vehicles.append(self._actual_row(vehicle, action))

            if affected > max_rows:
                raise UserError(_("QueryOne affected-row limit reached; operation rolled back."))

        return {
            "affected_rows": affected,
            "row_count": len(vehicles),
            "columns": COLUMNS,
            "rows": vehicles,
            "message": _("AD-03 complete: 8 vehicles available. %(count)s affected business records; existing nonempty values preserved. Review differences in Action.")
            % {"count": affected},
            "provenance": provenance,
        }

    def _check_authority(self, parameters):
        if parameters:
            raise ValidationError(_("AD-03 does not accept user-defined parameters."))
        if not self.env.user.has_group("fleetone_base.group_fleetone_manager"):
            raise AccessError(_("FleetOne Manager rights are required to create governed Units."))
        if not self.env.user.has_group("queryone.group_queryone_operator"):
            raise AccessError(_("QueryOne Operator rights are required."))
        # Additional safeguard independent of QueryOne's core production gate.
        runtime = self.env["queryone.policy.service"]._environment()
        if runtime not in {"demo", "test", "development"}:
            raise AccessError(_("AD-03 seed is demo-only. Set QueryOne environment to Demo, Test or Development on an isolated demo database."))
        self.env["fleet.vehicle"].check_access("create")
        self.env["fleet.vehicle"].check_access("read")
        self.env["fleet.vehicle.state"].check_access("read")
        self.env["fleet.vehicle.model.brand"].check_access("read")
        self.env["fleet.vehicle.model"].check_access("read")

    def _preflight(self):
        """Check dependencies, target company, collisions before the first write."""
        company = self.env.company
        if not company:
            raise ValidationError(_("Select a demo company before running AD-03."))

        stages = {}
        Stage = self.env["fleet.vehicle.state"]
        for code in STAGE_CODES:
            stage = Stage.search([("fleetone_stage_code", "=", code)], order="id", limit=1)
            if not stage:
                raise UserError(_("Fleet stage '%s' is not mapped. Repair native stage mapping in fleetone_vehicle first.") % code)
            stages[code] = stage

        reference_specs = {
            "class": ("fleetone.class.code", {"HD", "LD", "TRL", "EQP"}),
            "condition": ("fleetone.vehicle.condition", {"GOOD", "EXCELLENT", "FAIR"}),
            "department": ("fleetone.department", {"OPS", "MNT"}),
            "location": ("fleetone.location", {"YARD", "SITE", "WS"}),
            "pm": ("fleetone.pm.group", {"A", "B", "INSP"}),
        }
        refs = {"stages": stages}
        for label, (model, codes) in reference_specs.items():
            selection = {}
            Master = self.env[model]
            for code in sorted(codes):
                # Prefer company-specific records, else FleetOne shared seeds.
                matches = Master.search([("code", "=", code), ("active", "=", True), ("company_id", "=", company.id)], limit=2)
                if not matches:
                    matches = Master.search([("code", "=", code), ("active", "=", True), ("company_id", "=", False)], limit=2)
                if len(matches) > 1:
                    raise UserError(_("Ambiguous reference master %s / %s") % (model, code))
                if not matches:
                    raise UserError(_("Missing FleetOne %(model)s code %(code)s; install/upgrade fleetone_base or fleetone_vehicle seeds.")
                                    % {"model": model, "code": code})
                if label == "condition" and matches.blocks_operation and code in {"GOOD", "EXCELLENT"}:
                    raise UserError(_("Vehicle condition '%s' blocks operation. Correct the condition master before running AD-03.") % code)
                selection[code] = matches
            refs[label] = selection

        Vehicle = self.env["fleet.vehicle"].with_context(active_test=False)
        existing_by_unit = {}
        for item in UNITS:
            unit_id = item[0]
            found = Vehicle.search([
                ("company_id", "=", company.id),
                ("fleetone_unit_id", "=", unit_id),
            ], limit=2)
            if len(found) > 1:
                raise ValidationError(_("Duplicate Unit ID detected: %s. Stop and repair the database first.") % unit_id)
            if found:
                self._verify_existing(found, item, refs)
                existing_by_unit[unit_id] = found

        # A proposed plate is relevant only for a missing record or a blank plate.
        # Existing customized plates are never compared with dataset defaults.
        target_plates = {_plate_key(item[1]): item[0] for item in UNITS
                         if not existing_by_unit.get(item[0]) or not existing_by_unit[item[0]].license_plate}
        for record in Vehicle.search([("company_id", "=", company.id), ("license_plate", "!=", False)]):
            other = target_plates.get(_plate_key(record.license_plate))
            if other and record.fleetone_unit_id != other:
                raise ValidationError(_("Proposed plate %(plate)s is already used by vehicle ID %(id)s; no changes saved.")
                                      % {"plate": record.license_plate, "id": record.id})

        refs["existing"] = existing_by_unit
        return refs

    def _verify_existing(self, vehicle, item, refs):
        """Unit ID + company identify the record. Protect terminal and archived units."""
        if not vehicle.active or vehicle.fleetone_vehicle_lifecycle_state in {"sold", "retired"}:
            raise UserError(_("Existing unit %s is archived, retired or sold; no automatic reactivation or replacement.") % item[0])
        if vehicle.fleetone_unit_type != item[5]:
            raise UserError(_("Existing unit %s has a different unit type; check identity before reuse.") % item[0])
        if vehicle.fleetone_vehicle_lifecycle_state == "active" and (
            vehicle.state_id.fleetone_stage_code != "registered" or vehicle.fleetone_vehicle_condition_id.blocks_operation
        ):
            raise UserError(_("Existing active unit %s has inconsistent stage or blocking condition; review governance.") % item[0])

    @staticmethod
    def _master_targets(item, refs):
        return {"fleetone_class_id": refs["class"][item[4]],
                "fleetone_vehicle_condition_id": refs["condition"][item[6]],
                "fleetone_department_id": refs["department"][item[7]],
                "fleetone_location_id": refs["location"][item[8]],
                "fleetone_pm_group_id": refs["pm"][item[9]]}

    def _missing_values(self, vehicle, item, refs):
        vals = {field: target.id for field, target in self._master_targets(item, refs).items() if not vehicle[field]}
        # The governance owner explicitly permits first-time plate entry via ORM.
        if not vehicle.license_plate:
            vals["license_plate"] = item[1]
        return vals

    def _result_action(self, vehicle, item, refs, action):
        differences = [field for field, target in self._master_targets(item, refs).items()
                       if vehicle[field] and vehicle[field] != target]
        if vehicle.fleetone_vehicle_lifecycle_state != item[10]:
            differences.append("lifecycle (preserved; target %s)" % item[10])
        if vehicle.state_id.fleetone_stage_code != ("new_request" if item[10] == "draft" else "registered"):
            differences.append("stage")
        if (vehicle.model_id.brand_id.name or "").casefold() != item[2].casefold() or (vehicle.model_id.name or "").casefold() != item[3].casefold():
            differences.append("model")
        return action + ("; preserved differences: " + ", ".join(differences) if differences else "")

    @staticmethod
    def _actual_row(vehicle, action):
        return [vehicle.fleetone_unit_id, vehicle.license_plate or "-",
                "%s %s" % (vehicle.model_id.brand_id.name or "", vehicle.model_id.name or ""),
                vehicle.fleetone_class_id.code or "-", vehicle.fleetone_vehicle_condition_id.code or "-",
                vehicle.fleetone_vehicle_lifecycle_state, vehicle.fleetone_location_id.code or "-", action]

    @staticmethod
    def _provenance(model_name, rec, external_key, ownership):
        return {"model_name": model_name, "res_id": rec.id,
                "external_key": external_key, "ownership_type": ownership,
                "note": "FO-AD-03 isolated FleetOne demo"}

    def _brand(self, name):
        Brand = self.env["fleet.vehicle.model.brand"]
        brand = Brand.search([("name", "=ilike", name)], order="id", limit=1)
        if brand:
            return brand, False
        Brand.check_access("create")
        return Brand.create({"name": name}), True

    def _vehicle_model(self, brand, name):
        Model = self.env["fleet.vehicle.model"]
        record = Model.with_context(active_test=False).search([
            ("name", "=ilike", name), ("brand_id", "=", brand.id)
        ], order="id", limit=1)
        if record:
            if not record.active:
                raise UserError(_("Vehicle model %(brand)s %(name)s is archived; activate it through the FleetOne master UI first.")
                                % {"brand": brand.name, "name": name})
            return record, False
        Model.check_access("create")
        return Model.create({"name": name, "brand_id": brand.id, "active": True}), True

    def _onboard_and_transition(self, vehicle, stages, target_lifecycle):
        Wizard = self.env["fleetone.vehicle.governance.wizard"]
        for code in STAGE_CODES[1:]:
            wizard = Wizard.create({
                "vehicle_id": vehicle.id,
                "operation": "stage",
                "target_state_id": stages[code].id,
                "reason": "FO-AD-03 demo onboarding / synthetic evidence",
                "reference": "FO-AD03-" + code.upper(),
                "correction": False,
            })
            wizard.action_confirm()

        for lifecycle in (("active", "out_of_service") if target_lifecycle == "out_of_service" else ("active",)):
            wizard = Wizard.create({
                "vehicle_id": vehicle.id,
                "operation": "lifecycle",
                "target_lifecycle": lifecycle,
                "reason": "FO-AD-03 governed demo lifecycle; fictional unit",
                "reference": "FO-AD03-" + lifecycle.upper(),
                "confirmed": True,
                "emergency": False,
            })
            wizard.action_confirm()
        if vehicle.fleetone_vehicle_lifecycle_state != target_lifecycle:
            raise ValidationError(_("AD-03 lifecycle verification failed for %s") % vehicle.fleetone_unit_id)

    @staticmethod
    def _display_row(item, action):
        unit_id, plate, brand, model, cls, unit_type, condition, department, location, pm, lifecycle = item
        return [unit_id, plate, f"{brand} {model}", cls, condition, lifecycle, location, action]
