# fleetone_component 19.0.3.0.2 — koreksi penomoran Event

Baca `../PETUNJUK_PERBAIKAN_EVENT_ID.md`. Ganti dan upgrade kedua addon dari paket ini.
Event numbering diperbaiki pada owner Component; Data Pack memeriksa koreksi sebelum pengisian.
Tidak ada reset counter, penghapusan histori atau perubahan resep dataset.
Source/regression tests dijalankan; runtime Odoo belum diuji.

---

## Dokumentasi versi sebelumnya

# Component 19.0.3.0.1 — koreksi kegagalan registry

Paket ini memperbaiki AssertionError `warranty_status` yang terbukti pada log
`odoo(20261017-031319).log`. Aturan selection cleanup `set default` kini memiliki
nilai default eksplisit `unknown`. Pilihan `review` dan evaluasi garansi tetap ada.

Lihat `../PETUNJUK_PEMULIHAN_ID.md` untuk pemulihan server/upgrade CLI, dan
`../VALIDATION_RESULT.txt` untuk pengujian yang benar-benar dijalankan.
**Odoo runtime belum diuji dalam lingkungan pembuat paket.**

---

## Dokumentasi versi sebelumnya

# FleetOne Component 19.0.3.0.0 — paket pengembangan komponen

Panduan utama paket: `../FleetOne_Component_Workflow_Jobdesc_Manual_User_Guide_ID.md`.
Baca `../README_INSTALL_ID.md` dan `../VALIDATION_RESULT.txt` sebelum upgrade.

Versi ini menambah Type/Specification fleksibel, custody location, physical assembly
bertingkat, ledger pemasangan, lifetime lintas kendaraan, service, component policy,
dan analisis biaya/kinerja. Produk komponen tetap memakai Component Template lama.

**Validasi:** source/static dan 10 pengujian fungsi aritmetika dijalankan.
37 metode test database (28 lama + 9 tambahan) disertakan; belum dijalankan di Odoo.
Tidak ada klaim bahwa instalasi atau seluruh transaksi Odoo sudah lulus.

Data lama memerlukan Adopt Verified History dengan bukti. Tidak ada penyisipan data
contoh otomatis. Stock move, RO, dan accounting tetap mempunyai pemilik masing-masing.

---

## Dokumentasi source sebelumnya (riwayat, bukan status validasi versi ini)

# FleetOne Component — Odoo 19 Community

`fleetone_component` is the enterprise owner of major Unit components such as engines, transmissions, axles, electrical assemblies, batteries, and other individually tracked physical components.

## Project boundary

- FleetOne is standalone. Core247 is not a dependency or integration target.
- Authoritative implementation baseline: all original active `fleetone_component` source whose basename does **not** start with `0`.
- Every basename starting with `0` is treated as a user backup and excluded from the corrected package.
- FleetWise Documentation Version 6 is the functional blueprint.
- `fleet.vehicle` from Odoo/FleetOne Vehicle remains the only Unit master.
- The corrected Vehicle addon transferred the legacy `fleetone.vehicle.component.type` and `fleetone.vehicle.component` contracts to this addon; compatibility façades are therefore owned here without creating a second component lifecycle engine.

## Component architecture

The physical source of truth is `fleetone.component.registry`. It points to a Component Code/Template and can carry serial number, manufacturer/model metadata, warranty snapshot, usage counters, evidence, and a current Unit relation. Component Categories, Brands, Models, Templates and Warranty Policies provide configuration. Lifecycle Events, Component Readings, and Attachments provide auditable history.

The controlled lifecycle is:

`Draft → In Stock → Installed → Removed → Installed ... → Scrapped`

Lifecycle fields cannot be changed through ordinary RPC/import writes. Receive, Install, Remove, Replace, and Scrap actions enforce role, company, chronology, eligible Unit state, and historical evidence. Replacement removes the old component and installs the replacement in one transaction.

## FleetWise alignment

FleetWise V6 defines Component Code as the master that identifies primary components and Unit Component as an unlimited per-Unit list of major components with serial and warranty information. It also states that Unit ID and Component Code are not casually changed after a Unit Component is established. FleetOne implements the same intent while adding a separate serialized physical registry so one component can retain identity across removal/reinstallation.

## Odoo 19 hardening

- All eight legacy `_sql_constraints` declarations were replaced by `models.Constraint`.
- Odoo 19 `<list>` views and direct `readonly`/`invisible` expressions are used.
- Lifecycle event history and component readings are backend-immutable after recording.
- Loaded security is consolidated into one canonical Component role hierarchy; original duplicate group/rule XML IDs remain as compatibility records but cannot create a second active security architecture.
- Sample `data/component_dogfooding_data.xml` is retained only as unmanifested legacy source and is not loaded into production.
- Large Python snippets were removed from cron XML; crons call small tested model entry points.
- Generic Reference fields no longer speculate about future FleetOne models.
- Stock and Maintenance bridges are bounded, configurable, and never own Unit PM, Repair, Inventory Transfer, Accounting, or Vehicle Meter engines.

## Enterprise UI

The Component Registry form has a true lifecycle statusbar; Receive/Install/Remove/Replace/Scrap actions; Events, Readings, Documents, and Unit smart buttons; a body action for recording a component reading; protected One2many history with row Open buttons; warranty and usage tabs; enterprise list/search views; and a professional Components page on the finished FleetOne Unit form.

Primary Engine, Transmission, and Battery fields on `fleet.vehicle` are derived from the installed registry and cannot become a second source of truth.

## Validation status

The included `scripts/validate_manifest.py` proves source/static contracts only. It validates backup exclusion, dependency direction, Python/XML/CSV syntax, original contract preservation, Odoo 19 constraint migration, loaded XML-ID uniqueness, enterprise UI/search coverage, security boundaries, and test source.

Windows Odoo fresh install, upgrade, registry/view compilation, access-right behavior, and business smoke scenarios remain a separate runtime gate and are not claimed by this package.




