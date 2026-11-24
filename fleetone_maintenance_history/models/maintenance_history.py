# -*- coding: utf-8 -*-
"""Enterprise read model for FleetWise-style Maintenance History.

The Repair Order remains the transactional owner.  This addon builds a protected,
search-friendly snapshot so users can review a Unit's repair orders, repair codes,
labor/vendor evidence, parts, cost, meters and Workshop execution without turning
Maintenance History into a second repair engine.
"""

from dateutil.relativedelta import relativedelta

from odoo import Command, api, fields, models, _
from odoo.exceptions import AccessError, UserError

from .common import _MH_INTERNAL_TOKEN, is_internal_write, require_mh_manager


_REPAIR_STATES = [
    ("draft", "Draft"),
    ("open", "Open"),
    ("in_progress", "In Progress"),
    ("waiting_parts", "Waiting Parts"),
    ("waiting_vendor", "Waiting Vendor"),
    ("ready_to_close", "Ready to Close"),
    ("closed", "Closed"),
    ("cancelled", "Cancelled"),
]

_WORKSHOP_STATES = [
    ("draft", "Draft"),
    ("planned", "Planned"),
    ("ready", "Ready"),
    ("in_progress", "In Progress"),
    ("qa", "Quality Check"),
    ("done", "Completed"),
    ("cancelled", "Cancelled"),
]


class FleetOneMaintenanceHistory(models.Model):
    _name = "fleetone.maintenance.history"
    _description = "FleetOne Maintenance History"
    _order = "scheduled_datetime desc, id desc"
    _rec_name = "name"

    name = fields.Char(string="Repair Order", required=True, readonly=True, index=True)
    repair_order_id = fields.Many2one(
        "fleetone.repair.order",
        string="Source Repair Order",
        required=True,
        readonly=True,
        ondelete="cascade",
        index=True,
    )
    company_id = fields.Many2one("res.company", required=True, readonly=True, index=True)
    vehicle_id = fields.Many2one("fleet.vehicle", string="Unit", required=True, readonly=True, index=True)
    unit_id_snapshot = fields.Char(string="Unit ID at Event", readonly=True, index=True)
    current_unit_id = fields.Char(related="vehicle_id.fleetone_unit_id", store=True, readonly=True, index=True)
    license_plate_snapshot = fields.Char(string="License Plate", readonly=True)
    vehicle_model_snapshot = fields.Char(string="Vehicle Model", readonly=True)

    repair_state = fields.Selection(_REPAIR_STATES, string="Repair Status", readonly=True, index=True)
    repair_type = fields.Selection(
        [("inside", "Inside Repair"), ("outside", "Outside Vendor Repair")],
        readonly=True,
        index=True,
    )
    scheduled_datetime = fields.Datetime(string="Scheduled / Opened", readonly=True, index=True)
    completed_datetime = fields.Datetime(string="Completed", readonly=True, index=True)
    open_date = fields.Datetime(readonly=True, index=True)
    close_date = fields.Datetime(readonly=True, index=True)
    legacy_elapsed_hours = fields.Float(readonly=True, string="Legacy Elapsed Hours (not actual downtime)")
    downtime_recorded = fields.Boolean(related="repair_order_id.downtime_recorded", store=True, readonly=True)
    downtime_hours = fields.Float(readonly=True, digits=(16, 2))

    department_id = fields.Many2one("fleetone.department", readonly=True, ondelete="restrict", index=True)
    location_id = fields.Many2one("fleetone.location", string="Repair Location", readonly=True, ondelete="restrict", index=True)
    vendor_id = fields.Many2one("fleetone.vendor", string="Outside Vendor", readonly=True, ondelete="restrict", index=True)
    responsible_user_id = fields.Many2one("res.users", readonly=True, ondelete="restrict")

    odometer_snapshot = fields.Float(string="Odometer / Distance", readonly=True, digits=(16, 2))
    hour_snapshot = fields.Float(string="Hour Meter", readonly=True, digits=(16, 2))
    other_meter_snapshot = fields.Float(string="Other Meter", readonly=True, digits=(16, 2))

    currency_id = fields.Many2one("res.currency", required=True, readonly=True)
    labor_total = fields.Monetary(readonly=True, currency_field="currency_id")
    part_total = fields.Monetary(readonly=True, currency_field="currency_id")
    subtotal = fields.Monetary(readonly=True, currency_field="currency_id")
    tax_amount = fields.Monetary(readonly=True, currency_field="currency_id")
    total_amount = fields.Monetary(readonly=True, currency_field="currency_id", index=True)

    repair_code_ids = fields.Many2many(
        "fleetone.pm.repair.code",
        "fo_mh_code_rel",
        "history_id",
        "repair_code_id",
        string="Repair Codes",
        readonly=True,
    )
    legacy_component_category_ids = fields.Many2many(
        "fleetone.component.category", "fo_mh_assembly_rel", "history_id", "assembly_id",
        string="Legacy Component Categories", readonly=True)
    assembly_ids = fields.Many2many(
        "fleetone.assembly.code",
        "fo_mh_assembly_code_rel",
        "history_id",
        "assembly_id",
        string="Assembly Codes",
        readonly=True,
    )
    cost_code_ids = fields.Many2many(
        "fleetone.cost.code",
        "fo_mh_cost_rel",
        "history_id",
        "cost_code_id",
        string="Cost Codes",
        readonly=True,
    )
    pm_schedule_ids = fields.Many2many(
        "fleetone.vehicle.pm.schedule",
        "fo_mh_pm_rel",
        "history_id",
        "schedule_id",
        string="PM Schedules",
        readonly=True,
    )
    tickler_ids = fields.Many2many(
        "fleetone.vehicle.tickler",
        "fo_mh_tickler_rel",
        "history_id",
        "tickler_id",
        string="Ticklers",
        readonly=True,
    )

    job_line_ids = fields.One2many("fleetone.maintenance.history.job", "history_id", string='Repair History Job Lines', readonly=True)
    labor_line_ids = fields.One2many("fleetone.maintenance.history.labor", "history_id", string="Labor / Vendor", readonly=True)
    part_line_ids = fields.One2many("fleetone.maintenance.history.part", "history_id", string="Parts", readonly=True)
    job_count = fields.Integer(readonly=True)
    labor_count = fields.Integer(readonly=True)
    part_count = fields.Integer(readonly=True)
    part_transaction_count = fields.Integer(readonly=True)
    update_log_count = fields.Integer(readonly=True)
    meter_reading_count = fields.Integer(readonly=True)

    workshop_order_id = fields.Many2one("fleetone.workshop.order", readonly=True, ondelete="set null", index=True)
    workshop_name = fields.Char(readonly=True)
    workshop_state = fields.Selection(_WORKSHOP_STATES, readonly=True, index=True)
    workshop_site_id = fields.Many2one("fleetone.workshop.site", readonly=True, ondelete="set null")
    workshop_bay_id = fields.Many2one("fleetone.workshop.bay", readonly=True, ondelete="set null")
    workshop_team_id = fields.Many2one("fleetone.workshop.team", readonly=True, ondelete="set null")
    workshop_planned_start = fields.Datetime(readonly=True)
    workshop_planned_end = fields.Datetime(readonly=True)
    workshop_actual_start = fields.Datetime(readonly=True)
    workshop_actual_end = fields.Datetime(readonly=True)
    workshop_planned_hours = fields.Float(readonly=True, digits=(16, 2))
    workshop_approved_hours = fields.Float(readonly=True, digits=(16, 2))
    workshop_progress_percent = fields.Float(readonly=True, digits=(16, 2))
    workshop_qa_passed = fields.Boolean(readonly=True)

    warranty_note = fields.Text(readonly=True)
    inspection_note = fields.Text(readonly=True)
    notes = fields.Html(readonly=True, sanitize=True)
    source_write_date = fields.Datetime(readonly=True)
    last_synced_at = fields.Datetime(readonly=True, index=True)
    sync_state = fields.Selection(
        [("current", "Current"), ("attention", "Needs Attention")],
        required=True,
        default="current",
        readonly=True,
        index=True,
    )

    _repair_order_unique = models.Constraint(
        "UNIQUE(repair_order_id)",
        "A Repair Order can have only one Maintenance History snapshot.",
    )

    # -------------------------------------------------------------------------
    # Protected ownership
    # -------------------------------------------------------------------------
    @api.model_create_multi
    def create(self, vals_list):
        if not is_internal_write(self.env):
            raise AccessError(_("Maintenance History is system-managed and cannot be created manually."))
        return super().create(vals_list)

    def write(self, vals):
        if not is_internal_write(self.env):
            raise AccessError(_("Maintenance History is system-managed and cannot be edited manually."))
        return super().write(vals)

    def unlink(self):
        if not is_internal_write(self.env):
            raise AccessError(_("Maintenance History is system-managed and cannot be deleted manually."))
        return super().unlink()

    # -------------------------------------------------------------------------
    # Snapshot builder
    # -------------------------------------------------------------------------
    @api.model
    def sync_from_repair_orders(self, repair_orders):
        """Create or refresh one protected read-model row per Repair Order."""
        repair_orders.check_access("read")
        orders = repair_orders.exists()
        if not orders:
            return self.browse()

        History = self.sudo().with_context(_fleetone_mh_internal_token=_MH_INTERNAL_TOKEN)
        JobLine = self.env["fleetone.maintenance.history.job"].sudo().with_context(
            _fleetone_mh_internal_token=_MH_INTERNAL_TOKEN
        )
        LaborLine = self.env["fleetone.maintenance.history.labor"].sudo().with_context(
            _fleetone_mh_internal_token=_MH_INTERNAL_TOKEN
        )
        PartLine = self.env["fleetone.maintenance.history.part"].sudo().with_context(
            _fleetone_mh_internal_token=_MH_INTERNAL_TOKEN
        )

        results = History.browse()
        now = fields.Datetime.now()
        for order in orders:
            workshop = order.workshop_order_id if "workshop_order_id" in order._fields else False
            scheduled = order.scheduled_date or (workshop.planned_start if workshop and workshop.planned_start else order.open_date)
            completed = order.close_date or (workshop.actual_end if workshop else False)
            downtime = order.actual_downtime_hours
            self.env.cr.execute("SELECT pg_advisory_xact_lock(hashtext(%s), %s)", ("fleetone.maintenance.history", order.id))
            existing_history = History.search([("repair_order_id", "=", order.id)], limit=1)

            vehicle = order.vehicle_id
            model_name = False
            if vehicle.model_id:
                model_name = vehicle.model_id.display_name

            jobs = order.job_ids
            vals = {
                "name": order.name,
                "repair_order_id": order.id,
                "company_id": order.company_id.id,
                "vehicle_id": vehicle.id,
                "unit_id_snapshot": existing_history.unit_id_snapshot if existing_history else vehicle.fleetone_unit_id or vehicle.name,
                "license_plate_snapshot": vehicle.license_plate,
                "vehicle_model_snapshot": model_name,
                "repair_state": order.state,
                "repair_type": order.repair_type,
                "scheduled_datetime": scheduled,
                "completed_datetime": completed,
                "open_date": order.open_date,
                "close_date": order.close_date,
                "downtime_hours": downtime,
                "department_id": order.department_id.id or False,
                "location_id": order.location_id.id or False,
                "vendor_id": order.vendor_id.id or False,
                "responsible_user_id": order.responsible_user_id.id or False,
                "odometer_snapshot": order.odometer_snapshot,
                "hour_snapshot": order.hour_snapshot,
                "other_meter_snapshot": order.other_meter_snapshot,
                "currency_id": order.currency_id.id,
                "labor_total": order.labor_total,
                "part_total": order.part_total,
                "subtotal": order.subtotal,
                "tax_amount": order.tax_amount,
                "total_amount": order.total_amount,
                "repair_code_ids": [Command.set(jobs.mapped("repair_code_id").ids)],
                "assembly_ids": [Command.set(jobs.mapped("assembly_code_id").ids)],
                "legacy_component_category_ids": [Command.set(jobs.mapped("component_category_id").ids)],
                "cost_code_ids": [Command.set(jobs.mapped("cost_code_id").ids)],
                "pm_schedule_ids": [Command.set(order.pm_schedule_ids.ids)],
                "tickler_ids": [Command.set(order.tickler_ids.ids)],
                "job_count": len(order.job_ids),
                "labor_count": len(order.labor_ids),
                "part_count": len(order.part_ids),
                "part_transaction_count": self.env["fleetone.repair.part.transaction"].sudo().search_count([
                    ("repair_order_id", "=", order.id)
                ]),
                "update_log_count": self.env["fleetone.repair.update.log"].sudo().search_count([
                    ("repair_order_id", "=", order.id)
                ]),
                "meter_reading_count": len(order.meter_reading_ids),
                "workshop_order_id": workshop.id if workshop else False,
                "workshop_name": workshop.name if workshop else False,
                "workshop_state": workshop.state if workshop else False,
                "workshop_site_id": workshop.site_id.id if workshop else False,
                "workshop_bay_id": workshop.bay_id.id if workshop and workshop.bay_id else False,
                "workshop_team_id": workshop.team_id.id if workshop and workshop.team_id else False,
                "workshop_planned_start": workshop.planned_start if workshop else False,
                "workshop_planned_end": workshop.planned_end if workshop else False,
                "workshop_actual_start": workshop.actual_start if workshop else False,
                "workshop_actual_end": workshop.actual_end if workshop else False,
                "workshop_planned_hours": workshop.planned_hours if workshop else 0.0,
                "workshop_approved_hours": workshop.approved_hours if workshop else 0.0,
                "workshop_progress_percent": workshop.progress_percent if workshop else 0.0,
                "workshop_qa_passed": workshop.qa_passed if workshop else False,
                "warranty_note": order.warranty_note,
                "inspection_note": order.inspection_note,
                "notes": order.notes,
                "source_write_date": order.write_date,
                "last_synced_at": now,
                "sync_state": "current",
            }

            history = History.search([("repair_order_id", "=", order.id)], limit=1)
            if history:
                history.write(vals)
            else:
                history = History.create(vals)

            # Child snapshots are deliberately rebuilt atomically.  Their purpose is
            # fast, read-only review; Repair remains the transactional source of truth.
            history.job_line_ids.unlink()
            history.labor_line_ids.unlink()
            history.part_line_ids.unlink()

            job_map = {}
            for job in order.job_ids.sorted(lambda rec: (rec.sequence, rec.id)):
                line = JobLine.create({
                    "history_id": history.id,
                    "source_job_id": job.id,
                    "sequence": job.sequence,
                    "repair_code_id": job.repair_code_id.id,
                    "cost_code_id": job.cost_code_id.id or False,
                    "component_category_id": job.component_category_id.id or False,
                    "assembly_code_id": job.assembly_code_id.id or False,
                    "repair_type": job.repair_type,
                    "repair_location_id": job.repair_location_id.id or False,
                    "vendor_id": job.vendor_id.id or False,
                    "pm_schedule_id": job.pm_schedule_id.id or False,
                    "tickler_id": job.tickler_id.id or False,
                    "description": job.description,
                    "standard_hours": job.standard_hours,
                    "is_tire_procedure": job.is_tire_procedure,
                    "completed": job.completed,
                    "completed_at": job.completed_at,
                    "labor_total": job.labor_total,
                    "part_total": job.part_total,
                    "total_amount": job.total_amount,
                    "currency_id": order.currency_id.id,
                })
                job_map[job.id] = line

            for labor in order.labor_ids.sorted(lambda rec: (rec.work_date or fields.Date.today(), rec.id)):
                LaborLine.create({
                    "history_id": history.id,
                    "history_job_id": job_map.get(labor.job_id.id).id if job_map.get(labor.job_id.id) else False,
                    "source_labor_id": labor.id,
                    "work_type": labor.work_type,
                    "mechanic_id": labor.mechanic_id.id or False,
                    "employee_id": labor.employee_id.id or False,
                    "vendor_id": labor.vendor_id.id or False,
                    "work_date": labor.work_date,
                    "hours": labor.hours,
                    "rate": labor.rate,
                    "amount": labor.amount,
                    "currency_id": order.currency_id.id,
                    "vendor_reference": labor.vendor_reference,
                    "amount_mode": labor.amount_mode, "fixed_amount": labor.fixed_amount,
                    "note": labor.note,
                })

            for part in order.part_ids.sorted(lambda rec: rec.id):
                PartLine.create({
                    "history_id": history.id,
                    "history_job_id": job_map.get(part.job_id.id).id if job_map.get(part.job_id.id) else False,
                    "source_part_id": part.id,
                    "part_id": part.part_id.id,
                    "product_id": part.product_id.id or False,
                    "uom_id": part.uom_id.id or False,
                    "quantity": part.quantity,
                    "unit_cost": part.unit_cost,
                    "subtotal": part.subtotal,
                    "freight_cost": part.freight_cost, "markup_percent": part.markup_percent,
                    "taxable": part.taxable, "charge_amount": part.charge_amount,
                    "serial_reference": part.serial_reference, "description_snapshot": part.description_snapshot,
                    "part_date": part.part_date,
                    "currency_id": order.currency_id.id,
                    "from_vendor": part.from_vendor,
                    "vendor_id": part.vendor_id.id or False,
                    "warranty_part": part.warranty_part,
                    "part_state": part.state,
                    "picking_id": part.picking_id.id or False,
                    "note": part.note,
                })

            results |= history
        return results

    @api.model
    def reconcile_all(self):
        """Manager/cron entry point to repair missing or stale snapshots."""
        if not self.env.su:
            require_mh_manager(self.env)
        orders = self.env["fleetone.repair.order"].sudo().search([])
        return self.sync_from_repair_orders(orders)

    @api.model
    def _cron_reconcile_history(self):
        """Bounded reconciliation: missing histories + Repair Orders changed recently."""
        Repair = self.env["fleetone.repair.order"].sudo()
        cutoff = fields.Datetime.now() - relativedelta(hours=24)

        # Keep every individual query bounded.  If an unusually large backlog exists,
        # the six-hour cron picks up another batch while the 24-hour change window
        # remains wide enough for normal operating volume.
        missing = Repair.search(
            [("maintenance_history_ids", "=", False)],
            order="id",
            limit=500,
        )
        recent_orders = Repair.search(
            [("write_date", ">=", cutoff)],
            order="write_date desc, id desc",
            limit=2000,
        )

        orders = missing | recent_orders
        for model_name in (
            "fleetone.repair.job",
            "fleetone.repair.labor",
            "fleetone.repair.part",
        ):
            recent_lines = self.env[model_name].sudo().search(
                [("write_date", ">=", cutoff)],
                order="write_date desc, id desc",
                limit=2000,
            )
            orders |= recent_lines.mapped("repair_order_id")

        recent_workshops = self.env["fleetone.workshop.order"].sudo().search(
            [("write_date", ">=", cutoff)],
            order="write_date desc, id desc",
            limit=2000,
        )
        orders |= recent_workshops.mapped("repair_order_id")
        for model_name in (
            "fleetone.workshop.assignment",
            "fleetone.workshop.time.entry",
            "fleetone.workshop.qa.check",
        ):
            recent_execution = self.env[model_name].sudo().search(
                [("write_date", ">=", cutoff)],
                order="write_date desc, id desc",
                limit=2000,
            )
            orders |= recent_execution.mapped("workshop_order_id.repair_order_id")

        if orders:
            self.sync_from_repair_orders(orders)
        return True

    # -------------------------------------------------------------------------
    # Human-friendly actions
    # -------------------------------------------------------------------------
    def action_rebuild_snapshot(self):
        require_mh_manager(self.env)
        self.sync_from_repair_orders(self.mapped("repair_order_id"))
        return {"type": "ir.actions.client", "tag": "reload"}

    def action_open_repair_order(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Repair Order"),
            "res_model": "fleetone.repair.order",
            "res_id": self.repair_order_id.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_open_vehicle(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Unit"),
            "res_model": "fleet.vehicle",
            "res_id": self.vehicle_id.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_open_workshop_order(self):
        self.ensure_one()
        if not self.workshop_order_id:
            raise UserError(_("This Repair Order has no Workshop Order."))
        return {
            "type": "ir.actions.act_window",
            "name": _("Workshop Order"),
            "res_model": "fleetone.workshop.order",
            "res_id": self.workshop_order_id.id,
            "view_mode": "form",
            "target": "current",
        }

    def _open_related(self, name, model, domain):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": name,
            "res_model": model,
            "view_mode": "list,form",
            "domain": domain,
            "target": "current",
        }

    def action_view_jobs(self):
        return self._open_related(_("Repair Codes"), "fleetone.maintenance.history.job", [("history_id", "=", self.id)])

    def action_view_labor(self):
        return self._open_related(_("Labor / Vendor"), "fleetone.maintenance.history.labor", [("history_id", "=", self.id)])

    def action_view_parts(self):
        return self._open_related(_("Parts"), "fleetone.maintenance.history.part", [("history_id", "=", self.id)])

    def action_view_part_transactions(self):
        return self._open_related(_("RO Part Transactions"), "fleetone.repair.part.transaction", [("repair_order_id", "=", self.repair_order_id.id)])

    def action_view_update_logs(self):
        return self._open_related(_("RO Update Log"), "fleetone.repair.update.log", [("repair_order_id", "=", self.repair_order_id.id)])

    def action_view_meter_readings(self):
        return self._open_related(_("Posted Meter Readings"), "fleetone.vehicle.meter.line", [("id", "in", self.repair_order_id.meter_reading_ids.ids)])

    def action_print_summary(self):
        return self.env.ref("fleetone_maintenance_history.action_report_maintenance_history_summary").report_action(self)

    def action_print_detail(self):
        return self.env.ref("fleetone_maintenance_history.action_report_maintenance_history_detail").report_action(self)


class MaintenanceHistoryOwnedLineMixin(models.AbstractModel):
    _name = "fleetone.maintenance.history.owned.line.mixin"
    _description = "Maintenance History Protected Line Mixin"

    @api.model_create_multi
    def create(self, vals_list):
        if not is_internal_write(self.env):
            raise AccessError(_("Maintenance History detail lines are system-managed."))
        return super().create(vals_list)

    def write(self, vals):
        if not is_internal_write(self.env):
            raise AccessError(_("Maintenance History detail lines are system-managed."))
        return super().write(vals)

    def unlink(self):
        if not is_internal_write(self.env):
            raise AccessError(_("Maintenance History detail lines are system-managed."))
        return super().unlink()


class FleetOneMaintenanceHistoryJob(models.Model):
    _name = "fleetone.maintenance.history.job"
    _description = "Maintenance History Repair Code"
    _inherit = "fleetone.maintenance.history.owned.line.mixin"
    _order = "sequence, id"

    history_id = fields.Many2one("fleetone.maintenance.history", required=True, ondelete="cascade", index=True)
    company_id = fields.Many2one(related="history_id.company_id", store=True, readonly=True, index=True)
    vehicle_id = fields.Many2one(related="history_id.vehicle_id", store=True, readonly=True, index=True)
    source_job_id = fields.Many2one("fleetone.repair.job", readonly=True, ondelete="set null")
    sequence = fields.Integer(readonly=True)
    repair_code_id = fields.Many2one("fleetone.pm.repair.code", required=True, readonly=True, ondelete="restrict", index=True)
    cost_code_id = fields.Many2one("fleetone.cost.code", readonly=True, ondelete="restrict", index=True)
    assembly_code_id = fields.Many2one("fleetone.assembly.code", readonly=True, ondelete="restrict")
    repair_type = fields.Selection([("inside", "Inside Repair"), ("outside", "Outside Repair")], readonly=True)
    repair_location_id = fields.Many2one("fleetone.location", readonly=True, ondelete="restrict")
    vendor_id = fields.Many2one("fleetone.vendor", readonly=True, ondelete="restrict")
    component_category_id = fields.Many2one("fleetone.component.category", string="Assembly / Component", readonly=True, ondelete="restrict", index=True)
    pm_schedule_id = fields.Many2one("fleetone.vehicle.pm.schedule", readonly=True, ondelete="set null")
    tickler_id = fields.Many2one("fleetone.vehicle.tickler", readonly=True, ondelete="set null")
    description = fields.Html(readonly=True, sanitize=True)
    standard_hours = fields.Float(readonly=True, digits=(16, 2))
    is_tire_procedure = fields.Boolean(string="Tire Procedure", readonly=True)
    completed = fields.Boolean(readonly=True, index=True)
    completed_at = fields.Datetime(readonly=True)
    currency_id = fields.Many2one("res.currency", required=True, readonly=True)
    labor_total = fields.Monetary(readonly=True, currency_field="currency_id")
    part_total = fields.Monetary(readonly=True, currency_field="currency_id")
    total_amount = fields.Monetary(readonly=True, currency_field="currency_id")
    labor_line_ids = fields.One2many("fleetone.maintenance.history.labor", "history_job_id", readonly=True)
    part_line_ids = fields.One2many("fleetone.maintenance.history.part", "history_job_id", readonly=True)

    def action_open_review(self):
        """Open this Repair Code snapshot with its own Labor and Part panels."""
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Maintenance Repair Code"),
            "res_model": self._name,
            "res_id": self.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_open_source_job(self):
        self.ensure_one()
        if not self.source_job_id:
            raise UserError(_("The source Repair Job is no longer available."))
        return {
            "type": "ir.actions.act_window",
            "res_model": "fleetone.repair.job",
            "res_id": self.source_job_id.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_open_history(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "res_model": "fleetone.maintenance.history",
            "res_id": self.history_id.id,
            "view_mode": "form",
            "target": "current",
        }


class FleetOneMaintenanceHistoryLabor(models.Model):
    _name = "fleetone.maintenance.history.labor"
    _description = "Maintenance History Labor / Vendor"
    _inherit = "fleetone.maintenance.history.owned.line.mixin"
    _order = "work_date desc, id desc"

    history_id = fields.Many2one("fleetone.maintenance.history", required=True, ondelete="cascade", index=True)
    history_job_id = fields.Many2one("fleetone.maintenance.history.job", ondelete="cascade", index=True)
    company_id = fields.Many2one(related="history_id.company_id", store=True, readonly=True, index=True)
    vehicle_id = fields.Many2one(related="history_id.vehicle_id", store=True, readonly=True, index=True)
    source_labor_id = fields.Many2one("fleetone.repair.labor", readonly=True, ondelete="set null")
    work_type = fields.Selection([("employee", "Employee / Mechanic"), ("vendor", "Outside Vendor")], readonly=True, index=True)
    mechanic_id = fields.Many2one("fleetone.driver", readonly=True, ondelete="restrict")
    employee_id = fields.Many2one("hr.employee", readonly=True, ondelete="restrict")
    vendor_id = fields.Many2one("fleetone.vendor", readonly=True, ondelete="restrict", index=True)
    work_date = fields.Date(readonly=True, index=True)
    hours = fields.Float(readonly=True, digits=(16, 2))
    rate = fields.Monetary(readonly=True, currency_field="currency_id")
    amount = fields.Monetary(readonly=True, currency_field="currency_id")
    currency_id = fields.Many2one("res.currency", required=True, readonly=True)
    amount_mode = fields.Selection([("hourly", "Hours × Rate"), ("fixed", "Fixed Vendor Invoice")], readonly=True)
    fixed_amount = fields.Monetary(readonly=True, currency_field="currency_id")
    vendor_reference = fields.Char(readonly=True)
    note = fields.Text(readonly=True)

    def action_open_source_labor(self):
        self.ensure_one()
        if not self.source_labor_id:
            raise UserError(_("The source Labor/Vendor line is no longer available."))
        return {
            "type": "ir.actions.act_window",
            "res_model": "fleetone.repair.labor",
            "res_id": self.source_labor_id.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_open_history(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "res_model": "fleetone.maintenance.history",
            "res_id": self.history_id.id,
            "view_mode": "form",
            "target": "current",
        }


class FleetOneMaintenanceHistoryPart(models.Model):
    _name = "fleetone.maintenance.history.part"
    _description = "Maintenance History Part"
    _inherit = "fleetone.maintenance.history.owned.line.mixin"
    _order = "id desc"

    history_id = fields.Many2one("fleetone.maintenance.history", required=True, ondelete="cascade", index=True)
    history_job_id = fields.Many2one("fleetone.maintenance.history.job", ondelete="cascade", index=True)
    company_id = fields.Many2one(related="history_id.company_id", store=True, readonly=True, index=True)
    vehicle_id = fields.Many2one(related="history_id.vehicle_id", store=True, readonly=True, index=True)
    current_unit_id = fields.Char(related="vehicle_id.fleetone_unit_id", store=True, readonly=True, index=True)
    unit_id_snapshot = fields.Char(related="history_id.unit_id_snapshot", store=True, readonly=True, index=True)
    vehicle_model_id = fields.Many2one(related="vehicle_id.model_id", store=True, readonly=True, index=True)
    repair_open_date = fields.Datetime(related="history_id.open_date", store=True, readonly=True, index=True)
    repair_close_date = fields.Datetime(related="history_id.close_date", store=True, readonly=True, index=True)
    source_part_id = fields.Many2one("fleetone.repair.part", readonly=True, ondelete="set null")
    part_id = fields.Many2one("fleetone.part", required=True, readonly=True, ondelete="restrict", index=True)
    product_id = fields.Many2one("product.product", readonly=True, ondelete="restrict")
    uom_id = fields.Many2one("uom.uom", readonly=True, ondelete="restrict")
    quantity = fields.Float(readonly=True, digits=(16, 3))
    unit_cost = fields.Monetary(readonly=True, currency_field="currency_id")
    freight_cost = fields.Monetary(readonly=True, currency_field="currency_id")
    markup_percent = fields.Float(readonly=True)
    taxable = fields.Boolean(readonly=True)
    charge_amount = fields.Monetary(readonly=True, currency_field="currency_id")
    serial_reference = fields.Char(readonly=True)
    description_snapshot = fields.Char(readonly=True)
    part_date = fields.Date(readonly=True)
    subtotal = fields.Monetary(readonly=True, currency_field="currency_id")
    currency_id = fields.Many2one("res.currency", required=True, readonly=True)
    from_vendor = fields.Boolean(readonly=True)
    vendor_id = fields.Many2one("fleetone.vendor", readonly=True, ondelete="restrict", index=True)
    warranty_part = fields.Boolean(readonly=True)
    part_state = fields.Selection(
        [
            ("draft", "Draft"),
            ("pending_issue", "Pending Issue"),
            ("issued", "Issued"),
            ("pending_return", "Pending Return"),
            ("returned", "Returned"),
            ("cancelled", "Cancelled"),
        ],
        readonly=True,
        index=True,
    )
    picking_id = fields.Many2one("stock.picking", readonly=True, ondelete="set null")
    note = fields.Text(readonly=True)

    def action_open_source_part(self):
        self.ensure_one()
        if not self.source_part_id:
            raise UserError(_("The source Repair Part line is no longer available."))
        return {
            "type": "ir.actions.act_window",
            "res_model": "fleetone.repair.part",
            "res_id": self.source_part_id.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_open_picking(self):
        self.ensure_one()
        if not self.picking_id:
            raise UserError(_("This Part line has no linked Stock Picking."))
        return {
            "type": "ir.actions.act_window",
            "res_model": "stock.picking",
            "res_id": self.picking_id.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_open_history(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "res_model": "fleetone.maintenance.history",
            "res_id": self.history_id.id,
            "view_mode": "form",
            "target": "current",
        }

