# FleetOne Component — Enterprise Completeness Matrix

| Dimension | Source status | Evidence | Runtime status |
|---|---|---|---|
| Project identity / standalone boundary | PASS | Manifest + Guardrail; no Core247 dependency | N/A |
| Development-order direction | PASS | Depends only on standard Odoo + completed FleetOne predecessors | Runtime module graph pending |
| Original active structural preservation | PASS | 47-file baseline contract; no original model/field/method/XML-ID/ACL-ID missing | Behavior pending |
| Vehicle ownership handoff | PASS | `fleetone.vehicle.component.type` + `fleetone.vehicle.component` compatibility owner implemented | Runtime pending |
| FleetWise Component Code parity | PASS source scope | Component Template/Code + category/brand/model | Runtime pending |
| FleetWise Unit Component parity | PASS source scope | Serialized Registry, unlimited Unit relation, serial/warranty, identity protection | Runtime pending |
| Controlled lifecycle | PASS source review | Receive/Install/Remove/Replace/Scrap backend methods + wizards + immutable events | Runtime business smoke pending |
| Warranty | PASS source review | Policy + Registry snapshot/status + reminder cron | Runtime cron/activity pending |
| Component readings | PASS source review | Reading model + Unit snapshot + immutability + analysis | Runtime pending |
| Stock / Maintenance bridges | PASS bounded source scope | Configurable bridge; installer backend authorization; no future-owner engines | Runtime coexistence pending |
| Odoo 19 constraint migration | PASS source/static | 14 `models.Constraint` declarations; legacy `_sql_constraints` = 0 | Registry load pending |
| Enterprise forms | PASS source/static | Registry workflow form + all browsed model forms | Runtime rendering pending |
| Search views | PASS source/static | Form/list/search coverage for 9 browsed persistent models | Runtime rendering pending |
| List quality | PASS source review | Odoo 19 `<list>`, useful columns/badges, historical rows protected | Runtime rendering pending |
| Security architecture | PASS source review | Canonical groups, compatibility aliases/inactive rules, ACLs/rules/backend methods | Runtime role tests pending |
| Human-friendly structure | PASS | Focused enterprise override/wizard files + documentation | N/A |
| Test source | PASS prepared | 28 meaningful `test_*` methods | **NOT EXECUTED HERE** |
| Deterministic source validator | PASS when final run is green | `scripts/validate_manifest.py` | N/A |
| Fresh Odoo 19 install | PENDING | User Windows Odoo acceptance | NOT RUN |
| Odoo 19 upgrade/idempotency | PENDING | User Windows Odoo acceptance | NOT RUN |
| Production readiness | PENDING | Requires runtime + environment acceptance | NOT CLAIMED |

Source-complete means ready for Windows install testing; it does not mean runtime-validated or production-ready.




