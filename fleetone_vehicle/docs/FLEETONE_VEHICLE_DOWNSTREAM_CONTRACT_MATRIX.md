



# FleetOne Vehicle Downstream Contract Matrix

Later addons must use `fleet.vehicle` as the Unit foreign key. They must not recreate `fleetone.vehicle.master`.

| Later addon | Vehicle contract |
|---|---|
| `fleetone_component` | `vehicle_id -> fleet.vehicle`; install/remove events may snapshot Unit readings |
| `fleetone_license` | license/permit records link to `fleet.vehicle` |
| `fleetone_documents` | classified/expiry-aware documents link to `fleet.vehicle`; existing `ir.attachment` files remain valid |
| `fleetone_tracker` | tracker assignment/history links to `fleet.vehicle` |
| `fleetone_meter` | meter registry, replacement and readings link to `fleet.vehicle`; Base baseline fields are summaries only |
| `fleetone_inventory` / `fleetone_transfer` | stock location/transfer behavior may reference Unit without redefining vehicle identity |
| `fleetone_fluid` / `fleetone_fuel` | use Base tank/expected-consumption baselines and Meter APIs |
| `fleetone_pm` | Base `fleetone_pm_group_id` and canonical Unit; schedule/due engine owned there |
| `fleetone_tickler` | non-urgent defect/tickler engine links to canonical Unit |
| `fleetone_repair` / workshop/history | repair/service history links to canonical Unit; do not copy Unit master fields |
| `fleetone_assignment` / trip | driver/unit assignment uses canonical Unit |
| `fleetone_contract` | detailed operating/lease/service contracts link to canonical Unit |
| `fleetone_insurance` | full policy/claim engine links to Unit; Vehicle retains summary insurer only |
| reporting/dashboard/AI | consume Unit ID, lifecycle, condition and downstream facts without owning operational identity |





