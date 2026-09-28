
# FleetOne Tire — Predecessor Integration Contract

- `fleet.vehicle` is the only Unit master. Tire adds mounted Tire navigation; it never creates `fleetone.vehicle.master`.
- `fleetone.vehicle.meter` / `fleetone.vehicle.meter.line` are mileage authority. Tire uses `current_effective_value` to survive physical meter replacement.
- `fleetone.fuel.ticket` already posts authoritative Meter evidence; Tire does not create a second Fuel/Mileage pipeline.
- `product.product` and Odoo Stock remain physical bulk inventory authority. `fleetone.part` supplies FleetOne Part identity/policy. Tire mounting never writes `stock.quant`.
- `purchase.order` / `purchase.order.line` remain purchase authority. Tire serialization from Purchase is allowed only after `qty_received > 0`, cannot exceed received quantity not already represented by Tire records, and requires a private in-process serialization capability token. Purchase cost is taken from completed FleetOne Purchase receipt Stock Move evidence (`fleetone_received_unit_cost_company`) when available; only a company-currency-converted PO price fallback is used when posted receipt cost evidence is unavailable.
- `fleetone.vendor` remains Vendor authority. Flat and Retread posting append `fleetone.vendor.history` service events rather than building a second vendor-cost history engine.
- `fleetone_inventory` explicitly deferred Tire inventory specialization to addon #19; Tire consumes that named-owner handoff without rewriting Inventory.
- Addons #20+ are forbidden dependencies. Repair integration remains a downstream concern for `fleetone_repair` (#22); `fleetone_tire` exposes stable Tire APIs instead of reverse-depending on Repair.

