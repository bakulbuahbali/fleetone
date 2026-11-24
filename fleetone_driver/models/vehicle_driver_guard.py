
"""Canonical FleetOne driver input while preserving native Contact integration."""
from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError


class FleetVehicleDriverGuard(models.Model):
    _inherit = 'fleet.vehicle'

    fleetone_future_driver_id = fields.Many2one(
        'fleetone.driver', string='Future FleetOne Driver',
        compute='_compute_fleetone_future_driver', inverse='_inverse_fleetone_future_driver',
        store=True, readonly=False, copy=False, tracking=True)

    def _fleetone_require_driver_editor(self):
        if not self:
            return
        if not (self.env.su or any(self.env.user.has_group(group) for group in (
                'fleetone_driver.group_driver_manager', 'fleetone_base.group_fleetone_manager',
                'base.group_system'))):
            raise AccessError(_('Only FleetOne management may change vehicle drivers.'))

    def _fleetone_profile_from_contact(self, partner, eligible=False):
        self.ensure_one()
        Driver = self.env['fleetone.driver'].with_context(active_test=False)
        if not partner:
            return Driver.browse()
        domain = [('partner_id', '=', partner.id), ('company_id', '=', self.company_id.id)]
        if eligible:
            domain.append(('operational_eligible', '=', True))
        candidates = Driver.search(domain, limit=2)
        if len(candidates) > 1:
            raise ValidationError(_('More than one FleetOne profile matches this driver Contact.'))
        return candidates

    def _fleetone_validate_profile_choice(self, driver):
        self.ensure_one()
        if not driver:
            return False
        driver.check_access('read')
        if driver.company_id != self.company_id or not driver.operational_eligible:
            raise ValidationError(_('Choose an active, operationally eligible FleetOne Driver in the vehicle company.'))
        # Canonical Contact mapping must remain unambiguous for stored native bridges.
        if not driver.partner_id:
            raise ValidationError(_('Link/synchronize a Contact on the FleetOne Driver profile before assigning it.'))
        return driver.partner_id

    @api.depends('future_driver_id', 'company_id')
    def _compute_fleetone_future_driver(self):
        for vehicle in self:
            vehicle.fleetone_future_driver_id = vehicle._fleetone_profile_from_contact(vehicle.future_driver_id)

    def _inverse_fleetone_future_driver(self):
        self._fleetone_require_driver_editor()
        for vehicle in self:
            partner = vehicle._fleetone_validate_profile_choice(vehicle.fleetone_future_driver_id)
            vehicle.future_driver_id = partner

    def _inverse_fleetone_driver_id(self):
        self._fleetone_require_driver_editor()
        for vehicle in self:
            vehicle._fleetone_validate_profile_choice(vehicle.fleetone_driver_id)
        return super()._inverse_fleetone_driver_id()

    def _fleetone_validate_native_driver_links(self, names):
        for vehicle in self.filtered('fleetone_unit_id'):
            for name in names:
                partner = vehicle[name]
                if partner and not vehicle._fleetone_profile_from_contact(partner, eligible=True):
                    raise ValidationError(_(
                        'Vehicle %(unit)s: %(field)s must refer to an eligible FleetOne Driver Contact in the same company.',
                        unit=vehicle.fleetone_unit_id, field=vehicle._fields[name].string))

    @api.model_create_multi
    def create(self, vals_list):
        with self.env.cr.savepoint():
            records = super().create(vals_list)
            for record in records:
                if record.fleetone_unit_id and (record.driver_id or record.future_driver_id):
                    record._fleetone_require_driver_editor()
            records._fleetone_validate_native_driver_links(('driver_id', 'future_driver_id'))
            return records

    def write(self, vals):
        relevant = {'driver_id', 'future_driver_id', 'company_id', 'fleetone_unit_id'}.intersection(vals)
        if not relevant:
            return super().write(vals)
        before = {r.id: r.driver_id.id for r in self}
        # Validate only explicitly changed links/company/registration, never unrelated historical writes.
        with self.env.cr.savepoint():
            if {'driver_id', 'future_driver_id'}.intersection(vals):
                self.filtered(lambda r: r.fleetone_unit_id or vals.get('fleetone_unit_id'))._fleetone_require_driver_editor()
            result = super().write(vals)
            names = ('driver_id', 'future_driver_id') if {'company_id', 'fleetone_unit_id'}.intersection(vals) else tuple(
                name for name in ('driver_id', 'future_driver_id') if name in vals)
            self._fleetone_validate_native_driver_links(names)
            if 'driver_id' in vals:
                for vehicle in self.filtered('fleetone_unit_id'):
                    if vehicle.driver_id and vehicle.driver_id.id != before[vehicle.id]:
                        driver = vehicle._fleetone_profile_from_contact(vehicle.driver_id, eligible=True)
                        vehicle._fleetone_create_assignment_history(driver)
            return result

    def action_accept_driver_change(self):
        managed = self.filtered('fleetone_unit_id')
        managed._fleetone_require_driver_editor()
        managed._fleetone_validate_native_driver_links(('future_driver_id',))
        return super().action_accept_driver_change()

