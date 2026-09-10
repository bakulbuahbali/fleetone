# Security Matrix

| Role | Workbench | Checkpoints | Create Review | Source drill-down |
|---|---:|---:|---:|---|
| Recall Viewer | Read | Read | No | Normal source ACL/rules |
| Recall User | Read | Read | Yes, governed wizard | Normal source ACL/rules |
| Recall Manager/Admin | Through implied Recall roles | Read | Yes | Normal source ACL/rules |

Checkpoint direct RPC/import creation is denied unless the server-internal token is present. Write/delete are always denied. Aggregate cross-domain counts may use bounded `sudo()` for immutable review snapshots, but drill-down actions never sudo.
