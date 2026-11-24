"""Vehicle/component fluid points with projections from posted replacement evidence."""
import math
import pytz
from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError
from .fluid_catalogue import scope, require_manager
from .fluid_policy_math import due_status, kilometres


class FluidRequirement(models.Model):
    _name = 'fleetone.fluid.requirement'
    _inherit = 'fleetone.fluid.master.mixin'
    _description = 'Vehicle / Component Fluid Requirement'
    _order = 'code, id'
    _catalogue_code_unique = models.Constraint("UNIQUE(company_id, code)", "Fluid catalogue code must be unique within the company.")
    company_id = fields.Many2one('res.company', required=True, default=lambda self: self.env.company)
    target_scope = fields.Selection([('vehicle', 'Vehicle Point'), ('component', 'Component Instance')], required=True, default='vehicle')
    vehicle_id = fields.Many2one('fleet.vehicle', ondelete='restrict', string='Vehicle Point Unit')
    component_id = fields.Many2one('fleetone.component.registry', ondelete='restrict', string='Component Instance')
    current_vehicle_id = fields.Many2one('fleet.vehicle', compute='_compute_current_vehicle', string='Current Unit')
    service_point = fields.Char(required=True, string='Service Point / Reservoir')
    fluid_type_id = fields.Many2one('fleetone.fluid.type', required=True, ondelete='restrict')
    specification_id = fields.Many2one('fleetone.fluid.specification', required=True, ondelete='restrict')
    preferred_product_id = fields.Many2one('fleetone.fluid.product', ondelete='restrict')
    uom_id = fields.Many2one('uom.uom', required=True, ondelete='restrict')
    capacity = fields.Float(required=True, string='Service Fill Capacity')
    minimum_level = fields.Float(string='Minimum Level / Quantity')
    maximum_level = fields.Float(string='Maximum Level / Quantity')
    quantity_tolerance = fields.Float(default=10, string='Quantity Tolerance (%)')
    replenishment_only = fields.Boolean(string='Consumption / Replenishment Only')
    interval_km = fields.Float(string='Replacement Interval (km)')
    interval_hours = fields.Float(string='Replacement Interval (hours)')
    interval_months = fields.Integer(string='Replacement Calendar Months')
    interval_days = fields.Integer(string='Replacement Calendar Days')
    upcoming_km = fields.Float(default=2000)
    upcoming_hours = fields.Float(default=50)
    upcoming_days = fields.Integer(default=30)
    due_soon_km = fields.Float(default=500)
    due_soon_hours = fields.Float(default=20)
    due_soon_days = fields.Integer(default=5)
    service_timezone = fields.Char(required=True, default='Asia/Jakarta', string='Service Calendar Timezone')
    operating_policy = fields.Text(required=True, string='OEM / Operating Policy Basis')
    ticket_ids = fields.One2many('fleetone.fluid.ticket', 'requirement_id', string='Fluid Service / Consumption')
    last_replacement_id = fields.Many2one('fleetone.fluid.ticket', compute='_compute_due')
    next_due_date = fields.Date(compute='_compute_due')
    next_due_km = fields.Float(compute='_compute_due')
    next_due_hours = fields.Float(compute='_compute_due')
    remaining_km = fields.Float(compute='_compute_due')
    remaining_hours = fields.Float(compute='_compute_due')
    status = fields.Selection([(x, y) for x, y in [
        ('inactive', 'Inactive'), ('consumption_only', 'Consumption Only'), ('no_baseline', 'No Replacement Baseline'),
        ('data_review', 'Meter Basis Review'), ('normal', 'Normal'), ('upcoming', 'Upcoming'),
        ('due_soon', 'Due Soon'), ('due', 'Due'), ('overdue', 'Overdue')]], compute='_compute_due', search='_search_status')

    @api.depends('target_scope', 'vehicle_id', 'component_id.vehicle_id', 'component_id.state')
    def _compute_current_vehicle(self):
        for rec in self:
            rec.current_vehicle_id = rec.vehicle_id if rec.target_scope == 'vehicle' else (rec.component_id.vehicle_id if rec.component_id.state == 'installed' else False)

    @api.constrains('company_id', 'target_scope', 'vehicle_id', 'component_id', 'fluid_type_id', 'specification_id', 'preferred_product_id', 'uom_id')
    def _check_requirement_scope(self):
        for rec in self:
            if rec.target_scope == 'vehicle':
                if not rec.vehicle_id or rec.component_id:
                    raise ValidationError(_('Vehicle Point requires a Unit and no Component Instance.'))
                if not rec.vehicle_id.fleetone_unit_id or rec.vehicle_id.company_id != rec.company_id:
                    raise ValidationError(_('Requirement Unit must be a managed Unit of the same company.'))
            else:
                if not rec.component_id or rec.vehicle_id:
                    raise ValidationError(_('Component Requirement requires a Component Instance and no fixed Vehicle Point Unit.'))
                if rec.component_id.company_id != rec.company_id:
                    raise ValidationError(_('Component and Requirement must have the same company.'))
            for linked in (rec.fluid_type_id, rec.specification_id, rec.preferred_product_id):
                scope(rec, linked)
            if rec.specification_id.fluid_type_id != rec.fluid_type_id:
                raise ValidationError(_('Requirement Specification must match its Fluid Type.'))
            if not rec.uom_id._has_common_reference(rec.fluid_type_id.uom_id):
                raise ValidationError(_('Requirement UoM must be compatible with the Fluid Type UoM.'))
            if rec.preferred_product_id:
                product = rec.preferred_product_id
                if product.fluid_type_id != rec.fluid_type_id or rec.specification_id not in product.specification_ids:
                    raise ValidationError(_('Preferred Product must explicitly cover the required Specification.'))
                if not product.approved or not product.active:
                    raise ValidationError(_('Preferred Product must be approved and active.'))

    @api.constrains('active', 'company_id', 'target_scope', 'vehicle_id', 'component_id', 'fluid_type_id', 'service_point')
    def _check_unique_active_point(self):
        for rec in self.filtered('active'):
            if not (rec.service_point or '').strip() or rec.service_point != rec.service_point.strip():
                raise ValidationError(_('Service Point must be nonempty without leading/trailing spaces.'))
            if self.search_count([('id', '!=', rec.id), ('active', '=', True), ('company_id', '=', rec.company_id.id),
                ('target_scope', '=', rec.target_scope), ('vehicle_id', '=', rec.vehicle_id.id or False),
                ('component_id', '=', rec.component_id.id or False), ('fluid_type_id', '=', rec.fluid_type_id.id),
                ('service_point', '=', rec.service_point)]):
                raise ValidationError(_('Only one active Requirement is allowed per target, Fluid Type and Service Point.'))

    @api.constrains('capacity', 'minimum_level', 'maximum_level', 'quantity_tolerance', 'interval_km', 'interval_hours', 'interval_months', 'interval_days',
        'replenishment_only', 'upcoming_km', 'upcoming_hours', 'upcoming_days', 'due_soon_km', 'due_soon_hours', 'due_soon_days')
    def _check_requirement_numbers(self):
        for rec in self:
            values = [rec.capacity, rec.minimum_level, rec.maximum_level, rec.quantity_tolerance, rec.interval_km, rec.interval_hours,
                rec.interval_months, rec.interval_days, rec.upcoming_km, rec.upcoming_hours, rec.upcoming_days,
                rec.due_soon_km, rec.due_soon_hours, rec.due_soon_days]
            if any(not math.isfinite(v) or v < 0 for v in values) or rec.capacity <= 0:
                raise ValidationError(_('Capacity must be positive; all requirement thresholds must be finite and nonnegative.'))
            if rec.maximum_level and (rec.minimum_level > rec.maximum_level or rec.maximum_level > rec.capacity):
                raise ValidationError(_('Minimum/maximum level must be ordered within the configured service capacity.'))
            if rec.quantity_tolerance > 100:
                raise ValidationError(_('Quantity Tolerance must be between 0 and 100 percent.'))
            if rec.minimum_level > rec.capacity:
                raise ValidationError(_('Minimum Level cannot exceed Capacity.'))
            if rec.interval_months and rec.interval_days:
                raise ValidationError(_('Use Calendar Months OR Calendar Days.'))
            if not rec.replenishment_only and not any([rec.interval_km, rec.interval_hours, rec.interval_months, rec.interval_days]):
                raise ValidationError(_('Configure at least one replacement interval or choose Replenishment Only.'))
            if rec.replenishment_only and any([rec.interval_km, rec.interval_hours, rec.interval_months, rec.interval_days]):
                raise ValidationError(_('Replenishment Only must not define replacement intervals.'))
            if any(a < b for a, b in [(rec.upcoming_km, rec.due_soon_km), (rec.upcoming_hours, rec.due_soon_hours), (rec.upcoming_days, rec.due_soon_days)]):
                raise ValidationError(_('Upcoming thresholds must be at least the Due Soon thresholds.'))

    @api.constrains('service_timezone')
    def _check_service_timezone(self):
        for rec in self:
            if rec.service_timezone not in pytz.all_timezones_set:
                raise ValidationError(_('Use an IANA timezone such as Asia/Jakarta or Asia/Makassar.'))

    def write(self, vals):
        require_manager(self.env)
        protected = {'company_id', 'target_scope', 'vehicle_id', 'component_id', 'service_point', 'fluid_type_id', 'specification_id', 'uom_id', 'replenishment_only', 'service_timezone'}
        if protected.intersection(vals) and self.env['fleetone.fluid.ticket'].with_context(active_test=False).search_count([('requirement_id', 'in', self.ids)]):
            raise UserError(_('Used Requirement identity is fixed. Create a new Requirement revision.'))
        policy = {'capacity', 'quantity_tolerance', 'interval_km', 'interval_hours', 'interval_months', 'interval_days', 'preferred_product_id', 'replenishment_only', 'operating_policy'}
        if policy.intersection(vals) and self.env['fleetone.fluid.ticket'].search_count([
            ('requirement_id', 'in', self.ids), ('state', 'in', ['draft', 'validated', 'waiting_stock'])]):
            raise UserError(_('Finish or cancel open Fluid Tickets before changing Requirement policy.'))
        return super().write(vals)

    @api.depends('active', 'replenishment_only', 'current_vehicle_id', 'ticket_ids.state', 'ticket_ids.transaction_date', 'ticket_ids.service_kind',
        'ticket_ids.next_service_date', 'ticket_ids.next_service_km', 'ticket_ids.next_service_hours',
        'upcoming_km', 'upcoming_hours', 'upcoming_days', 'due_soon_km', 'due_soon_hours', 'due_soon_days',
        'current_vehicle_id.fleetone_meter_ids.line_ids.state', 'current_vehicle_id.fleetone_meter_ids.line_ids.value',
        'current_vehicle_id.fleetone_meter_ids.line_ids.date', 'current_vehicle_id.fleetone_meter_ids.reading_offset', 'current_vehicle_id.fleetone_meter_ids.active',
        'current_vehicle_id.fleetone_meter_ids.state', 'current_vehicle_id.fleetone_meter_ids.is_primary', 'current_vehicle_id.fleetone_meter_ids.uom')
    def _compute_due(self):
        meters = self.env['fleetone.vehicle.meter']
        for rec in self:
            rec.last_replacement_id = False
            rec.next_due_date = False
            rec.next_due_km = rec.next_due_hours = rec.remaining_km = rec.remaining_hours = 0
            last = rec.ticket_ids.filtered(lambda t: t.state in ('posted', 'waiting_void_stock') and t.service_kind in ('replacement', 'initial_fill') and t.policy_snapshot).sorted(
                key=lambda t: (t.transaction_date, t.id), reverse=True)[:1]
            if not rec.active:
                rec.status = 'inactive'; continue
            if rec.replenishment_only:
                rec.status = 'consumption_only'; continue
            if not last:
                rec.status = 'no_baseline'; continue
            rec.last_replacement_id = last
            rec.next_due_date, rec.next_due_km, rec.next_due_hours = last.next_service_date, last.next_service_km, last.next_service_hours
            remaining = [None, None, (last.next_service_date - fields.Date.context_today(rec.with_context(tz=rec.service_timezone))).days if last.next_service_date else None]
            review = bool((last.next_service_km or last.next_service_hours) and rec.current_vehicle_id != last.vehicle_id)
            for typ, target, idx in [('odometer', last.next_service_km, 0), ('hours', last.next_service_hours, 1)]:
                if not target:
                    continue
                meter = meters.search([('vehicle_id', '=', rec.current_vehicle_id.id), ('active', '=', True), ('state', '=', 'active'), ('meter_type', '=', typ)], order='is_primary desc, id', limit=1) if rec.current_vehicle_id else meters.browse()
                if not meter or not meter.last_line_id or review:
                    review = True; continue
                value = kilometres(meter.current_effective_value, meter.uom) if typ == 'odometer' else meter.current_effective_value
                if value < (last.service_km if idx == 0 else last.service_hours) - 1e-6:
                    review = True; continue
                remaining[idx] = target - value
            rec.remaining_km, rec.remaining_hours = remaining[0] or 0, remaining[1] or 0
            result = due_status(remaining, [rec.due_soon_km, rec.due_soon_hours, rec.due_soon_days], [rec.upcoming_km, rec.upcoming_hours, rec.upcoming_days])
            # A calendar deadline still takes precedence if a meter basis is under review.
            rec.status = result if result in ('due', 'overdue') else 'data_review' if review else result

    @api.model
    def _search_status(self, operator, value):
        if operator not in ('=', '!=', 'in', 'not in'):
            raise ValidationError(_('Unsupported Fluid Requirement status search.'))
        wanted = set(value if isinstance(value, (list, tuple)) else [value])
        rows = self.search([('company_id', 'in', self.env.companies.ids)])
        negate = operator in ('!=', 'not in')
        return [('id', 'in', rows.filtered(lambda r: (r.status in wanted) != negate).ids)]

    def action_new_ticket(self):
        self.ensure_one()
        self.env['fleetone.fluid.ticket']._require_fluid_user()
        self.check_access('read')
        if not self.active or not self.current_vehicle_id:
            raise UserError(_('Use an active Requirement on a current managed Unit; install the component first.'))
        product = self.preferred_product_id
        return {'type': 'ir.actions.act_window', 'name': _('Fluid Service / Consumption'), 'res_model': 'fleetone.fluid.ticket', 'view_mode': 'form',
            'target': 'current', 'context': {'default_requirement_id': self.id, 'default_vehicle_id': self.current_vehicle_id.id,
                'default_component_id': self.component_id.id or False, 'default_fluid_type_id': self.fluid_type_id.id,
                'default_fluid_product_id': product.id or False, 'default_part_id': product.part_id.id or False,
                'default_uom_id': product.uom_id.id if product else self.uom_id.id,
                'default_quantity': self.uom_id._compute_quantity(self.capacity, product.uom_id) if product else self.capacity,
                'default_service_kind': 'top_up' if self.replenishment_only else 'replacement'}}

    def action_history(self):
        self.ensure_one(); self.check_access('read')
        return {'type': 'ir.actions.act_window', 'name': _('Fluid Point History'), 'res_model': 'fleetone.fluid.ticket', 'view_mode': 'list,form',
            'domain': [('requirement_id', '=', self.id)], 'context': {'default_requirement_id': self.id}}
