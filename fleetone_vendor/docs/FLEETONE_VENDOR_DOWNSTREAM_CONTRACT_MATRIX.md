
# FleetOne Vendor — Downstream Contract Matrix

The supplied FleetOne composite was scanned read-only for active later-addon
references while excluding basenames starting with `0`.

| Later addon | Direct active reference observed | Vendor obligation |
|---|---|---|
| `fleetone_component` | `fleetone.vendor` | Preserve Vendor model identity and stable partner/company/code semantics for component supplier/warranty references. |
| `fleetone_vehicle` | Vendor menu/XML references including `menu_fleetone_vendor_root` | Preserve stable Vendor navigation XML ID and vendor acquisition entry point. |

In addition, the original Vendor models intentionally expose generic
`source_model`, `source_res_id`, and source/reference fields for future
Purchase, Receipt, Bill, Inventory and Repair owners.  Those are extension
contracts, **not** permission for addon #3 to depend on later FleetOne addons.

Dependency direction remains:

`fleetone_base → fleetone_security → fleetone_vendor`

No reverse dependency and no Core247 bridge is introduced.

