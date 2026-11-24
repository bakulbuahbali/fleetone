# Release Batch 04 — 19.0.2.3.0

PM completion dari identitas RO yang sama dipakai ulang; nilai meter berbeda ditolak sebagai koreksi terpisah. Konversi distance saat handoff mengikuti UOM meter PM.

Baca `../README_BATCH04_ID.md`, `../GAP_MATRIX_BATCH04_ID.md` dan `../UAT_BATCH04_ID.md` untuk perubahan lintas addon, migrasi dan langkah upgrade. Static validation terbaru ada di `BATCH04_STATIC_VALIDATION.txt`. Tes runtime baru bertag `fleetone_batch04`; belum dieksekusi di lingkungan penyusun paket.

Dokumentasi sumber sebelumnya di bawah dipertahankan sebagai riwayat. Bila berbeda, kontrak release Batch 04 di atas dan dokumen paket adalah acuan terbaru.

---

# FleetOne Preventive Maintenance — Odoo 19 CE

`fleetone_pm` is FleetOne addon **#20**. It owns preventive-maintenance templates, Unit PM Schedules, live Due PM evaluation, service-level packages, immutable PM service evidence and the FleetWise **Create / Update PM Schedule** utility.

## Business architecture

The addon keeps one authority per domain. Base `fleetone.pm.group` remains the PM Group master; `fleet.vehicle` remains the Unit master; `fleetone.vehicle.meter` remains Meter authority; `fleetone.fuel.ticket` remains Fuel authority; `fleetone.component.category` remains component/assembly authority; and Base `fleetone.cost.code` remains cost-classification authority. PM owns `fleetone.pm.repair.code`, `fleetone.pm.group.line`, `fleetone.vehicle.pm.schedule` and immutable `fleetone.pm.completion` evidence.

No Repair Order, Workshop, Tickler, Recall, Accounting, Approval or Maintenance-History engine is recreated. A later Repair owner can consume `get_service_package_payload()` and the object-token protected `complete_from_owner()` API after declaring a one-way dependency on PM.

## FleetWise behavior implemented

PM Group Schedules may contain unlimited Repair Codes. EACH and AT are supported. FLOATING schedules advance from actual completion; REGULAR schedules advance from the prior scheduled threshold. Service Level can package eligible higher-number tasks in the same Unit/PM Group. Intervals support Days, Miles/Km, Hours, Fuel and Other Meter.

A Unit assigned to a PM Group can be synchronized automatically or through Create/Update PM Schedule. Unit and Repair Code identity cannot be casually changed. Existing Units have a dedicated **Set Last Service Baseline** workflow to enter historical service after synchronization without pretending that new work occurred today. Due PM evaluates against authoritative lifetime Meter values and posted Fuel evidence. Actual completion creates immutable evidence and reschedules without destroying history.

## Enterprise UX and security

The addon provides explicit Search/List/Form/Kanban/Pivot/Graph views, Due PM board, statusbar, smart buttons, body actions, advanced One2many row navigation, PM Schedule Card and Due PM PDF reports, Unit/Tracker/Meter Replacement integrations and FleetOne Settings integration. Dedicated PM Viewer/User/Auditor/Manager roles, company record rules, backend lifecycle checks, immutable history and non-spoofable object tokens remain the authorization boundary; UI visibility is not treated as security.

## Validation boundary

Deterministic source validation is **PASS** after three evidence-driven Windows install repairs. Attempt 1 exposed the relational selector-domain problem repaired in `19.0.2.0.1`. Attempt 2 progressed farther and exposed the invalid PM History `default_period` repaired in `19.0.2.0.2`. Attempt 3 progressed farther again and exposed a label-based inherited-view selector in Meter Replacement; `19.0.2.0.3` repairs that exact family and adds a whole-addon inheritance-selector gate.

Canonical status is `USER_WINDOWS_INSTALL_ATTEMPT_1: FAIL`, `USER_WINDOWS_INSTALL_ATTEMPT_2: FAIL`, `USER_WINDOWS_INSTALL_ATTEMPT_3: FAIL`, `REPAIR_CYCLE_3_SOURCE_STATUS: READY_FOR_FINAL_RETRY`, `CODEX_RETRY_BUDGET: EXHAUSTED_AFTER_CYCLE_3`, `SOURCE_READY_FOR_WINDOWS_INSTALL_RETRY: YES`, `WINDOWS_ODOO_INSTALL_VALIDATED: NO`, and `ODOO_TESTS_EXECUTED: NO`.

## Runtime repair 19.0.2.0.3

Odoo 19 rejected the Meter Replacement inherited view because it used `//group[@string='Preservation Options']` as an inheritance selector. The corrected view anchors on the stable technical child field `carry_pm_schedules_requested` instead of the translatable label. Every PM inherited view and inheritance XPath was audited for the same family; no `@string` selector remains.

Hard Gate 14 is now fully consumed for this install gate. The next Windows run is the **final retry for this three-cycle repair sequence**. If another runtime failure appears, the correct next step is architecture/root-cause review rather than a fourth incremental repair.
