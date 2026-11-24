# Release Batch 04 — 19.0.2.3.0

Scope dan instruksi campaign tersegel setelah generation pertama, terpisah dari status completion. Retry generation menggunakan kembali action yang sudah terkait. Delimiter ekspor common.py yang rusak diperbaiki.

Baca `../README_BATCH04_ID.md`, `../GAP_MATRIX_BATCH04_ID.md` dan `../UAT_BATCH04_ID.md` untuk perubahan lintas addon, migrasi dan langkah upgrade. Static validation terbaru ada di `BATCH04_STATIC_VALIDATION.txt`. Tes runtime baru bertag `fleetone_batch04`; belum dieksekusi di lingkungan penyusun paket.

Dokumentasi sumber sebelumnya di bawah dipertahankan sebagai riwayat. Bila berbeda, kontrak release Batch 04 di atas dan dokumen paket adalah acuan terbaru.

---

# FleetOne Recall Management — Odoo 19 Community

`fleetone_recall` is FleetOne addon **#25**. This release was reconciled against the latest user-supplied all-FleetOne source `fleetone(20260821-014018).md`. It implements FleetWise-style mass Recall Campaigns on top of the already-authoritative Unit, PM Repair Code, Tickler, Repair Order, Workshop/Maintenance History contracts. It does not create a second vehicle, repair, tickler, workshop, or maintenance-history engine.

## Functional scope

A Recall Campaign records the manufacturer, vehicle model, canonical Repair Code, manufacturer/regulatory references, detailed instructions, campaign owner, launch/target dates, and one controlled action type: **Repair Orders** or **Ticklers**. Users select an unlimited number of matching managed FleetOne Units, with employee/driver, department, location, Unit ID, plate and model captured as campaign snapshots.

The workflow is:

`Draft → Ready → Active → Ready to Close → Closed`

A Manager can also return a Ready campaign to Draft, explicitly skip pending Units with a required reason, or cancel a campaign after active generated actions have been completed/cancelled. Generated Repair Orders and Ticklers remain owned by their predecessor addons; Recall stores provenance and synchronizes completion status.

## Enterprise UI

The campaign form includes a real statusbar, action buttons, progress block, smart buttons for Units / Repair Orders / Ticklers / Maintenance History / Audit Events, body buttons for report printing, and a controlled One2many with Generate / Open Action / Skip operations. Unit forms and lists provide workflow-aware actions, overdue decoration, search/grouping, pivot and graph progress analysis. The canonical `fleet.vehicle`, Repair Order, Tickler and Maintenance History forms receive bounded recall provenance/smart navigation.

## Security

Recall uses Viewer, User, Auditor, Manager and Administrator roles. Recall User intentionally implies the predecessor Repair User and Tickler User roles required to generate canonical actions; no `sudo()` bypass is used for operational Repair/Tickler creation. Company record rules scope campaigns, Unit lines and immutable audit events. Internal provenance/evidence writes use a process-local object token that cannot be spoofed through RPC/import/context strings.

## Odoo 19 and database safety

- No legacy `_sql_constraints`; database invariants use `models.Constraint`.
- PostgreSQL identifiers and explicit Many2many relation names are kept below 63 bytes.
- No plain-Python helper is mixed directly into an Odoo ORM model class.
- Search views use Odoo 19-safe plain `<group>` containers.
- List views use `<list>`, and no legacy `attrs` / `states` modifiers are used.
- Every basename starting with digit `0` is excluded from the corrected addon.

## Dependency boundary

This addon may depend only on standard Odoo and FleetOne predecessors **#1–#24**. It has no dependency or executable reference to `fleetone_assignment` or any later FleetOne addon. FleetOne remains standalone and has no Core247 dependency.

## Validation status

The package includes `scripts/validate_manifest.py`, Odoo test source, the Enterprise Development Guardrail, FleetWise parity mapping, UI/UX matrix, preservation matrix, model ownership and runtime acceptance guidance. A source/static PASS is **not** a Windows Odoo runtime PASS. Actual installation/activation on the target Odoo 19 environment remains a separate acceptance gate.

