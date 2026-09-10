# FleetOne Maintenance Recall Workbench — Odoo 19 Community

`fleetone_maintenance_recall` is a **supplemental addon outside the authoritative numbered 40-addon FleetOne order**. The official Recall owner remains `fleetone_recall` (#25). This addon must therefore be installed only as an optional coordination layer after the canonical Recall and the cross-domain evidence addons it consumes.

The addon adds a Maintenance Recall Workbench, maintenance priority/next-review governance on canonical Recall Campaigns, immutable Review Checkpoints, Workshop execution visibility, Recall Alert evidence, Unit AI risk visibility and Integration evidence navigation. It never creates a second Recall Campaign, Repair Order, Tickler, Workshop, Maintenance History, Alert or AI lifecycle.

The original active addon was a generic tutorial scaffold. Its commented public routes/fake model are not business functionality. The historical ACL XML ID is preserved as a safe read-only alias to the canonical Recall Campaign, and the original compatibility filenames are retained without public behavior. Digit-prefixed backup files are excluded.

Source/static validation is separate from Windows Odoo runtime acceptance.
