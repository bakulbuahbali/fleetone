



# -*- coding: utf-8 -*-
"""FleetWise-style pre/post-trip inspection entry and posted history."""

import math
from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError

from .common import internal_context, is_internal_trip_operation, require_trip_user, require_trip_viewer


class FleetOneTripInspection(models.Model):
    _name = "fleetone.trip.inspection"
    _description = "FleetOne Trip Inspection"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "inspection_datetime desc, id desc"

    name = fields.Char(string="Inspection No.", required=True, default="New", copy=False, readonly=True, index=True)
    trip_id = fields.Many2one("fleetone.trip", ondelete="restrict", index=True, tracking=True)
    company_id = fields.Many2one("res.company", required=True, default=lambda self: self.env.company, index=True)
    vehicle_id = fields.Many2one("fleet.vehicle", required=True, index=True, ondelete="restrict")
    driver_id = fields.Many2one("fleetone.driver", index=True, ondelete="restrict")
    employee_id = fields.Many2one(related="driver_id.employee_id", store=True, readonly=True)
    inspection_type = fields.Selection([("pretrip", "Pre-Trip"), ("posttrip", "Post-Trip")], required=True, default="pretrip", index=True, tracking=True)
    template_id = fields.Many2one(
        "fleetone.trip.inspection.template",
        ondelete="restrict",
        tracking=True,
        domain="[('active', '=', True), '|', ('company_id', '=', False), ('company_id', '=', company_id)]",
    )
    inspection_datetime = fields.Datetime(required=True, default=fields.Datetime.now, index=True, tracking=True)
    odometer = fields.Float(digits=(16, 3), tracking=True)
    hour_meter = fields.Float(digits=(16, 3), tracking=True)
    state = fields.Selection([("draft", "Draft"), ("posted", "Posted")], default="draft", required=True, readonly=True, copy=False, index=True, tracking=True)
    passed = fields.Boolean(compute="_compute_result", store=True, index=True)
    failed_count = fields.Integer(compute="_compute_result", store=True)
    unchecked_required_count = fields.Integer(compute="_compute_result", store=True)
    comment = fields.Text(tracking=True)
    inspect_employee_id = fields.Many2one("hr.employee", string="Inspector / Employee", ondelete="restrict")
    post_odometer = fields.Boolean(string="Post Odometer", default=False)
    post_hour_meter = fields.Boolean(string="Post Hour Meter", default=False)
    other_meter = fields.Float(digits=(16, 3))
    post_other_meter = fields.Boolean(string="Post Other Meter", default=False)
    meter_reading_ids = fields.Many2many("fleetone.vehicle.meter.line", "fo_trip_inspection_meter_rel", "inspection_id", "reading_id", readonly=True, copy=False)

    posted_by_id = fields.Many2one("res.users", readonly=True, copy=False)
    posted_at = fields.Datetime(readonly=True, copy=False)
    line_ids = fields.One2many("fleetone.trip.inspection.line", "inspection_id", copy=True)
    tickler_count = fields.Integer(compute="_compute_tickler_count")

    _uniq_trip_inspection_name_company = models.Constraint(
        "UNIQUE(name, company_id)",
        "Trip Inspection number must be unique per company.",
    )

    @api.depends("line_ids.result", "line_ids.required")
    def _compute_result(self):
        for inspection in self:
            failed = inspection.line_ids.filtered(lambda line: line.result == "fail")
            unchecked = inspection.line_ids.filtered(lambda line: line.required and line.result == "unchecked")
            inspection.failed_count = len(failed)
            inspection.unchecked_required_count = len(unchecked)
            inspection.passed = bool(inspection.line_ids) and not failed and not unchecked

    @api.depends("line_ids.tickler_id")
    def _compute_tickler_count(self):
        for inspection in self:
            inspection.tickler_count = len(inspection.line_ids.mapped("tickler_id"))

    @api.model_create_multi
    def create(self, vals_list):
        require_trip_user(self.env)
        prepared = []
        for incoming in vals_list:
            vals = dict(incoming)
            trip = self.env["fleetone.trip"].browse(vals.get("trip_id")).exists()
            if trip:
                vals["vehicle_id"] = trip.vehicle_id.id
                vals["company_id"] = trip.company_id.id
                vals["driver_id"] = trip.driver_id.id or False
            else:
                vehicle = self.env["fleet.vehicle"].browse(vals.get("vehicle_id")).exists()
                if not vehicle:
                    raise ValidationError(_("Select a Unit for standalone inspection."))
                vals.setdefault("company_id", vehicle.company_id.id)
            if {"meter_reading_ids", "posted_by_id", "posted_at"}.intersection(vals):
                raise AccessError(_("Inspection posting evidence is workflow-controlled."))
            if vals.get("state", "draft") != "draft":
                raise AccessError(_("Trip Inspections must be created in Draft."))
            if vals.get("name", "New") == "New":
                vals["name"] = self.env["ir.sequence"].next_by_code("fleetone.trip.inspection") or "New"
            prepared.append(vals)
        records = super().create(prepared)
        for record in records:
            record._load_template_lines_if_needed()
            if record.trip_id:
                record.trip_id._create_event("inspection", _("%s inspection created.") % dict(record._fields["inspection_type"].selection).get(record.inspection_type), inspection=record)
        return records

    def write(self, vals):
        internal = is_internal_trip_operation(self.env)
        if not internal:
            require_trip_user(self.env)
            protected = {"state", "posted_by_id", "posted_at", "trip_id", "company_id", "vehicle_id", "driver_id", "meter_reading_ids"}
            if protected.intersection(vals):
                raise AccessError(_("Inspection lifecycle/identity fields are controlled by workflow actions."))
            if any(record.state == "posted" for record in self):
                raise AccessError(_("Posted Trip Inspections are immutable."))
        return super().write(vals)

    def unlink(self):
        require_trip_user(self.env)
        if any(record.state != "draft" for record in self):
            raise UserError(_("Only Draft Trip Inspections can be deleted."))
        return super().unlink()

    def _internal_write(self, vals):
        return self.with_context(**internal_context()).write(vals)

    def _load_template_lines_if_needed(self):
        for inspection in self:
            if inspection.line_ids:
                continue
            template = inspection.template_id
            if not template:
                template = self.env["fleetone.trip.inspection.template"].search(
                    [
                        ("active", "=", True),
                        ("inspection_type", "in", (inspection.inspection_type, "both")),
                        "|", ("company_id", "=", inspection.company_id.id), ("company_id", "=", False),
                    ],
                    order="company_id desc, id",
                    limit=1,
                )
                if template:
                    inspection.template_id = template.id
            if not template:
                continue
            commands = []
            for item in template.line_ids:
                commands.append((0, 0, {
                    "sequence": item.sequence,
                    "template_line_id": item.id,
                    "name": item.name,
                    "category": item.category,
                    "required": item.required,
                    "repair_code_id": item.repair_code_id.id if item.repair_code_id else False,
                }))
            inspection.with_context(**internal_context()).write({"line_ids": commands})
        return True

    def action_reload_template(self):
        require_trip_user(self.env)
        for inspection in self:
            if inspection.state != "draft":
                raise UserError(_("Only Draft inspections can reload a template."))
            if inspection.line_ids.filtered(lambda line: line.result != "unchecked" or line.comment):
                raise UserError(_("Clear entered inspection results before reloading the template."))
            inspection.line_ids.unlink()
            inspection._load_template_lines_if_needed()
        return True

    def action_post(self):
        require_trip_user(self.env)
        self.check_access("write")
        for inspection in self.sorted("id"):
            self.env.cr.execute("SELECT pg_advisory_xact_lock(hashtext(%s), %s)", ("fleetone.inspection", inspection.id))
            inspection.invalidate_recordset()
            if inspection.state == "posted":
                continue
            if not inspection.line_ids:
                raise ValidationError(_("Add inspection items before posting."))
            unchecked_required = inspection.line_ids.filtered(lambda line: line.required and line.result == "unchecked")
            if unchecked_required:
                raise ValidationError(_("All required inspection items must be checked before posting."))
            inspection._post_meter_evidence()
            inspection._internal_write({"state": "posted", "posted_by_id": self.env.user.id, "posted_at": fields.Datetime.now()})
            if inspection.trip_id:
                inspection.trip_id._create_event(
                "inspection",
                _("%(type)s inspection posted: %(result)s", type=dict(inspection._fields["inspection_type"].selection).get(inspection.inspection_type), result=_("PASS") if inspection.passed else _("FAIL")),
                inspection=inspection,
            )
        return True

    @api.constrains("odometer", "hour_meter", "other_meter")
    def _check_inspection_values(self):
        for rec in self:
            if any(not math.isfinite(v) or v < 0 for v in (rec.odometer, rec.hour_meter, rec.other_meter)):
                raise ValidationError(_("Inspection meter values must be finite and non-negative."))

    @api.constrains("vehicle_id", "company_id", "driver_id", "inspect_employee_id", "trip_id")
    def _check_inspection_company(self):
        for record in self:
            if record.vehicle_id.company_id != record.company_id:
                raise ValidationError(_("Inspection Unit and company must match."))
            for related in (record.driver_id, record.inspect_employee_id):
                if related and related.company_id and related.company_id != record.company_id:
                    raise ValidationError(_("Inspection employee/profile belongs to another company."))
            if record.trip_id and (record.trip_id.vehicle_id != record.vehicle_id or record.trip_id.company_id != record.company_id):
                raise ValidationError(_("Inspection Unit must match its Trip."))

    @api.onchange("trip_id")
    def _onchange_trip_identity(self):
        for rec in self:
            if rec.trip_id:
                rec.vehicle_id = rec.trip_id.vehicle_id
                rec.driver_id = rec.trip_id.driver_id
                rec.company_id = rec.trip_id.company_id

    def _post_meter_evidence(self):
        self.ensure_one()
        readings = self.env["fleetone.vehicle.meter.line"]
        for types, enabled, value in ((("odometer",), self.post_odometer, self.odometer),
                                      (("hours",), self.post_hour_meter, self.hour_meter),
                                      (("other", "cycles"), self.post_other_meter, self.other_meter)):
            if not enabled:
                continue
            meters = self.env["fleetone.vehicle.meter"].search([
                ("vehicle_id", "=", self.vehicle_id.id), ("meter_type", "in", types),
                ("active", "=", True), ("state", "=", "active")])
            if len(meters) != 1:
                raise ValidationError(_("Inspection requires exactly one active meter for each selected dimension."))
            lifetime = value
            if meters.meter_type == "odometer" and meters.uom != self.vehicle_id.odometer_unit:
                lifetime = lifetime / 1.609344 if meters.uom == "miles" else lifetime * 1.609344
            physical = lifetime - meters.reading_offset
            readings |= self.env["fleetone.vehicle.meter"].create_reading_from_source(
                self.vehicle_id, physical, reading_date=self.inspection_datetime, source="trip", reference=self.name,
                meter=meters, source_model=self._name, source_res_id=self.id, post=True)
        if readings:
            self._internal_write({"meter_reading_ids": [(4, row.id) for row in readings]})
        return True

    def action_create_ticklers(self):
        require_trip_user(self.env)
        failed = self.mapped("line_ids").filtered(lambda line: line.result == "fail" and not line.tickler_id)
        for line in failed:
            if line.repair_code_id:
                line.action_create_tickler()
        missing = failed.filtered(lambda line: not line.repair_code_id)
        if missing:
            raise ValidationError(_("Some failed inspection items do not have a Repair Code; assign one before creating Ticklers."))
        return True

    def action_open_ticklers(self):
        self.ensure_one()
        require_trip_viewer(self.env)
        return {"type": "ir.actions.act_window", "name": _("Inspection Ticklers"), "res_model": "fleetone.vehicle.tickler", "view_mode": "list,form", "domain": [("trip_inspection_id", "=", self.id)]}

    def action_open_trip(self):
        self.ensure_one()
        require_trip_viewer(self.env)
        if not self.trip_id:
            return False
        return {"type": "ir.actions.act_window", "name": _("Trip"), "res_model": "fleetone.trip", "res_id": self.trip_id.id, "view_mode": "form", "target": "current"}




