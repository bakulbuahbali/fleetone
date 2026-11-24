# Release 19.0.2.1.0 (13 Oktober 2026)

Lihat `README_BATCH_ID.md` pada root paket untuk perubahan dan prosedur terbaru. Source/static validation dan 11 isolated logic tests telah dijalankan; runtime Odoo/PostgreSQL dan PDF belum dijalankan. Dokumentasi berikut dipertahankan dari source asal.

# FleetOne License & Certification

`fleetone_license_cert` is FleetOne addon **#8** for Odoo 19 Community. It owns Driver/Employee licensing and certification compliance and reconciles the explicit handoff made by finished addon #7 `fleetone_driver`.

## Functional scope

- Driver License register with controlled lifecycle, expiry monitoring, renewal workflow, document control, costs and compliance status.
- Driver Certification register for medical, training, safety, compliance and operational certifications.
- Driver Medical / Screening evidence for DOT-style physicals, drug screens, fit-for-duty and related assessments.
- Driver Training evidence with validity, evidence attachments and a forward-compatible Time Tracker bridge.
- License Type and Certification Type masters.
- Driver, HR Employee and Contact navigation with smart buttons and compliance overview.
- Scheduled expiry refresh and review activities.
- Multi-company, role-based security enforced by ACLs, record rules and backend workflow authorization.

## Architecture

The canonical employee/driver identity remains `fleetone.driver` from addon #7. This addon adds evidence owned by a Driver; it does not create a second Driver master.

`fleetone.license.type` is first owned here because Driver License requires it. The corrected addon preserves the complete active old #9 License Type contract (38 fields, 24 methods and 5 constraints). Later addon #9 `fleetone_license` must reuse/extend this same master for Unit/Vehicle licensing rather than create a competing License Type identity. Its old employee-license engine must be reconciled to #8 during the #9 rebuild rather than run in parallel.

Vehicle licensing is **not** implemented in addon #8. Original active identities `fleetone.vehicle.license`, `fleetone.permit`, and their `fleet.vehicle` bridge are formally moved to named owner `fleetone_license` (#9). Vehicle-related partner role/count API names remain forward-compatible without loading a later-addon engine.

## Dependency direction

Direct FleetOne dependency ends at finished predecessor `fleetone_driver`. There is no dependency on `fleetone_license`, `fleetone_documents`, `fleetone_payroll_time`, Core247, or any later FleetOne addon.

`documents_document_id` and `time_id` are preserved as integer handoff IDs so the original contracts survive without illegal reverse dependencies. Later named owners may upgrade these bridges when they are built.

## Active-source rule

Every original file whose basename begins with digit `0` is a user backup/history file and is excluded from the authoritative implementation baseline and final package.

## Runtime status

The package includes deterministic source validation and Odoo transaction tests. Source/static PASS means **ready for Windows Odoo install testing**. It does not claim that the user's Odoo database has already installed, upgraded or executed the addon.

