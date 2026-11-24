# Release Batch 04 — 19.0.2.3.0

Assembly memakai fleetone.assembly.code. Relasi kategori lama dipertahankan terpisah. Current Unit ID mengikuti Unit; Unit ID at Event tetap snapshot. Detail biaya dan actual downtime disalin dari Repair.

Baca `../README_BATCH04_ID.md`, `../GAP_MATRIX_BATCH04_ID.md` dan `../UAT_BATCH04_ID.md` untuk perubahan lintas addon, migrasi dan langkah upgrade. Static validation terbaru ada di `BATCH04_STATIC_VALIDATION.txt`. Tes runtime baru bertag `fleetone_batch04`; belum dieksekusi di lingkungan penyusun paket.

Dokumentasi sumber sebelumnya di bawah dipertahankan sebagai riwayat. Bila berbeda, kontrak release Batch 04 di atas dan dokumen paket adalah acuan terbaru.

---

# FleetOne Maintenance History - Odoo 19 Community

`fleetone_maintenance_history` is addon #24 in the FleetOne development order. It provides a protected, enterprise read model over the canonical Repair Order and Workshop evidence. The transaction owner remains `fleetone_repair`; internal workshop execution remains owned by `fleetone_workshop`. Maintenance History does **not** create a second repair engine.

## Functional objective

The implementation translates the FleetWise Maintenance History concept into Odoo 19 CE:

- select a Unit and review its Repair Orders newest-to-oldest;
- filter history by Repair Code, Assembly / Component, or Cost Code;
- review Repair Codes, Labor / Vendor, and Parts for the selected Repair Order;
- preview/print summary or detailed maintenance history;
- review Part Usage as a dedicated read-only history list;
- retain meter snapshots, cost totals, PM/Tickler linkage, and Workshop execution context;
- expose Maintenance History from Unit Master, Repair Order, and Workshop Order through smart buttons.

The FleetWise five-panel review pattern is represented in the Odoo form by a single professional "FleetWise Review" page: Repair Order/Unit context at the top, Repair Codes in the middle, and Labor/Vendor plus Parts underneath. Odoo search, pivot, graph, saved filters, and report actions extend the original desktop workflow without changing the business meaning.

## Architecture

The canonical source models are:

- `fleetone.repair.order`
- `fleetone.repair.job`
- `fleetone.repair.labor`
- `fleetone.repair.part`
- `fleetone.workshop.order`

The read-model models owned by this addon are:

- `fleetone.maintenance.history`
- `fleetone.maintenance.history.job`
- `fleetone.maintenance.history.labor`
- `fleetone.maintenance.history.part`
- `fleetone.maintenance.history.saved.filter`

Each Repair Order has at most one Maintenance History header. Detail snapshots are rebuilt atomically from current Repair evidence. The persistent history rows are backend-immutable to normal users and managers; only the owner synchronization path may create/write/delete them. A six-hour reconciliation cron heals missing or recently changed snapshots.

## Enterprise UI

The addon provides:

- list, form, kanban, pivot, graph, and search views for the history header;
- dedicated searchable list/form views for Repair Code, Labor/Vendor, and Part history;
- a Quick Review wizard equivalent to the FleetWise left-side Unit/filter panel;
- user-owned reusable saved filters;
- a bulk print wizard;
- Summary and Detailed QWeb PDF reports;
- smart buttons on Unit, Repair Order, and Workshop Order;
- statusbar on the history form using the real Repair Order lifecycle state;
- One2many row buttons that open the canonical source Job/Labor/Part record.

## Security

History data is read-only by design. Viewer/Analyst/Auditor/Manager/Administrator roles control navigation and analytical tools, while record rules enforce allowed-company scope. UI hiding is never treated as authorization. See `SECURITY.md`.

## Source preservation and Odoo 19 hardening

- Every original active basename that contained runtime-capable scaffolding is either replaced by the corrected implementation or retained as a documented no-op compatibility filename.
- Any basename beginning with `0` is excluded from the corrected addon.
- No legacy `_sql_constraints` declarations are used; Odoo 19 `models.Constraint` is used instead.
- Public scaffold controllers remain disabled; this backend history capability adds no public HTTP route.
- The dependency direction stops at addon #23 (`fleetone_workshop`) and does not depend on later FleetOne addons.

## Validation status

The package contains `scripts/validate_manifest.py` for source/static checks and Odoo runtime tests under `tests/`. Static validation can prove source consistency, but it cannot prove installation or upgrade behavior on the user's Windows Odoo database. Runtime acceptance remains a separate hard gate.

## Synchronization and resilience

History is refreshed synchronously from Repair Order, Repair Job/Labor/Part, Workshop Order, Workshop Assignment, approved Workshop Time, and Workshop QA changes. Existing Repair Orders are backfilled after installation in bounded batches, and a six-hour reconciliation cron heals missing/recent snapshots. This redundancy is deliberate: Repair and Workshop remain transactional owners while History remains a read-optimized audit/review model.

Authorized FleetWise-style **Replace & Delete** master-code workflows are preserved for Department, Location, Cost Code, and Repair Code through a narrowly scoped internal snapshot-reference bridge; ordinary users still cannot edit History rows.
## Odoo 19 runtime hardening history

The current `19.0.2.0.3` package includes bounded corrections derived from real
Windows Odoo activation evidence: ORM Python-base compatibility, PostgreSQL-safe
Many2many relation naming, and Odoo 19 search-view Group By grammar. These
corrections preserve the Maintenance History architecture and enterprise UI; they
do not constitute a runtime PASS until the corrected package activates cleanly in
the target Odoo database.


