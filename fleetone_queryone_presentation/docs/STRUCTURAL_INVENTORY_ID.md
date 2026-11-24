# Structural Inventory dan UI/UX Matrix

## Perubahan struktur

- Model abstrak baru: `fleetone.presentation.service` (tidak mempunyai tabel bisnis).
- Extension abstrak: `queryone.handler.registry` (allowlist delapan handler privat).
- Tidak ada model persistent/transient baru, tabel baru, Many2many baru atau ACL baru.
- 14 `queryone.query` definitions Draft; 8 parameter batch dan 5 parameter company; satu category.
- Satu action menu baru di QueryOne Workspace. Menampilkan list/form/search native QueryOne.
- Sumber existing memakai ORM create dan aksi owner. `ir.model.data` menyimpan ownership di namespace non-addon.
- Delapan profil menggunakan foundation yang sama. Tidak ada SQL INSERT/UPDATE pada source atau alert.

## UI/UX matrix

| Model | List/Search | Form | Buttons/Status | Pemilik UI |
|---|---|---|---|---|
| fleetone.presentation.service | N/A — abstract | N/A | Private handlers saja, bukan RPC public | Internal |
| queryone.handler.registry | N/A — abstract | N/A | Allowlist private | QueryOne |
| queryone.query | List + search existing; kategori Presentasi | Existing | Validate, Approve, Preview, Execute, execution history | QueryOne |
| queryone.query.parameter | Embedded parameter existing | Execution wizard existing | Runtime typed values | QueryOne |
| queryone.query.execution / result | Existing | Existing | Status/audit/result rows | QueryOne |
| fleetone.alertone.binding | Existing | Existing | Validate, Preview, Activate, Evaluate, Pause; statusbar | Bridge |
| fleetone.alertone.run / episode | Existing | Existing | Run status, source navigation | Bridge |
| alertone.alert | Existing | Existing | Acknowledge, Snooze, Resolve, Assign, Open Source, History/Delivery | AlertOne |
| Domain sources | Views preserved | Views preserved | Owner actions retained | FleetOne owner addons |

Tidak dibuat tombol yang memaksa state domain. One2many checklist/coverage memakai field/action yang sudah ada. Statusbar menunjukkan state milik owner, bukan status fiktif khusus presentasi.

## File inventory

- `QUERY_INDEX.json`
- `README_MULAI_DI_SINI_ID.md`
- `fleetone_queryone_presentation/README.md`
- `fleetone_queryone_presentation/__init__.py`
- `fleetone_queryone_presentation/__manifest__.py`
- `fleetone_queryone_presentation/data/queries.xml`
- `fleetone_queryone_presentation/docs/APPROVED_REMINDER_REFERENCE.md`
- `fleetone_queryone_presentation/docs/COVERAGE.json`
- `fleetone_queryone_presentation/docs/COVERAGE_MATRIX_ID.md`
- `fleetone_queryone_presentation/docs/ENTERPRISE_GUARDRAIL_ID.md`
- `fleetone_queryone_presentation/docs/PANDUAN_PRESENTASI_ID.md`
- `fleetone_queryone_presentation/docs/PERBAIKAN_INSTALASI_19.0.1.0.1_ID.md`
- `fleetone_queryone_presentation/docs/SOURCE_VALIDATION.json`
- `fleetone_queryone_presentation/docs/STRUCTURAL_INVENTORY_ID.md`
- `fleetone_queryone_presentation/docs/TEST_RESULTS.txt`
- `fleetone_queryone_presentation/docs/UAT_ID.md`
- `fleetone_queryone_presentation/models/__init__.py`
- `fleetone_queryone_presentation/models/registry.py`
- `fleetone_queryone_presentation/models/service.py`
- `fleetone_queryone_presentation/recipes/__init__.py`
- `fleetone_queryone_presentation/recipes/commercial.py`
- `fleetone_queryone_presentation/recipes/context.py`
- `fleetone_queryone_presentation/recipes/fluid.py`
- `fleetone_queryone_presentation/recipes/foundation.py`
- `fleetone_queryone_presentation/recipes/inspections.py`
- `fleetone_queryone_presentation/recipes/legal.py`
- `fleetone_queryone_presentation/recipes/maintenance.py`
- `fleetone_queryone_presentation/recipes/operations.py`
- `fleetone_queryone_presentation/recipes/tires.py`
- `fleetone_queryone_presentation/tests/install_field_contracts.json`
- `fleetone_queryone_presentation/tests/test_install_contract.py`
- `fleetone_queryone_presentation/tests/test_standalone.py`
- `sql/00_company.sql`
- `sql/90_catalogue.sql`
- `sql/91_alerts.sql`
- `sql/92_delivery.sql`
- `sql/93_evaluations.sql`
- `sql/94_owned_records.sql`
