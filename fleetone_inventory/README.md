# Release 19.0.2.2.0 — Batch03 (13 Oktober 2026)

Lihat README_BATCH03_ID.md pada root paket untuk perubahan dan upgrade terbaru. Source/static validation serta 32 isolated source-logic tests telah dijalankan. Runtime Odoo/PostgreSQL/Windows dan cetak PDF belum dijalankan. Dokumentasi source sebelumnya dipertahankan di bawah.

# FleetOne Inventory

Enterprise spare-parts inventory control for **FleetOne standalone on Odoo 19 Community**.

`fleetone_inventory` is addon **#13** in the FleetOne development order. It adapts the FleetWise Version 6 Inventory Module to Odoo 19 without creating a second stock engine.

## Core ownership

- Odoo `product.product` remains the canonical stockable-product master.
- Odoo `stock.quant`, `stock.move`, `stock.picking`, warehouses and locations remain the physical stock authority.
- `fleetone.part` adds FleetOne/FleetWise Part identity, supplier qualification and operational navigation.
- `fleetone.inventory.master` adds the FleetWise per-Part/per-location profile: Bin/Shelf, Low/High level, primary/alternate supplier and location-level operational weighted average cost.
- `fleetone.inventory.adjustment` owns controlled **Quantity** and **Part Cost** adjustments.
- `fleetone.inventory.quick.receive` owns the standalone one-step FleetWise Quick Receive workflow.
- `fleetone.inventory.return` owns controlled returns to Parts Suppliers.
- `fleetone.inventory.transaction` is immutable business evidence that supplements, but never replaces, Odoo stock history.

## Deliberate downstream ownership

The original Inventory design also mentioned Transfer, Supplies, Purchase/PO Receipt and Automated PO. FleetOne's published dependency order assigns those executable workflows to:

- #16 `fleetone_transfer`
- #17 `fleetone_supplies`
- #18 `fleetone_purchase`

This addon reserves stable transaction types and stock/document extension points for those later owners but does **not** depend on them.

## Enterprise behavior

- Multi-location and multi-warehouse inventory.
- Bin/Shelf master per FleetOne-enabled internal location.
- Low/High levels, minimum reorder quantity and searchable Low Stock status.
- Primary and alternate Parts Supplier.
- FleetWise-style location average cost with controlled weighted-average updates.
- Quick Receive with supplier, freight, tax snapshot, Odoo incoming picking and immutable before/after evidence.
- Vendor Return with return cost, freight/tax snapshot, Odoo outgoing picking and controlled remaining weighted average cost.
- Quantity Adjustment through Odoo `stock.quant` inventory mode.
- Part Cost Adjustment without fabricating physical stock.
- Lifecycle and evidence guards enforced in Python, not only through form visibility.
- Professional Form/List/Search views, statusbars, smart buttons, body actions and One2many row actions.

## Runtime boundary

Source/static validation does not prove Odoo runtime success. Install/upgrade and tagged Odoo tests must still run on the user's Windows Odoo 19 environment before the addon is frozen.

