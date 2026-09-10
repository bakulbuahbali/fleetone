# Feature Preservation Matrix

| Baseline / contract | Decision | Final treatment |
|---|---|---|
| Supplemental folder exists but is outside official 40-list | KEEP_IDENTITY | Optional post-40 workbench; official README order unchanged |
| Historical ACL XML ID | KEEP_AND_HARDEN | Read-only alias to canonical Recall Campaign |
| Commented fake tutorial model | REJECT_WITH_REASON | No business capability; canonical Recall already exists |
| Commented public controller/templates | REJECT_WITH_REASON | No public Recall requirement |
| Rich `00__manifest__.py` intent | REASSESS_ONLY | Backup excluded; valid integration intent rebuilt against latest owners |
| Recall campaign engine | REUSE_OWNER | `fleetone_recall` |
| Repair/Tickler generation | REUSE_OWNER | `fleetone_recall` calling canonical owners |
| Maintenance History provenance | REUSE_OWNER | `fleetone_maintenance_history` / `fleetone_recall` |
| Maintenance execution coordination | ADD_WITHOUT_OWNERSHIP_CONFLICT | Workbench fields/actions + immutable checkpoints |
| Workshop execution visibility | REUSE_OWNER | `fleetone.workshop.order` via Recall-generated ROs |
| Alerts | REUSE_OWNER | `fleetone.alert.event` source provenance |
| AI risk | REUSE_OWNER | active `fleetone.ai.prediction` per Recall Unit |
| Integration evidence | REUSE_OWNER | `fleetone.integration.event` provenance |
