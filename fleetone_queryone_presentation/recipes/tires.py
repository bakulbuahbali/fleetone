"""Seven-level tire masters and physical assets with genuine stored inputs."""
from .foundation import build as foundation


def build(c):
    foundation(c)
    cat = c.get('tire_category', 'fleetone.tire.category', c.company({'name': 'Heavy Truck', 'code': c.code('TC')}))
    typ = c.get('tire_type', 'fleetone.tire.type', c.company({
        'name': 'Drive Axle Radial', 'code': c.code('TT'), 'category_id': cat.id, 'application': 'drive'}))
    spec = c.get('tire_spec', 'fleetone.tire.specification', c.company({
        'name': '315/80 R22.5 156/150L 18PR', 'code': c.code('TS'), 'type_id': typ.id,
        'size': '315/80 R22.5', 'construction': 'radial', 'tube_type': 'tubeless'}))
    manufacturer = c.get('tire_manufacturer', 'fleetone.tire.manufacturer', c.company({
        'name': 'Nusantara Tire Manufacturing', 'code': c.code('TM')}))
    brand = c.get('tire_brand', 'fleetone.tire.brand', c.company({
        'name': 'Nusantara Tire', 'code': c.code('TB'), 'manufacturer_id': manufacturer.id}))
    pattern = c.get('tire_pattern', 'fleetone.tire.pattern', c.company({
        'name': 'Regional Drive RD729', 'code': c.code('TP'), 'brand_id': brand.id, 'application': 'drive'}))
    definition = c.get('tire_definition', 'fleetone.tire.definition', c.company({
        'name': 'Drive 315/80 R22.5', 'code': c.code('TD'), 'size': '315/80 R22.5',
        'application': 'drive', 'new_tread_depth': 18, 'minimum_tread_depth': 4,
        'anticipated_distance': 100000,
    }))
    product = c.get('tire_product', 'fleetone.tire.product', c.company({
        'name': 'Nusantara RD729 315/80 R22.5 18PR', 'code': c.code('TPR'),
        'specification_id': spec.id, 'pattern_id': pattern.id, 'definition_id': definition.id,
        'original_tread_depth': 18, 'minimum_tread_depth': 4, 'expected_life_km': 100000,
    }))
    location = c.get('tire_storage', 'fleetone.tire.location', c.company({
        'name': 'Gudang Ban Denpasar — Rak Pemeriksaan', 'code': c.code('TLOC'),
        'location_kind': 'inventory', 'is_mounted': False,
    }))
    manufactured = c.due(-2000).isocalendar()
    asset = c.get('tire_asset', 'fleetone.tire', c.company({
        'tire_id': c.code('TIRE'), 'tire_product_id': product.id, 'definition_id': definition.id,
        'manufacturer_id': manufacturer.id, 'location_id': location.id,
        'original_tread_depth': 18, 'current_tread_depth': 4.5, 'minimum_tread_depth': 4,
        'purchase_date': c.due(-1900), 'manufacturing_week': manufactured.week,
        'manufacturing_year': manufactured.year,
        'warranty_start': c.due(-360), 'warranty_end': c.due(3),
    }))
    c.condition(45, asset)
    c.condition(51, asset)
    c.condition(52, asset)
