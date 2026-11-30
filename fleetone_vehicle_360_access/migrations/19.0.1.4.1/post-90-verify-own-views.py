"""Fail the transaction if staged views were not restored by the new data files."""


def migrate(cr, version):
    cr.execute("""
        SELECT data.name, v.active, v.arch_db::text
          FROM ir_model_data AS data
          JOIN ir_ui_view AS v ON v.id = data.res_id
         WHERE data.module = %s
           AND data.name IN %s
           AND data.model = 'ir.ui.view'
           AND v.model = 'fleet.vehicle'
    """, ('fleetone_vehicle_360_access', (
        'fleet_vehicle_view_form_operational_snapshot',
        'fleet_vehicle_view_form_photo_header',
    )))
    rows = cr.fetchall()
    if len(rows) != 2 or any(not active for _name, active, _arch in rows):
        raise RuntimeError('Vehicle 360 upgrade did not restore both owned form views; transaction rolled back.')
    if any('fleetone_ops_driver_id' in (arch or '') for _name, _active, arch in rows):
        raise RuntimeError('Vehicle 360 upgrade still contains the removed snapshot driver field; transaction rolled back.')
