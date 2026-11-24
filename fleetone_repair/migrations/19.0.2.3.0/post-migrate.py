

# -*- coding: utf-8 -*-
from odoo import api, SUPERUSER_ID

def migrate(cr, version):
    cr.execute("""UPDATE fleetone_repair_job j SET repair_type=o.repair_type,
        repair_location_id=o.location_id, vendor_id=CASE WHEN o.repair_type='outside' THEN o.vendor_id ELSE NULL END
        FROM fleetone_repair_order o WHERE j.repair_order_id=o.id""")
    cr.execute("""UPDATE fleetone_repair_order SET first_service_completed_at=close_date
        WHERE state='closed' AND first_service_completed_at IS NULL""")


