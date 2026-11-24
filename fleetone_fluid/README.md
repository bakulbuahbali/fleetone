# Fluid catalogue extension — 19.0.2.3.0

Full module including the original Fluid Ticket stock/meter/recovery owner, plus Category, Specification, Product and Vehicle/Component Requirement. See the Indonesian workflow/manual in the companion package. Existing data is not silently reclassified; legacy types remain opt-in for strict catalogue control. No automatic Repair/PM completion or duplicate stock issue is added.

# Release 19.0.2.2.0 — Batch03 (13 Oktober 2026)

Lihat README_BATCH03_ID.md pada root paket untuk perubahan dan upgrade terbaru. Source/static validation serta 32 isolated source-logic tests telah dijalankan. Runtime Odoo/PostgreSQL/Windows dan cetak PDF belum dijalankan. Dokumentasi source sebelumnya dipertahankan di bawah.

# FleetOne Fluid Management

`fleetone_fluid` is FleetOne addon **#14** for Odoo 19 Community. It owns operational consumption of **non-fuel fluids** such as engine oil, coolant, hydraulic fluid, transmission fluid, gear oil, brake fluid, grease, DEF/urea and similar consumables.

The addon follows FleetWise Version 6 Fluid Ticket concepts while respecting FleetOne's published addon ownership order. FleetWise historically grouped fuel and other fluids together; FleetOne intentionally separates them: conventional fuel/BBM, tanks, pumps, pump-interface import, MPG/GPH and tank weighted-average-cost operations belong to `fleetone_fuel` (#15).

## Core workflow

Fluid Tickets use a controlled lifecycle:

`Draft → Validated → [Waiting Stock] → Posted`

Posted tickets are historical evidence. A manager correction uses a controlled **Void / Reverse** process. Stock-managed tickets create physical Odoo Stock issue/reversal evidence; external tickets keep an explicit external unit-cost snapshot. Posted tickets can submit their meter snapshot through the public `fleetone_meter` owner service and append immutable `fleetone.inventory.transaction` evidence through the Inventory owner service.

FleetWise-style **Tagged Tickets**, **Post Tagged Tickets**, **Posted Fluid Tickets**, and **Recover Fluid Tickets** are retained. Recovery recomputes sequential meter/consumption analytics for out-of-sequence ticket entry without silently rewriting authoritative Meter history.

## Canonical ownership

- Unit master: `fleet.vehicle` (`fleetone_vehicle`).
- Component master: `fleetone.component.registry` (`fleetone_component`).
- Meter master/history: `fleetone_meter`.
- Physical inventory: Odoo Stock; FleetOne stocking/cost profile and immutable inventory ledger: `fleetone_inventory`.
- Digital evidence: `fleetone_documents`.
- Non-fuel Fluid Type and Fluid Ticket: **this addon**.
- Fuel tanks/pumps/MPG/GPH/pump import: `fleetone_fuel` (#15), not this addon.

## Enterprise controls

The package contains dedicated roles, allowed-company record rules, backend lifecycle guards, non-forgeable in-process capability tokens for controlled evidence links, professional List/Form/Search views, statusbar, action buttons, smart buttons, One2many row navigation, pivot/graph analysis, QWeb ticket report, review activities, recovery evidence, tests, and deterministic source validation.

## Runtime boundary

The delivered artifact is source/static validated. Actual Odoo install/upgrade and tagged tests must be executed on the user's Windows Odoo environment before runtime completion is claimed. See `docs/RUNTIME_TESTING.md`.


