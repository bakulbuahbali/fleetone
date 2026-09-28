# FleetWise V6 Parity - Maintenance History

## Source reference

FleetWise V6 describes Maintenance History as a fast review form for maintenance performed on a selected Unit. The form has five logical panels: Unit/filter selection, Repair Orders, Repair Codes, Labor/Vendor, and Parts. It supports Repair Code, Assembly Code, or Cost Code filtering; Repair Orders are shown newest-to-oldest; selecting a Repair Order reveals its Repair Codes; selecting a Repair Code reveals labor and parts; Preview/Print opens the selected Repair Order. The following Part Usage form is read-only history generated from Repair Order parts.

## FleetOne mapping

| FleetWise behavior | FleetOne implementation | Status |
|---|---|---|
| Select Unit | Quick Review wizard + Unit smart button domain | Implemented |
| No Filter | `filter_type=none` | Implemented |
| Repair Code filter | `repair_code_ids` / wizard `repair_code_id` | Implemented |
| Assembly Code filter | `assembly_ids` / wizard `assembly_id` | Implemented as Component Category / Assembly |
| Cost Code filter | `cost_code_ids` / wizard `cost_code_id` | Implemented |
| Repair Orders newest-to-oldest | default order `scheduled_datetime desc` | Implemented |
| Repair Order general information | History header + FleetWise Review page | Implemented |
| Repair Codes for selected RO | protected Job snapshots | Implemented |
| Labor/Vendor for RO/Job | protected Labor snapshots | Implemented |
| Parts for RO/Job | protected Part snapshots | Implemented |
| Preview selected RO | Open Repair Order + QWeb Summary/Detail | Implemented |
| Print selected RO/history | QWeb reports + bulk print wizard | Implemented |
| Part Usage read-only history | Maintenance Part Usage action | Implemented |
| Odometer in history | Repair Order meter snapshots | Implemented |
| Modern analytics | pivot/graph + saved filters | Enterprise extension |
| Workshop execution context | Workshop Order snapshot | Enterprise extension |

No claim is made that Odoo reproduces the legacy VB desktop pixel layout. The business interaction contract is preserved and adapted to native Odoo 19 patterns.

