"""Small, company-local master set reused by every presentation profile."""


def build(c):
    brand = c.get('brand', 'fleet.vehicle.model.brand', {'name': 'Nusantara Mobility'})
    model = c.get('model', 'fleet.vehicle.model', {'name': 'Logistics 500', 'brand_id': brand.id})
    vehicle = c.get('vehicle', 'fleet.vehicle', c.company({
        'model_id': model.id, 'fleetone_unit_id': c.code('vehicle'),
        'license_plate': 'DK ' + c.code('plate')[1:7] + ' FP',
        'odometer_unit': 'kilometers',
    }), after=lambda r: onboard(c, r))
    partner = c.get('driver_contact', 'res.partner', c.company({'name': 'I Made Surya Pratama', 'is_company': False}))
    employee = c.get('employee', 'hr.employee', c.company({'name': 'I Made Surya Pratama'}))
    driver = c.get('driver', 'fleetone.driver', c.company({
        'name': 'I Made Surya Pratama', 'code': c.code('driver'),
        'partner_id': partner.id, 'employee_id': employee.id, 'is_driver': True,
    }), after=lambda r: r.action_activate())
    c.get('meter_rule', 'fleetone.meter.rule', c.company({
        'name': 'Kebijakan Meter Unit Pelatihan', 'code': c.code('MTRRULE'),
        'scope': 'vehicle', 'vehicle_id': vehicle.id, 'meter_type': 'odometer',
        'sequence': 1, 'allow_backdated': True, 'max_backdate_days': 365,
        'enforce_increase': True, 'max_jump': 20000, 'jump_is_warning': False,
    }))
    meter = c.get('meter', 'fleetone.vehicle.meter', {
        'vehicle_id': vehicle.id, 'name': 'Odometer Utama',
        'meter_type': 'odometer', 'uom': 'kilometers', 'is_primary': True,
    }, adopt=vehicle.fleetone_primary_meter_id)
    c.get('meter_opening', 'fleetone.vehicle.meter.line', {
        'meter_id': meter.id, 'date': c.ago(200), 'value': 125587.0,
        'source': 'manual', 'reference': 'Opening ' + c.batch,
    }, after=lambda r: r.action_post())
    c.get('meter_current', 'fleetone.vehicle.meter.line', {
        'meter_id': meter.id, 'date': c.ago(0.25), 'value': 134950.0,
        'source': 'manual', 'reference': 'Current ' + c.batch,
    }, after=lambda r: r.action_post())
    return vehicle, driver, meter


def onboard(c, vehicle):
    Stage = c.env['fleet.vehicle.state']
    stage = Stage.search([('fleetone_stage_code', '=', 'registered')], limit=1)
    if not stage:
        from odoo.exceptions import UserError
        raise UserError('Stage Register belum dipetakan. Petakan fleetone_stage_code=registered dahulu.')
    c.env['fleetone.vehicle.governance.wizard'].create({
        'vehicle_id': vehicle.id, 'operation': 'stage', 'target_state_id': stage.id,
        'correction': True, 'reason': 'Onboarding unit latihan presentasi ' + c.batch,
        'reference': 'PRESENTATION-' + c.batch, 'confirmed': True,
    }).action_confirm()
    c.env['fleetone.vehicle.governance.wizard'].create({
        'vehicle_id': vehicle.id, 'operation': 'lifecycle', 'target_lifecycle': 'active',
        'reason': 'Unit latihan siap digunakan', 'confirmed': True,
    }).action_confirm()
