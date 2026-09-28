# FleetOne Repair Management — Odoo 19 Community

`fleetone_repair` is FleetOne addon **#22**. It owns FleetWise-style Repair Orders
for maintenance performed inside the company shop or by an outside vendor. The addon
consumes predecessor authorities instead of cloning them.

## Repair Order business surface

The Repair Order follows the four FleetWise work areas:

1. **General Information** — Unit, inside/outside mode, Repair Location or Vendor,
   Department, Tax Code, meter snapshots, warranty/DOT context, owner and notes.
2. **Repair Codes / Jobs** — unlimited jobs using the shared PM Repair Code authority,
   including Assembly/Component, Cost Code, instructions, standard hours, PM schedule
   and Tickler provenance.
3. **Labor / Vendor** — unlimited mechanic or outside-vendor charges per job; mechanics
   reuse canonical `fleetone.driver` and its RO billing rate.
4. **Parts** — FleetOne Part + Odoo Stock issue/return, location average-cost context,
   vendor-supplied Parts, warranty flag, immutable Repair and Inventory evidence.

## Predecessor integration

- Unit: `fleet.vehicle` / `fleetone_vehicle`.
- Repair Code and Due PM: `fleetone_pm`.
- Cost Code and common System Control: `fleetone_base`.
- Assembly/Component: `fleetone_component`.
- Mechanic identity/rate: `fleetone_driver`.
- Meter reading evidence: `fleetone_meter` public owner service, source `repair`.
- Part/Inventory/Stock evidence: `fleetone_inventory` + Odoo Stock.
- Outside repair/parts vendor and Vendor History: `fleetone_vendor`.
- Due findings and protected resolution: `fleetone_tickler`.
- Tire-specific execution remains `fleetone_tire`; Repair only carries the Repair Code
  tire-procedure reminder/context.

No dependency on `fleetone_workshop` (#23) or any later addon is allowed.

## Enterprise workflow

`Draft → Open → In Progress → Waiting Parts/Waiting Vendor → Ready to Close → Closed`.
Manager-only reopen/cancel controls preserve PM, Tickler, Stock, Meter, Part Transaction
and Update Log history. Part issue/return uses explicit Pending states so Odoo Stock
validation remains authoritative before immutable FleetOne evidence is finalized.

## Verification status

The delivered source has deterministic static validation and independent predecessor
contract auditing. Windows Odoo activation and Odoo post-install/upgrade tests remain
separate runtime gates and are not claimed by source validation.

