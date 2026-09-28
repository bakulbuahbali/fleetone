# FleetOne Insurance — Full Structural Inventory

## Source package inventory

- Final source/evidence files: **72** (excluding ZIP and bytecode caches).
- Python files: **31**.
- XML files: **20**.
- CSV files: **1**.
- Owned persistent ORM models: **9**.
- Owned transient ORM models: **3**.
- Dedicated Search View models: **9/9**.
- Prepared Odoo runtime test methods: **52**.
- Digit-prefixed packaged basenames: **0**.
- Legacy `_sql_constraints`: **0**.
- Later FleetOne dependencies (#34+): **0**.
- Core247 dependencies: **0**.

## Canonical owner models
1. `fleetone.insurance.policy` — Policy portfolio and protected lifecycle.
2. `fleetone.insurance.coverage` — reusable Coverage master.
3. `fleetone.insurance.policy.coverage` — policy-specific coverage terms.
4. `fleetone.insurance.policy.vehicle` — time-bounded Unit coverage / Primary Policy.
5. `fleetone.insurance.premium` — premium/installment operational evidence.
6. `fleetone.insurance.endorsement` — controlled Policy changes.
7. `fleetone.insurance.claim` — Claim case lifecycle and provenance.
8. `fleetone.insurance.claim.cost` — Claim cost/settlement support evidence.
9. `fleetone.insurance.claim.event` — immutable Policy/Claim audit ledger.

## Transient workflows
- `fleetone.insurance.policy.renew.wizard`.
- `fleetone.insurance.claim.register.wizard`.
- `fleetone.insurance.policy.endorse.wizard`.

## Predecessor extensions
- `fleet.vehicle`: Policy/Claim counters, Primary Policy and Vehicle insurance-summary synchronization.
- `res.partner`: Insurer/Broker role metadata and KPI navigation.
- `fleetone.tracker.unit`: preserved six-key Insurance bridge plus Policy/Claim navigation.
- `fleetone.document`: explicit Policy/Claim evidence links.
- `purchase.order`: Insurance procurement/claim reference only; Purchase remains owner.
- `fleetone.repair.order`: Claim linkage/navigation.
- `fleetone.contract`: Insurance Policy/Claim linkage/navigation.

## Operational assets
Dedicated Search/List/Form for all nine persistent Insurance models; Policy and Claim Kanban/Calendar/Pivot/Graph; monetary evidence analysis; three modal wizards; sequences; Coverage seeds; activities/cron; QWeb Policy and Claim reports; role hierarchy, ACLs and company rules; deterministic validator and prepared tests.

Digit-prefixed backup files and tutorial scaffold are excluded from production package.

