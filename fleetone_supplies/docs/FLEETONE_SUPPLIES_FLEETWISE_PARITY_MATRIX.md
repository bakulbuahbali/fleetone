
# FleetOne Supplies — FleetWise V6 Parity Matrix

FleetWise Version 6 pages 94–96 define the Supplies Inventory Transaction behavior used as the functional target.

| FleetWise behavior | FleetOne/Odoo 19 implementation | Source status |
|---|---|---|
| Reduce inventory by issuing Parts to an employee instead of a Repair Order | `fleetone.supplies.tx` requires an active FleetOne Employee / Driver; no RO is created | IMPLEMENTED |
| Step 1: select employee and location | Header `recipient_id` + FleetOne-enabled `source_location_id` | IMPLEMENTED |
| Enter transaction date/time | `transaction_date` from Inventory document foundation | IMPLEMENTED |
| User name automatically recorded when security is enabled | `responsible_user_id` default current user + immutable `posted_by_id`/`posted_at` evidence | IMPLEMENTED / HARDENED |
| Step 2: select Part and issued quantity | `fleetone.supplies.tx.line` with active Part, UoM and positive quantity | IMPLEMENTED |
| Part cost displayed from Inventory | Live source location average cost; role-sensitive cost visibility | IMPLEMENTED |
| Unlimited Parts on one Supply Transaction | One2many lines with no artificial application line cap; duplicate Part in the same document is prevented to keep one auditable quantity per Part | IMPLEMENTED / HARDENED |
| Step 3: Post Supplies | Controlled Odoo Stock Picking/Moves from source to Inventory/Loss consumption location | IMPLEMENTED |
| Posting updates inventory | Odoo Stock is physical authority; no direct Supplies mutation of `stock.quant` | IMPLEMENTED |
| Posted Supplies cannot be changed and becomes Closed | Posted state is backend immutable except predecessor-approved Internal Note; status maps FleetWise Closed → FleetOne Posted | IMPLEMENTED / HARDENED |
| Transaction history / evidence | Immutable `fleetone.inventory.transaction` rows with `transaction_type='supplies'`, negative quantity and Stock links | IMPLEMENTED |
| Employee traceability | Canonical FleetOne Employee / Driver plus optional linked HR Employee | IMPLEMENTED |
| Printed handover evidence | QWeb Supplies Issue Note with issuer/recipient signature areas | ENTERPRISE ADDITION |

FleetOne adds readiness, stock reservation recheck, stale-readiness invalidation, multi-company security, chatter, smart navigation, analytics and Odoo Stock traceability without changing FleetWise's core business meaning.

