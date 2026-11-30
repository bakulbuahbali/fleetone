"""Stage only this addon's old inherited views before the model/view transition.

The prior snapshot view in the database can still reference a removed non-stored
field. Updating another fleet.vehicle view first validates that stale child.
Use cursor-level metadata updates here so stale XML is not validated by write().
New XML explicitly reactivates both views within the same upgrade transaction.
"""
import logging

_logger = logging.getLogger(__name__)

VIEW_IDS = (
    'fleet_vehicle_view_form_operational_snapshot',
    'fleet_vehicle_view_form_photo_header',
)


def migrate(cr, version):
    cr.execute("""
        UPDATE ir_ui_view AS v
           SET active = FALSE
          FROM ir_model_data AS data
         WHERE data.module = %s
           AND data.name IN %s
           AND data.model = 'ir.ui.view'
           AND data.res_id = v.id
           AND v.model = 'fleet.vehicle'
           AND v.active = TRUE
        RETURNING v.id
    """, ('fleetone_vehicle_360_access', VIEW_IDS))
    staged = [row[0] for row in cr.fetchall()]
    _logger.info('Vehicle 360 upgrade from %s: staged owned views %s', version, staged)
