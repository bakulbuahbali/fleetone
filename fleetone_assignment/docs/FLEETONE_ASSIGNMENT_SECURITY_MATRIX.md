
# FleetOne Assignment — Security Matrix

| Role | Assignment | Lines | Setup | History | Unit–Driver periods | Lifecycle authority |
|---|---|---|---|---|---|---|
| Viewer | Read | Read | Read | Read | Read | None |
| User | Create/edit governed draft/operational data | Create/edit planned lines | Read | Read | Read | Start/Hold/Resume, Quick Assign through backend guards |
| Auditor | Read | Read | Read | Read immutable | Read evidence | None |
| Manager | Managed CRUD subject to state locks | Managed CRUD | Manage | Read immutable | Manage only published bridge actions; no unlink | Approve/Back to Draft/Reassign/Close/Cancel |
| Administrator | Manager + FleetOne Admin scope | same | same | same | same | same |

ACLs and record rules are not trusted as the only protection. Backend workflow
methods reject forged state/evidence writes. `fleetone.assignment.history`
uses a module-private non-serializable capability token for internal evidence
creation. `fleetone.driver.assignment` identity, stop evidence and Assignment
provenance cannot be changed by ordinary RPC/import.

A live controlled Assignment is authoritative: Unit current Driver cannot be
cleared directly, and its period cannot be directly closed, archived or
reopened. Bridge-only period Close/Reopen synchronizes the canonical Unit
current Driver so UI actions cannot create contradictory state.

The only elevated cross-domain operation is narrowly scoped to the validated
current-Driver bridge on one known `fleet.vehicle`/`fleetone_driver_id` target.
It is not a generic `sudo()` authorization engine.

