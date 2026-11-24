"""Requirement-controlled service through the existing stock/meter ticket owner."""
import json
import math
from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError
from .fluid_policy_math import calendar_due, kilometres, quantity_outlier
from .fluid_catalogue import scope

INPUTS = {'requirement_id', 'fluid_product_id', 'service_kind', 'quantity_exception_reason', 'hour_meter_id', 'hour_reading_value', 'work_reference', 'workshop_partner_id', 'technician_name'}
SNAPSHOTS = {'policy_snapshot', 'service_km', 'service_hours', 'next_service_date', 'next_service_km', 'next_service_hours', 'hour_reading_id', 'service_date', 'applied_summary'}


class FluidService(models.Model):
    _inherit = 'fleetone.fluid.ticket'
    catalogue_category_id = fields.Many2one(related='fluid_type_id.category_id', store=True, readonly=True, string='Fluid Category')
    requirement_id = fields.Many2one('fleetone.fluid.requirement', ondelete='restrict', index=True)
    fluid_product_id = fields.Many2one('fleetone.fluid.product', ondelete='restrict', index=True)
    service_kind = fields.Selection([('top_up', 'Top-up / Consumption'), ('replacement', 'Drain & Refill / Replacement'), ('initial_fill', 'Initial Fill')], required=True, default='top_up', index=True)
    quantity_exception_reason = fields.Text(string='Quantity Exception Reason')
    work_reference = fields.Char(string='Work Order / Repair Reference')
    workshop_partner_id = fields.Many2one('res.partner', ondelete='restrict', string='Workshop / Supplier')
    technician_name = fields.Char(string='Technician / Operator')
    hour_meter_id = fields.Many2one('fleetone.vehicle.meter', ondelete='restrict', string='Additional Hour Meter')
    hour_reading_value = fields.Float(string='Additional Hour Reading')
    hour_reading_id = fields.Many2one('fleetone.vehicle.meter.line', readonly=True, copy=False, ondelete='restrict')
    service_date = fields.Date(readonly=True, copy=False, string='Service Calendar Date')
    service_km = fields.Float(readonly=True, copy=False, string='Service Lifetime km')
    service_hours = fields.Float(readonly=True, copy=False, string='Service Lifetime Hours')
    next_service_date = fields.Date(readonly=True, copy=False)
    next_service_km = fields.Float(readonly=True, copy=False)
    next_service_hours = fields.Float(readonly=True, copy=False)
    applied_summary = fields.Text(compute='_compute_applied_summary', string='Applied Policy Summary')
    policy_snapshot = fields.Text(readonly=True, copy=False, string='Applied Policy / Product Snapshot')

    @api.model
    def _prepare_ticket_defaults(self, vals):
        values = dict(vals)
        req = self.env['fleetone.fluid.requirement'].browse(values.get('requirement_id', self.env.context.get('default_requirement_id'))).exists()
        product_id = values.get('fluid_product_id', self.env.context.get('default_fluid_product_id'))
        product = self.env['fleetone.fluid.product'].browse(product_id or (req.preferred_product_id.id if req else False)).exists()
        if req:
            for key, value in {'requirement_id': req.id, 'vehicle_id': req.current_vehicle_id.id, 'component_id': req.component_id.id or False,
                'fluid_type_id': req.fluid_type_id.id, 'service_kind': 'top_up' if req.replenishment_only else 'replacement'}.items():
                values.setdefault(key, value)
        if product:
            for key, value in {'fluid_product_id': product.id, 'fluid_type_id': product.fluid_type_id.id,
                'uom_id': product.uom_id.id, 'part_id': product.part_id.id or False}.items():
                values.setdefault(key, value)
            if req:
                values.setdefault('quantity', req.uom_id._compute_quantity(req.capacity, product.uom_id))
        return super()._prepare_ticket_defaults(values)

    @api.model_create_multi
    def create(self, vals_list):
        if any(SNAPSHOTS.intersection(vals) for vals in vals_list):
            raise AccessError(_('Fluid Service snapshots are created only by posting.'))
        return super().create(vals_list)

    def write(self, vals):
        if not self._is_internal_lifecycle():
            if SNAPSHOTS.intersection(vals):
                raise AccessError(_('Fluid Service snapshots are workflow-controlled.'))
            if INPUTS.intersection(vals) and any(rec.state != 'draft' for rec in self):
                raise AccessError(_('Fluid Service inputs are locked after validation.'))
        return super().write(vals)

    @api.onchange('requirement_id')
    def _onchange_requirement(self):
        if self.requirement_id:
            req = self.requirement_id
            self.vehicle_id, self.component_id, self.fluid_type_id = req.current_vehicle_id, req.component_id, req.fluid_type_id
            self.fluid_product_id = req.preferred_product_id
            self.service_kind = 'top_up' if req.replenishment_only else 'replacement'
            self.uom_id = req.preferred_product_id.uom_id or req.uom_id
            self.quantity = req.uom_id._compute_quantity(req.capacity, self.uom_id)
            self.part_id = req.preferred_product_id.part_id
            self.meter_id = self.vehicle_id.fleetone_primary_meter_id
            self.meter_reading_value = self.meter_id.current_value if self.meter_id else 0
            hour = self.env['fleetone.vehicle.meter'].search([('vehicle_id', '=', self.vehicle_id.id), ('active', '=', True), ('state', '=', 'active'), ('meter_type', '=', 'hours')], order='is_primary desc, id', limit=1)
            self.hour_meter_id = hour if req.interval_hours and self.meter_id.meter_type != 'hours' else False
            self.hour_reading_value = self.hour_meter_id.current_value if self.hour_meter_id else 0

    @api.onchange('fluid_product_id')
    def _onchange_fluid_product(self):
        if self.fluid_product_id:
            self.fluid_type_id = self.fluid_product_id.fluid_type_id
            self.part_id, self.uom_id = self.fluid_product_id.part_id, self.fluid_product_id.uom_id

    @api.onchange('fluid_type_id')
    def _onchange_fluid_type_id(self):
        result = super()._onchange_fluid_type_id()
        if self.fluid_product_id:
            if self.fluid_product_id.fluid_type_id == self.fluid_type_id:
                self.part_id, self.uom_id = self.fluid_product_id.part_id, self.fluid_product_id.uom_id
            else:
                self.fluid_product_id = False
        return result

    @api.constrains('requirement_id', 'fluid_product_id', 'company_id', 'vehicle_id', 'component_id', 'fluid_type_id', 'part_id', 'uom_id', 'hour_meter_id', 'hour_reading_value', 'workshop_partner_id')
    def _check_catalogue_inputs(self):
        for rec in self.filtered(lambda r: r.state in ('draft', 'validated', 'waiting_stock')):
            req, product = rec.requirement_id, rec.fluid_product_id
            for linked in (req, product, rec.workshop_partner_id):
                scope(rec, linked)
            if rec.fluid_type_id.require_catalogue and (not req or not product):
                raise ValidationError(_('This Fluid Type requires both Product and Requirement.'))
            if req:
                if not product:
                    raise ValidationError(_('Requirement-controlled service requires a Fluid Product.'))
                if req.current_vehicle_id != rec.vehicle_id or req.component_id != rec.component_id:
                    raise ValidationError(_('Ticket must match the Requirement current Unit and Component Instance.'))
                if req.fluid_type_id != rec.fluid_type_id or req.specification_id not in product.specification_ids:
                    raise ValidationError(_('Product must explicitly cover the Requirement Type and Specification.'))
            if product:
                if product.fluid_type_id != rec.fluid_type_id or product.uom_id != rec.uom_id:
                    raise ValidationError(_('Use the Product Fluid Type and consumption UoM. Pack size is not a quantity multiplier.'))
                if rec.inventory_mode == 'stock' and product.part_id != rec.part_id:
                    raise ValidationError(_('Stock-issued Product must use its linked Inventory Part.'))
            if rec.hour_meter_id:
                meter = rec.hour_meter_id
                if meter == rec.meter_id or meter.vehicle_id != rec.vehicle_id or meter.company_id != rec.company_id or meter.meter_type != 'hours':
                    raise ValidationError(_('Additional Hour Meter must be a different Hours meter of this Unit/company.'))
                if not math.isfinite(rec.hour_reading_value) or rec.hour_reading_value < 0:
                    raise ValidationError(_('Hour Reading must be finite and nonnegative.'))

    def _service_preflight(self):
        self.ensure_one()
        self._check_catalogue_inputs()
        req, product = self.requirement_id, self.fluid_product_id
        if not req and not product:
            return
        if not product or not product.active or not product.approved or not product.fluid_type_id.active or not product.fluid_type_id.category_id.active:
            raise ValidationError(_('Use an active, approved Product with active Type and Category.'))
        if not product.specification_ids.filtered('active'):
            raise ValidationError(_('Product must have an active approved Specification.'))
        if not req:
            return
        if not req.active or not req.specification_id.active:
            raise ValidationError(_('Requirement and Specification must be active.'))
        if req.replenishment_only and self.service_kind != 'top_up':
            raise ValidationError(_('Replenishment Only Requirements use Top-up / Consumption.'))
        actual = self.uom_id._compute_quantity(self.quantity, req.uom_id)
        outlier = quantity_outlier(actual, req.capacity, req.quantity_tolerance) if self.service_kind in ('replacement', 'initial_fill') else actual > req.capacity + 1e-8
        if outlier:
            if not (self.quantity_exception_reason or '').strip():
                raise ValidationError(_('Quantity exceeds capacity/tolerance. Enter a reason and ask a Fluid Manager to validate and post.'))
            self._require_fluid_manager()
        if self.service_kind in ('replacement', 'initial_fill'):
            if req.interval_km and (not self.meter_id or self.meter_id.meter_type != 'odometer'):
                raise ValidationError(_('Distance-based replacement requires an Odometer as primary Ticket Meter.'))
            if req.interval_hours and self.meter_id.meter_type != 'hours' and not self.hour_meter_id:
                raise ValidationError(_('Hour-based replacement requires a primary or additional Hour Meter.'))
            for meter in self.meter_id | self.hour_meter_id:
                if not meter.active or meter.state != 'active':
                    raise ValidationError(_('Service Meters must be active.'))
            if not self.company_id.fleetone_fluid_post_meter_reading and (req.interval_km or req.interval_hours):
                raise ValidationError(_('Enable Post Meter Reading for counter-based replacement evidence.'))

    def _evaluate_validation(self):
        result = super()._evaluate_validation()
        if result[0] != 'error':
            self._service_preflight()
        return result

    def _lock_fluid_requirement(self):
        ids = sorted(set(self.mapped('requirement_id').ids))
        if ids:
            self.env.cr.execute('SELECT id FROM fleetone_fluid_requirement WHERE id IN %s ORDER BY id FOR UPDATE', (tuple(ids),))
            self.mapped('requirement_id').invalidate_recordset()

    def action_post(self):
        with self.env.cr.savepoint():
            self._lock_fluid_requirement()
            for rec in self.filtered(lambda r: r.state in ('draft', 'validated', 'waiting_stock')):
                rec._service_preflight()
            return super().action_post()

    def action_sync_stock_result(self):
        with self.env.cr.savepoint():
            self._lock_fluid_requirement()
            return super().action_sync_stock_result()

    def _finalize_posting(self):
        self.ensure_one()
        if self.state == 'posted':
            return True
        self._service_preflight()
        req, product = self.requirement_id, self.fluid_product_id
        values = {}
        if req:
            hour_reading = self.env['fleetone.vehicle.meter.line']
            if self.hour_meter_id:
                hour_reading = self.env['fleetone.vehicle.meter'].create_reading_from_source(self.vehicle_id,
                    self.hour_reading_value, reading_date=self.transaction_date, source='fluid', reference=self.name,
                    post=self.company_id.fleetone_fluid_post_meter_reading, meter=self.hour_meter_id, source_model=self._name, source_res_id=self.id)
            distance = kilometres(self.meter_lifetime_value, self.meter_id.uom) if self.meter_id.meter_type == 'odometer' else 0
            hours = self.meter_lifetime_value if self.meter_id.meter_type == 'hours' else (hour_reading.value + self.hour_meter_id.reading_offset if hour_reading else 0)
            day = fields.Datetime.context_timestamp(self.with_context(tz=req.service_timezone), self.transaction_date).date()
            reset = self.service_kind in ('replacement', 'initial_fill')
            values.update({'hour_reading_id': hour_reading.id or False, 'service_date': day,
                'service_km': distance, 'service_hours': hours,
                'next_service_date': calendar_due(day, req.interval_months, req.interval_days) if reset else False,
                'next_service_km': distance + req.interval_km if reset and req.interval_km else 0,
                'next_service_hours': hours + req.interval_hours if reset and req.interval_hours else 0})
        if req or product:
            snapshot = {'category': self.fluid_type_id.category_id.name, 'type': self.fluid_type_id.name,
                'product': product.name, 'product_code': product.code, 'approval_reference': product.approval_reference,
                'quantity': self.quantity, 'uom': self.uom_id.display_name, 'service_kind': self.service_kind}
            if req:
                snapshot.update({'requirement': req.code, 'service_point': req.service_point, 'specification': req.specification_id.name,
                    'viscosity': req.specification_id.viscosity, 'api': req.specification_id.api_classification,
                    'acea': req.specification_id.acea_classification, 'oem': req.specification_id.oem_approval,
                    'capacity': req.capacity, 'capacity_uom': req.uom_id.display_name, 'tolerance_percent': req.quantity_tolerance,
                    'interval_km': req.interval_km, 'interval_hours': req.interval_hours, 'interval_months': req.interval_months,
                    'interval_days': req.interval_days, 'service_timezone': req.service_timezone, 'policy_basis': req.operating_policy,
                    'component': self.component_id.serial_no if self.component_id else False, 'unit': self.vehicle_id.fleetone_unit_id})
            values['policy_snapshot'] = json.dumps(snapshot, ensure_ascii=False, sort_keys=True)
            self._internal_write(values)
        return super()._finalize_posting()

    def _previous_comparable_ticket(self):
        self.ensure_one()
        if not self.requirement_id:
            return super()._previous_comparable_ticket()
        domain = [('company_id', '=', self.company_id.id), ('requirement_id', '=', self.requirement_id.id),
            ('vehicle_id', '=', self.vehicle_id.id), ('state', '=', 'posted'), ('transaction_date', '<=', self.transaction_date)]
        if self.service_kind in ('replacement', 'initial_fill'):
            domain.append(('service_kind', 'in', ['replacement', 'initial_fill']))
        if self.meter_id:
            domain += [('meter_id.meter_type', '=', self.meter_id.meter_type), ('meter_id.uom', '=', self.meter_id.uom)]
        else:
            domain.append(('meter_id', '=', False))
        return self.search(domain, order='transaction_date desc, id desc').filtered(lambda t:
            t.transaction_date < self.transaction_date or (t.transaction_date == self.transaction_date and t.id < self.id))[:1]

    def _fluid_policy_values(self):
        self.ensure_one()
        try:
            return json.loads(self.policy_snapshot or '{}')
        except (ValueError, TypeError):
            return {}

    @api.depends('policy_snapshot')
    def _compute_applied_summary(self):
        for rec in self:
            value = rec._fluid_policy_values()
            if not value:
                rec.applied_summary = _('No applied catalogue snapshot / review legacy evidence.')
                continue
            rec.applied_summary = '\n'.join([
                _('Category: %s') % value.get('category', ''),
                _('Fluid Type: %s') % value.get('type', ''),
                _('Product: %s') % value.get('product', ''),
                _('Specification: %s') % value.get('specification', ''),
                _('Quantity: %s %s') % (value.get('quantity', ''), value.get('uom', '')),
                _('Capacity: %s %s') % (value.get('capacity', ''), value.get('capacity_uom', '')),
                _('Intervals: %s km / %s h / %s months / %s days') % tuple(value.get('interval_' + key, 0) for key in ('km', 'hours', 'months', 'days')),
                _('Approval Reference: %s') % value.get('approval_reference', '')])
