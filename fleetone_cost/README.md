# Release 19.0.2.1.0 (13 Oktober 2026)

Lihat `README_BATCH_ID.md` pada root paket untuk perubahan dan prosedur terbaru. Source/static validation dan 11 isolated logic tests telah dijalankan; runtime Odoo/PostgreSQL dan PDF belum dijalankan. Dokumentasi berikut dipertahankan dari source asal.

# FleetOne Cost — Odoo 19 Community

`fleetone_cost` is FleetOne addon #4. It extends the single Cost Code master owned by `fleetone_base`, enriches native Odoo Fleet Service/Contract logs with FleetOne cost controls, and provides monthly Cost Analytics.

Authoritative source is the current active FleetOne export; every basename starting with `0` is excluded. FleetWise Documentation Version 6 is the functional blueprint. There is no Core247 dependency.

Enterprise UI includes professional Cost Code/Dimension/Tag masters, Service and Contract cost screens, Cost Analytics list/form/search/pivot/graph, Cost Code smart buttons, Source Records smart button, Generate Internal Reference, explicit Large Cost Alert, Recompute, Lock/Unlock, and a manual recompute wizard. Native Odoo Fleet statusbars are reused. No fake One2many child model was invented merely to add a row button.

Runtime status is separate: this source must still be installed/upgraded on Windows Odoo 19.

