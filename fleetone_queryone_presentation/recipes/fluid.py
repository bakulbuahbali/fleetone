"""Complete fluid catalogue → posted replacement → owner-computed next service."""
from .foundation import build as foundation
from odoo.exceptions import UserError

POINTS = [
    (13, 'Engine Oil', 'engine_oil', '15W-40 API CK-4', 6.0, 110000, 3),
    (14, 'Differential Oil', 'gear_oil', '80W-90 API GL-5', 8.0, 125000, -1),
    (15, 'Transmission Oil', 'transmission', 'ATF Operating Specification', 7.0, 145000, 0),
    (16, 'Final Drive Oil', 'gear_oil', '85W-140 API GL-5', 4.0, 130000, 3),
    (17, 'Hydraulic Oil', 'hydraulic', 'ISO VG 46', 20.0, 65000, 15),
    (18, 'Brake Fluid', 'brake', 'DOT 4', 1.0, 95000, 3),
    (19, 'Coolant', 'coolant', 'Long Life Coolant 50:50', 10.0, 55000, 0),
    (20, 'Power Steering Fluid', 'other', 'OEM Power Steering Specification', 2.0, 115000, 3),
    (21, 'Greasing', 'grease', 'NLGI 2 EP', 0.5, 80000, -1),
]


def post(ticket):
    ticket.action_validate()
    ticket.action_post()
    if ticket.state != 'posted':
        raise UserError('Fluid Ticket belum Posted: %s (%s).' % (ticket.display_name, ticket.state))


def build(c):
    vehicle, driver, meter = foundation(c)
    # Use Odoo's native volume UoM reference. No old category_id assumptions.
    for number, point, category, spec_name, quantity, cost, due_days in POINTS:
        key = str(number)
        uom = c.env.ref('uom.product_uom_kgm' if category == 'grease' else 'uom.product_uom_litre')
        cat = c.get('fluid_cat_' + key, 'fleetone.fluid.category', c.company({
            'name': point, 'code': c.code('FC' + key)}))
        typ = c.get('fluid_type_' + key, 'fleetone.fluid.type', c.company({
            'name': point, 'code': c.code('FT' + key), 'category_id': cat.id,
            'category': category, 'uom_id': uom.id, 'integration_mode': 'external', 'meter_required': True,
        }))
        spec = c.get('fluid_spec_' + key, 'fleetone.fluid.specification', c.company({
            'name': spec_name, 'code': c.code('FS' + key), 'fluid_type_id': typ.id,
            'technical_reference': 'Data latihan; validasi OEM wajib sebelum operasional nyata.',
        }))
        product = c.get('fluid_product_' + key, 'fleetone.fluid.product', c.company({
            'name': point + ' — ' + spec_name, 'code': c.code('FP' + key),
            'fluid_type_id': typ.id, 'specification_ids': [(6, 0, spec.ids)], 'uom_id': uom.id,
            'approved': True, 'approval_reference': 'PRESENTATION-' + c.batch,
        }))
        req = c.get('fluid_requirement_' + key, 'fleetone.fluid.requirement', c.company({
            'name': point + ' — ' + vehicle.license_plate, 'code': c.code('FR' + key),
            'vehicle_id': vehicle.id, 'target_scope': 'vehicle', 'service_point': point,
            'fluid_type_id': typ.id, 'specification_id': spec.id, 'preferred_product_id': product.id,
            'uom_id': uom.id, 'capacity': quantity, 'interval_days': 180,
            'interval_km': 10000 if number == 13 and c.env.company.fleetone_fluid_post_meter_reading else 0,
            'service_timezone': 'Asia/Makassar',
            'operating_policy': 'Skenario presentasi 180 hari; contoh ini bukan rekomendasi teknis OEM.',
        }))
        c.get('fluid_ticket_' + key, 'fleetone.fluid.ticket', c.company({
            'requirement_id': req.id, 'fluid_product_id': product.id,
            'transaction_date': c.ago(180 - due_days), 'inventory_mode': 'external',
            'meter_id': meter.id, 'meter_reading_value': 125587.0,
            'quantity': quantity, 'external_unit_cost': cost,
            'external_reference': 'SERVICE-' + c.code(key), 'service_kind': 'replacement',
        }), after=post)
        c.condition(number, req, service_point_values=point)
    # An unserviced point gives a real no-baseline condition, not a fabricated status.
    req = c.get('fluid_no_baseline', 'fleetone.fluid.requirement', c.company({
        'name': 'Greasing — titik tanpa baseline', 'code': c.code('FNB'),
        'vehicle_id': vehicle.id, 'service_point': 'Greasing Auxiliary',
        'fluid_type_id': typ.id, 'specification_id': spec.id,
        'uom_id': uom.id, 'capacity': 1.0, 'interval_days': 180,
        'operating_policy': 'Contoh identifikasi kebutuhan yang belum pernah memiliki penggantian.',
    }))
    c.condition(24, req)
    # Pending posting uses the existing draft lifecycle and real transaction date.
    pending = c.get('fluid_pending', 'fleetone.fluid.ticket', c.company({
        'vehicle_id': vehicle.id, 'fluid_type_id': typ.id, 'fluid_product_id': product.id,
        'inventory_mode': 'external', 'uom_id': uom.id, 'quantity': 0.5,
        'meter_id': meter.id, 'meter_reading_value': 125587.0, 'external_unit_cost': 80000,
        'transaction_date': c.ago(5), 'service_kind': 'top_up',
    }))
    c.condition(23, pending)
