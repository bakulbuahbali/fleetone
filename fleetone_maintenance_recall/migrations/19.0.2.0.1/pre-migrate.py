"""Restore the required priority invariant for legacy Recall campaigns."""


def migrate(cr, version):
    cr.execute("""
        SELECT 1 FROM information_schema.columns
        WHERE table_schema = current_schema()
          AND table_name = 'fleetone_recall_campaign'
          AND column_name = 'maintenance_priority'
    """)
    if cr.fetchone():
        cr.execute("""
            UPDATE fleetone_recall_campaign
               SET maintenance_priority = 'normal'
             WHERE maintenance_priority IS NULL
        """)
