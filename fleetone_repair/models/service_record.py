

"""Generic product service evidence captured from completed Repair jobs."""
from odoo import api, fields, models, _
import math
from odoo.exceptions import AccessError, ValidationError
from .common import require_repair_user, require_repair_viewer, require_repair_manager
from odoo.addons.fleetone_pm.models.service_policy_math import quantity_exception

_SERVICE_RECORD_TOKEN = object()


class RepairServiceRecord(models.Model):
    _name = 'fleetone.repair.service.record'
    _description = 'Immutable Product Service History'
    _order = 'service_datetime desc, revision desc, id desc'
    _rec_name = 'reference'

    repair_order_id = fields.Many2one('fleetone.repair.order', required=True, readonly=True, ondelete='restrict', index=True)
    job_id = fields.Many2one('fleetone.repair.job', required=True, readonly=True, ondelete='restrict', index=True)
    company_id = fields.Many2one('res.company', required=True, readonly=True, index=True)
    vehicle_id = fields.Many2one('fleet.vehicle', required=True, readonly=True, ondelete='restrict', index=True)
    pm_schedule_id = fields.Many2one('fleetone.vehicle.pm.schedule', required=True, readonly=True, ondelete='restrict')
    component_registry_id = fields.Many2one('fleetone.component.registry', readonly=True, ondelete='restrict')
    reference = fields.Char(required=True, readonly=True)
    revision = fields.Integer(required=True, readonly=True)
    service_datetime = fields.Datetime(required=True, readonly=True, index=True)
    recorded_at = fields.Datetime(required=True, readonly=True)
    recorded_by_id = fields.Many2one('res.users', required=True, readonly=True)
    odometer = fields.Float(string='Unit Lifetime Distance', readonly=True, digits=(16, 3))
    distance_uom = fields.Char(readonly=True)
    hour_meter = fields.Float(readonly=True, digits=(16, 3))
    workshop_name = fields.Char(readonly=True)
    service_kind = fields.Char(readonly=True)
    service_medium = fields.Char(readonly=True)
    product_id = fields.Many2one('product.product', required=True, readonly=True, ondelete='restrict')
    product_name = fields.Char(required=True, readonly=True)
    uom_id = fields.Many2one('uom.uom', required=True, readonly=True, ondelete='restrict')
    quantity_tolerance_percent = fields.Float(readonly=True)
    aux_product_id = fields.Many2one('product.product', readonly=True, ondelete='restrict')
    aux_uom_id = fields.Many2one('uom.uom', readonly=True, ondelete='restrict')
    aux_product_name = fields.Char(readonly=True)
    aux_actual_quantity = fields.Float(readonly=True, digits=(16, 3))
    aux_expected_quantity = fields.Float(readonly=True, digits=(16, 3))
    aux_uom_name = fields.Char(readonly=True)
    expected_quantity = fields.Float(readonly=True, digits=(16, 3))
    actual_quantity = fields.Float(readonly=True, digits=(16, 3))
    quantity_variance = fields.Float(readonly=True, digits=(16, 3))
    quantity_exception = fields.Boolean(readonly=True, index=True)
    quantity_reason = fields.Text(readonly=True)
    operating_policy = fields.Text(readonly=True)
    interval_months = fields.Integer(readonly=True)
    interval_days = fields.Integer(readonly=True)
    interval_distance = fields.Float(readonly=True)
    interval_hours = fields.Float(readonly=True)
    next_due_date = fields.Date(readonly=True)
    next_due_distance = fields.Float(readonly=True, string='Next Due in PM Distance UoM')
    next_due_hours = fields.Float(readonly=True)
    pm_distance_uom = fields.Char(readonly=True)
    currency_id = fields.Many2one('res.currency', required=True, readonly=True)
    service_product_cost = fields.Monetary(readonly=True, currency_field='currency_id')
    other_parts_cost = fields.Monetary(readonly=True, currency_field='currency_id')
    labor_cost = fields.Monetary(readonly=True, currency_field='currency_id')
    additional_parts_cost = fields.Monetary(string='Additional Part Costs / Freight', readonly=True, currency_field='currency_id')
    other_service_cost = fields.Monetary(readonly=True, currency_field='currency_id')
    other_service_reference = fields.Text(readonly=True)
    total_cost = fields.Monetary(readonly=True, currency_field='currency_id')
    _job_revision_unique = models.Constraint('UNIQUE(job_id, revision)', 'Service revision must be unique per Repair job.')

    @api.model_create_multi
    def create(self, vals_list):
        if self.env.context.get('_fleetone_service_record_token') is not _SERVICE_RECORD_TOKEN:
            raise AccessError(_('Service history is created only when the Repair Order closes.'))
        return super().create(vals_list)

    def write(self, vals):
        raise AccessError(_('Service history snapshots are immutable.'))

    def unlink(self):
        raise AccessError(_('Service history snapshots cannot be deleted.'))

    @api.model
    def _create_from_closed_job(self, job, wizard):
        require_repair_user(self.env)
        job.ensure_one(); job.check_access('read')
        order = job.repair_order_id
        if order.state != 'closed' or not job.completed or not job.pm_schedule_id.service_policy_enabled:
            raise ValidationError(_('Close the completed policy Repair job before capturing service history.'))
        schedule = job.pm_schedule_id
        metrics = job._service_consumption_values()
        prior = self.search([('job_id', '=', job.id)], order='revision desc', limit=1)
        values = {
            'repair_order_id': order.id, 'job_id': job.id, 'company_id': order.company_id.id,
            'vehicle_id': order.vehicle_id.id, 'pm_schedule_id': schedule.id,
            'component_registry_id': job.component_registry_id.id or False,
            'reference': '%s / %s / R%s' % (order.name, job.repair_code_id.code, prior.revision + 1 if prior else 1),
            'revision': prior.revision + 1 if prior else 1,
            'service_datetime': order.first_service_completed_at or order.close_date,
            'recorded_at': fields.Datetime.now(), 'recorded_by_id': self.env.user.id,
            'odometer': wizard.odometer, 'distance_uom': order.vehicle_id.odometer_unit,
            'hour_meter': wizard.hours,
            'workshop_name': job.repair_location_id.display_name or order.location_id.display_name or '',
            'service_kind': schedule.service_kind, 'service_medium': schedule.service_medium or '',
            'product_id': schedule.service_product_id.id, 'product_name': schedule.service_product_id.display_name,
            'uom_id': schedule.service_uom_id.id, 'expected_quantity': schedule.expected_service_quantity,
            'quantity_tolerance_percent': schedule.quantity_tolerance_percent,
            'aux_product_id': schedule.aux_product_id.id or False, 'aux_uom_id': schedule.aux_uom_id.id or False,
            'aux_product_name': schedule.aux_product_id.display_name or '',
            'aux_actual_quantity': metrics['aux_quantity'], 'aux_expected_quantity': schedule.aux_expected_quantity,
            'aux_uom_name': schedule.aux_uom_id.display_name or '',
            'actual_quantity': metrics['quantity'], 'quantity_variance': metrics['quantity'] - schedule.expected_service_quantity,
            'quantity_exception': metrics['exception'], 'quantity_reason': job.service_quantity_reason or False,
            'operating_policy': schedule.operating_policy or False,
            'interval_months': schedule.interval_months, 'interval_days': schedule.interval_days,
            'interval_distance': schedule.interval_miles, 'interval_hours': schedule.interval_hours,
            'next_due_date': schedule.next_due_date, 'next_due_distance': schedule.next_due_miles,
            'next_due_hours': schedule.next_due_hours, 'pm_distance_uom': schedule._service_distance_uom(),
            'currency_id': order.currency_id.id, 'service_product_cost': metrics['product_cost'],
            'other_parts_cost': metrics['other_parts'], 'labor_cost': job.labor_total,
            'additional_parts_cost': metrics['freight'], 'other_service_cost': job.service_other_cost,
            'other_service_reference': job.service_other_cost_reference or False, 'total_cost': job.total_amount,
        }
        return self.sudo().with_context(_fleetone_service_record_token=_SERVICE_RECORD_TOKEN).create(values)

    def action_open_source(self):
        self.ensure_one(); require_repair_viewer(self.env)
        return {'type': 'ir.actions.act_window', 'res_model': 'fleetone.repair.order',
                'res_id': self.repair_order_id.id, 'view_mode': 'form', 'target': 'current', 'name': _('Repair Order')}


class RepairServiceJob(models.Model):
    _inherit = 'fleetone.repair.job'

    service_other_cost = fields.Monetary(string='Other Internal Service Cost', currency_field='currency_id', default=0)
    service_other_cost_reference = fields.Text(string='Other Cost Description / Evidence')
    service_order_state = fields.Selection(related='repair_order_id.state', readonly=True)
    service_quantity_reason = fields.Text(string='Service Quantity Exception Reason')
    service_policy_enabled = fields.Boolean(related='pm_schedule_id.service_policy_enabled', readonly=True)
    required_aux_product_id = fields.Many2one(related='pm_schedule_id.aux_product_id', readonly=True)
    required_aux_uom_id = fields.Many2one(related='pm_schedule_id.aux_uom_id', readonly=True)
    required_aux_quantity = fields.Float(related='pm_schedule_id.aux_expected_quantity', readonly=True)
    actual_aux_quantity = fields.Float(compute='_compute_service_quantity', digits=(16, 3))
    service_product_id = fields.Many2one(related='pm_schedule_id.service_product_id', readonly=True)
    service_uom_id = fields.Many2one(related='pm_schedule_id.service_uom_id', readonly=True)
    expected_service_quantity = fields.Float(related='pm_schedule_id.expected_service_quantity', readonly=True)
    actual_service_quantity = fields.Float(compute='_compute_service_quantity', digits=(16, 3))
    service_quantity_exception = fields.Boolean(compute='_compute_service_quantity')

    @api.constrains('service_other_cost')
    def _check_other_service_cost(self):
        for job in self:
            if not math.isfinite(job.service_other_cost) or job.service_other_cost < 0:
                raise ValidationError(_('Other service cost must be finite and non-negative.'))

    @api.depends('labor_ids.amount', 'part_ids.subtotal', 'service_other_cost')
    def _compute_totals(self):
        super()._compute_totals()
        for job in self:
            job.total_amount += job.service_other_cost

    def action_open_service_details(self):
        self.ensure_one(); require_repair_viewer(self.env); self.check_access('read')
        return {'type': 'ir.actions.act_window', 'name': _('Service Job Details'),
                'res_model': self._name, 'res_id': self.id, 'view_mode': 'form', 'target': 'current',
                'views': [(self.env.ref('fleetone_repair.view_repair_service_job_form').id, 'form')]}

    def _service_consumption_values(self):
        self.ensure_one()
        schedule = self.pm_schedule_id
        parts = self.part_ids.filtered(lambda row: row.state == 'issued')
        matching = parts.filtered(lambda row: row.product_id == schedule.service_product_id)
        auxiliary = parts.filtered(lambda row: row.product_id == schedule.aux_product_id)
        aux_quantity = sum(line.uom_id._compute_quantity(line.quantity, schedule.aux_uom_id) for line in auxiliary) if schedule.aux_product_id else 0
        quantity = sum(line.uom_id._compute_quantity(line.quantity, schedule.service_uom_id) for line in matching)
        product_cost = sum(line.quantity * line.unit_cost for line in matching)
        other = sum(line.quantity * line.unit_cost for line in parts - matching)
        freight = sum(parts.mapped('freight_cost'))
        return {'quantity': quantity, 'aux_quantity': aux_quantity, 'product_cost': product_cost, 'other_parts': other, 'freight': freight,
                'exception': quantity_exception(quantity, schedule.expected_service_quantity, schedule.quantity_tolerance_percent) or (bool(schedule.aux_product_id) and quantity_exception(aux_quantity, schedule.aux_expected_quantity, schedule.quantity_tolerance_percent))}

    @api.depends('pm_schedule_id.service_policy_enabled', 'part_ids.state', 'part_ids.quantity', 'part_ids.product_id', 'part_ids.uom_id',
                 'pm_schedule_id.service_product_id', 'pm_schedule_id.service_uom_id',
                 'pm_schedule_id.expected_service_quantity', 'pm_schedule_id.quantity_tolerance_percent',
                 'pm_schedule_id.aux_product_id', 'pm_schedule_id.aux_uom_id', 'pm_schedule_id.aux_expected_quantity')
    def _compute_service_quantity(self):
        for job in self:
            if not job.service_policy_enabled:
                job.actual_service_quantity = 0; job.actual_aux_quantity = 0; job.service_quantity_exception = False
                continue
            metrics = job._service_consumption_values()
            job.actual_aux_quantity = metrics['aux_quantity']; job.actual_service_quantity = metrics['quantity']; job.service_quantity_exception = bool(metrics['quantity'] > 0 and metrics['exception'])


class RepairServiceOrder(models.Model):
    _inherit = 'fleetone.repair.order'

    other_service_cost_total = fields.Monetary(compute='_compute_amounts', store=True, currency_field='currency_id', string='Other Internal Service Costs')
    first_service_calendar_date = fields.Date(readonly=True, copy=False, string='First Service Calendar Date')
    service_record_ids = fields.One2many('fleetone.repair.service.record', 'repair_order_id', readonly=True)

    @api.depends('labor_ids.amount', 'part_ids.subtotal', 'part_ids.taxable', 'part_ids.charge_amount',
                 'tax_code_id.tax_rate', 'tax_code_id.apply_to_labor', 'tax_code_id.apply_to_parts',
                 'tax_code_id.price_includes_tax', 'job_ids.service_other_cost')
    def _compute_amounts(self):
        super()._compute_amounts()
        for order in self:
            extra = sum(order.job_ids.mapped('service_other_cost'))
            order.other_service_cost_total = extra
            # Internal operational cost, not a taxable sales/invoice charge.
            order.subtotal += extra
            order.total_amount += extra

    def _validate_reclose_service_policy(self):
        for job in self.job_ids:
            prior = self.env['fleetone.repair.service.record'].search([('job_id', '=', job.id)], order='revision desc', limit=1)
            if not prior:
                continue
            policy = job.pm_schedule_id
            pairs = [(prior.product_id.id, policy.service_product_id.id), (prior.uom_id.id, policy.service_uom_id.id),
                     (prior.expected_quantity, policy.expected_service_quantity),
                     (prior.quantity_tolerance_percent, policy.quantity_tolerance_percent),
                     (prior.aux_product_id.id, policy.aux_product_id.id), (prior.aux_uom_id.id, policy.aux_uom_id.id),
                     (prior.aux_expected_quantity, policy.aux_expected_quantity),
                     (prior.interval_months, policy.interval_months), (prior.interval_days, policy.interval_days),
                     (prior.interval_distance, policy.interval_miles), (prior.interval_hours, policy.interval_hours)]
            if not policy.service_policy_enabled or any(old != new for old, new in pairs):
                raise ValidationError(_('Reopen/reclose cost correction must retain the applied service policy. Restore it while the RO is Closed, or use a new RO for a new replacement.'))

    def _reopen_from_wizard(self, wizard):
        self.ensure_one(); require_repair_manager(self.env)
        with self.env.cr.savepoint():
            self._lock_repair()
            self._validate_reclose_service_policy()
            return super()._reopen_from_wizard(wizard)

    def _service_calendar_date(self, close_at):
        if self.first_service_calendar_date:
            return self.first_service_calendar_date
        if self.first_service_completed_at:
            # Legacy evidence kept its original UTC date; do not silently reinterpret it.
            return fields.Date.to_date(self.first_service_completed_at)
        return fields.Datetime.context_timestamp(self, close_at).date()

    def _close_from_wizard(self, wizard):
        self.ensure_one(); require_repair_user(self.env)
        with self.env.cr.savepoint():
            self._lock_repair()
            if self.state == 'closed':
                return super()._close_from_wizard(wizard)
            for item in self.job_ids:
                if item.service_other_cost > 0 and not (item.service_other_cost_reference or '').strip():
                    raise ValidationError(_('Describe the Other Internal Service Cost before closing.'))
            self._validate_reclose_service_policy()
            jobs = self.job_ids.filtered(lambda row: row.pm_schedule_id.service_policy_enabled)
            for job in jobs:
                if not wizard.complete_pm:
                    raise ValidationError(_('Product service jobs require Complete PM when closing.'))
                metrics = job._service_consumption_values()
                if metrics['quantity'] <= 0:
                    raise ValidationError(_('Issue the selected Service Product against its Repair job before closing.'))
                if job.pm_schedule_id.aux_product_id and metrics['aux_quantity'] + 1e-8 < job.pm_schedule_id.aux_expected_quantity:
                    raise ValidationError(_('Issue the required auxiliary material (for example oil filter) before closing.'))
                if metrics['exception'] and not (job.service_quantity_reason or '').strip():
                    raise ValidationError(_('Explain the Service Quantity exception before closing.'))
                if metrics['exception']:
                    require_repair_manager(self.env)
            result = super()._close_from_wizard(wizard)
            for job in jobs:
                self.env['fleetone.repair.service.record']._create_from_closed_job(job, wizard)
            return result

    def action_open_service_history(self):
        self.ensure_one(); require_repair_viewer(self.env)
        return {'type': 'ir.actions.act_window', 'name': _('Product Service History'),
            'res_model': 'fleetone.repair.service.record', 'view_mode': 'list,form',
            'domain': [('repair_order_id', '=', self.id)]}


class FleetVehicleServiceHistory(models.Model):
    _inherit = 'fleet.vehicle'

    def action_open_product_service_history(self):
        self.ensure_one(); require_repair_viewer(self.env); self.check_access('read')
        return {'type': 'ir.actions.act_window', 'name': _('Unit Product Service History'),
            'res_model': 'fleetone.repair.service.record', 'view_mode': 'list,form',
            'domain': [('vehicle_id', '=', self.id)]}


class PMPolicyOpenRepairLock(models.Model):
    _inherit = 'fleetone.vehicle.pm.schedule'

    def write(self, values):
        from odoo.addons.fleetone_pm.models.service_policy import POLICY_FIELDS
        watched = POLICY_FIELDS | {'interval_days', 'interval_miles', 'interval_hours', 'frequency', 'schedule_type'}
        for schedule in self:
            changed = any((schedule[key].id if schedule._fields[key].type == 'many2one' else schedule[key]) != values[key]
                          for key in watched.intersection(values))
            if changed:
                schedule.check_access('write')
                job = self.env['fleetone.repair.job'].sudo().search([
                    ('pm_schedule_id', '=', schedule.id), ('company_id', '=', schedule.company_id.id),
                    ('repair_order_id.state', 'not in', ['closed', 'cancelled'])], limit=1)
                if job:
                    raise ValidationError(_('Service policy is locked while a linked Repair Order is active. Close/cancel that order before changing or syncing the policy.'))
        return super().write(values)


