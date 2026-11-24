import math
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError
from .common import require_pm_manager
from .service_policy_math import attention, distance_value

POLICY_FIELDS = {'expected_service_quantity', 'service_medium', 'due_soon_hours', 'operating_policy', 'quantity_tolerance_percent', 'service_product_id', 'upcoming_days', 'service_policy_enabled', 'upcoming_hours', 'interval_months', 'service_kind', 'due_soon_days', 'service_uom_id', 'upcoming_distance', 'due_soon_distance'}
POLICY_FIELDS.update({'aux_product_id', 'aux_uom_id', 'aux_expected_quantity'})

def validate_policy(record):
    if record.interval_months < 0 or (record.interval_months and record.interval_days):
        raise ValidationError(_('Select calendar months or calendar days; do not combine both.'))
    numeric = (record.expected_service_quantity, record.aux_expected_quantity, record.quantity_tolerance_percent,
        record.upcoming_distance, record.upcoming_hours, record.upcoming_days,
        record.due_soon_distance, record.due_soon_hours, record.due_soon_days)
    if any(not math.isfinite(v) or v < 0 for v in numeric):
        raise ValidationError(_('Service quantities and thresholds must be finite and non-negative.'))
    if record.service_product_id.company_id and record.service_product_id.company_id != record.company_id:
        raise ValidationError(_('Service Product must be shared or in the PM company.'))
    if record.aux_product_id:
        if record.aux_product_id == record.service_product_id or not record.aux_uom_id or record.aux_expected_quantity <= 0:
            raise ValidationError(_('Auxiliary product must differ from the service product and requires positive quantity/UoM.'))
        if record.aux_product_id.company_id and record.aux_product_id.company_id != record.company_id:
            raise ValidationError(_('Auxiliary product must belong to the PM company or be shared.'))
        record.aux_product_id.uom_id._compute_quantity(1, record.aux_uom_id)
    elif record.aux_expected_quantity:
        raise ValidationError(_('Choose the required auxiliary product.'))
    if record.service_policy_enabled:
        if not record.service_product_id or not record.service_uom_id or record.expected_service_quantity <= 0:
            raise ValidationError(_('Product service policy requires Product, Quantity UoM and a positive expected quantity.'))
        # Native UoM owner validates conversion compatibility.
        record.service_product_id.uom_id._compute_quantity(1, record.service_uom_id)
        if any(early < soon for early, soon in ((record.upcoming_distance, record.due_soon_distance),
                    (record.upcoming_hours, record.due_soon_hours), (record.upcoming_days, record.due_soon_days))):
            raise ValidationError(_('Upcoming thresholds cannot be less than Due Soon thresholds.'))

class PMServiceGroupLine(models.Model):
    _inherit = 'fleetone.pm.group.line'
    aux_product_id = fields.Many2one('product.product', string='Required Auxiliary Product', ondelete='restrict')
    aux_uom_id = fields.Many2one('uom.uom', string='Auxiliary Quantity UoM', ondelete='restrict')
    aux_expected_quantity = fields.Float(string='Required Auxiliary Quantity', default=0, digits=(16, 3))
    interval_months = fields.Integer(string='Service Calendar Months', default=0, tracking=True)
    service_policy_enabled = fields.Boolean(string='Product / Quantity Service Policy', default=False, tracking=True)
    service_kind = fields.Selection([('fluid', 'Fluid Replacement'), ('filter', 'Filter Replacement'), ('inspection', 'Inspection'), ('other', 'Other Service')], default='fluid', required=True)
    service_medium = fields.Char(string='Service Medium / Type', help='Example: Engine Oil, Coolant, Brake Fluid.')
    service_product_id = fields.Many2one('product.product', string='Service Product', ondelete='restrict')
    service_uom_id = fields.Many2one('uom.uom', string='Service Quantity UoM', ondelete='restrict')
    expected_service_quantity = fields.Float(string='Expected Service Quantity', digits=(16, 3), default=0)
    quantity_tolerance_percent = fields.Float(string='Quantity Tolerance (%)', default=10)
    operating_policy = fields.Text(string='Operating Policy / Approval Basis')
    upcoming_distance = fields.Float(string='Upcoming Distance', default=2000)
    upcoming_hours = fields.Float(string='Upcoming Hours', default=50)
    upcoming_days = fields.Integer(string='Upcoming Days', default=30)
    due_soon_distance = fields.Float(string='Due Soon Distance', default=500)
    due_soon_hours = fields.Float(string='Due Soon Hours', default=20)
    due_soon_days = fields.Integer(string='Due Soon Days', default=5)

    @api.constrains(*POLICY_FIELDS, 'interval_days', 'company_id')
    def _check_service_policy(self):
        for line in self:
            validate_policy(line)

    def _prepare_schedule_values(self, vehicle):
        values = super()._prepare_schedule_values(vehicle)
        for key in POLICY_FIELDS:
            field = self._fields[key]
            values[key] = self[key].id if field.type == 'many2one' else self[key]
        return values

class PMServiceSchedule(models.Model):
    _inherit = 'fleetone.vehicle.pm.schedule'
    aux_product_id = fields.Many2one('product.product', string='Required Auxiliary Product', ondelete='restrict')
    aux_uom_id = fields.Many2one('uom.uom', string='Auxiliary Quantity UoM', ondelete='restrict')
    aux_expected_quantity = fields.Float(string='Required Auxiliary Quantity', default=0, digits=(16, 3))
    interval_months = fields.Integer(string='Service Calendar Months', default=0, tracking=True)
    service_policy_enabled = fields.Boolean(string='Product / Quantity Service Policy', default=False, tracking=True)
    service_kind = fields.Selection([('fluid', 'Fluid Replacement'), ('filter', 'Filter Replacement'), ('inspection', 'Inspection'), ('other', 'Other Service')], default='fluid', required=True)
    service_medium = fields.Char(string='Service Medium / Type', help='Example: Engine Oil, Coolant, Brake Fluid.')
    service_product_id = fields.Many2one('product.product', string='Service Product', ondelete='restrict')
    service_uom_id = fields.Many2one('uom.uom', string='Service Quantity UoM', ondelete='restrict')
    expected_service_quantity = fields.Float(string='Expected Service Quantity', digits=(16, 3), default=0)
    quantity_tolerance_percent = fields.Float(string='Quantity Tolerance (%)', default=10)
    operating_policy = fields.Text(string='Operating Policy / Approval Basis')
    upcoming_distance = fields.Float(string='Upcoming Distance', default=2000)
    upcoming_hours = fields.Float(string='Upcoming Hours', default=50)
    upcoming_days = fields.Integer(string='Upcoming Days', default=30)
    due_soon_distance = fields.Float(string='Due Soon Distance', default=500)
    due_soon_hours = fields.Float(string='Due Soon Hours', default=20)
    due_soon_days = fields.Integer(string='Due Soon Days', default=5)
    service_distance_uom = fields.Char(compute='_compute_service_distance_uom', string='PM Distance Basis')
    service_attention = fields.Selection([('inactive', 'Inactive'), ('normal', 'Normal'), ('upcoming', 'Upcoming'), ('due_soon', 'Due Soon'), ('due', 'Due'), ('overdue', 'Overdue')], compute='_compute_service_attention', search='_search_service_attention', string='Service Attention')

    @api.constrains(*POLICY_FIELDS, 'interval_days', 'company_id')
    def _check_service_policy(self):
        for schedule in self:
            validate_policy(schedule)

    @api.model_create_multi
    def create(self, vals_list):
        if not self._is_internal() and any(POLICY_FIELDS.intersection(values) for values in vals_list):
            require_pm_manager(self.env)
        return super().create(vals_list)

    def write(self, values):
        if POLICY_FIELDS.intersection(values) and not self._is_internal():
            require_pm_manager(self.env)
        return super().write(values)

    def _service_distance_uom(self):
        self.ensure_one()
        latest = self.completion_ids[:1] if self.history_confirmed else self.env['fleetone.pm.completion']
        if latest and latest.policy_distance_uom:
            return latest.policy_distance_uom
        meter = self._find_current_meter('odometer')
        return meter.uom if meter else self.vehicle_id.odometer_unit

    @api.depends('vehicle_id', 'history_confirmed', 'completion_ids.policy_distance_uom')
    def _compute_service_distance_uom(self):
        for schedule in self:
            schedule.service_distance_uom = schedule._service_distance_uom()

    def _unit_distance_to_pm_value(self, value):
        self.ensure_one()
        return distance_value(value, self.vehicle_id.odometer_unit, self._service_distance_uom())

    def _get_vehicle_odometer_best_effort(self):
        self.ensure_one()
        meter = self._find_current_meter('odometer')
        return distance_value(meter.current_effective_value, meter.uom, self._service_distance_uom()) if meter else 0

    def _service_interval_values(self):
        self.ensure_one()
        values = {key: self['interval_' + key] for key in ('months', 'days', 'miles', 'hours', 'fuel', 'other')}
        latest = self.completion_ids[:1] if self.history_confirmed else self.env['fleetone.pm.completion']
        if latest and latest.service_policy_snapshot:
            values = {key: latest['policy_interval_' + key] for key in values}
        return values

    def _pm_buffers(self):
        buffers = super()._pm_buffers()
        if len(self) == 1 and self.service_policy_enabled:
            buffers.update(miles=self.due_soon_distance, hours=self.due_soon_hours, days=self.due_soon_days)
        return buffers

    @api.depends('due_status', 'next_due_date', 'next_due_miles', 'next_due_hours',
                 'current_miles', 'current_hours', 'service_policy_enabled',
                 'upcoming_distance', 'upcoming_hours', 'upcoming_days')
    def _compute_service_attention(self):
        for schedule in self:
            remaining = (schedule.next_due_miles - schedule.current_miles if schedule.next_due_miles > 0 else None,
                schedule.next_due_hours - schedule.current_hours if schedule.next_due_hours > 0 else None,
                (schedule.next_due_date - fields.Date.context_today(schedule)).days if schedule.next_due_date else None)
            notice = (schedule.upcoming_distance, schedule.upcoming_hours, schedule.upcoming_days) if schedule.service_policy_enabled else (0, 0, 0)
            schedule.service_attention = attention(schedule.due_status, remaining, notice)

    @api.model
    def _search_service_attention(self, operator, value):
        if operator not in ('=', '!=', 'in', 'not in'):
            raise ValidationError(_('Unsupported Service Attention search operator.'))
        wanted = set(value if isinstance(value, (list, tuple)) else [value])
        negative = operator in ('!=', 'not in')
        records = self.search([('company_id', 'in', self.env.companies.ids)])
        ids = records.filtered(lambda row: (row.service_attention in wanted) != negative).ids
        return [('id', 'in', ids)]
