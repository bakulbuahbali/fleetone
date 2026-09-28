

# -*- coding: utf-8 -*-
"""v30 ownership-truth migration for the reusable Quick Workshop Foundation anchor."""
from odoo import api, SUPERUSER_ID


def migrate(cr, version):
    # Odoo upgrade migrations execute with technical authority.  The called service
    # performs only Demo control-evidence adoption/reclassification; it never unlinks
    # or mutates the FleetOne Location business record.
    env = api.Environment(cr, SUPERUSER_ID, {})
    env["fleetone.demo.foundation.service"].migrate_v30_workshop_anchor()


