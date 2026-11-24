# -*- coding: utf-8 -*-
from odoo import api, SUPERUSER_ID

def migrate(cr, version):
    cr.execute("""UPDATE fleetone_recall_campaign c SET generation_sealed=TRUE,
        generation_sealed_at=(SELECT MIN(l.generated_at) FROM fleetone_recall_unit_line l WHERE l.campaign_id=c.id)
        WHERE EXISTS (SELECT 1 FROM fleetone_recall_unit_line l WHERE l.campaign_id=c.id
            AND (l.generated_ro_id IS NOT NULL OR l.generated_tickler_id IS NOT NULL))""")
