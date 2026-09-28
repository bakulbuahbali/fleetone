# Enterprise Completeness Matrix

| Dimension | Evidence | Source status |
|---|---|---|
| Project identity | manifest + guardrail | PASS |
| FleetWise Maintenance History parity | parity matrix + Quick Review + FleetWise Review form | PASS |
| Canonical ownership | Repair/Workshop source bridges, protected read model | PASS |
| Existing scaffold preservation | feature preservation matrix + compatibility filenames | PASS |
| Odoo 19 constraints | `models.Constraint`; validator rejects `_sql_constraints` | PASS |
| Human-friendly code structure | responsibility-based Python/XML files | PASS |
| Professional form | header actions, real statusbar, smart buttons, structured notebook | PASS |
| UI/UX per model | UI/UX matrix | PASS |
| Search views | header/job/labor/part/saved-filter search views | PASS |
| Enterprise lists | totals, optional fields, decorations, source buttons | PASS |
| Security | ACL + record rules + backend mutation guard | PASS |
| Multi-company | allowed-company rules on all snapshot layers | PASS |
| Action buttons | Open RO/Workshop/Unit, print, rebuild | PASS |
| Smart buttons | Unit, Repair Order, Workshop Order | PASS |
| One2many buttons | source Job/Labor/Part navigation | PASS |
| Reporting | summary/detail QWeb + bulk print wizard | PASS |
| Analytics | pivot + graph + saved filters | PASS |
| Reconciliation | post-install backfill + Repair/Workshop child hooks + bounded six-hour healing cron | PASS |
| Static validation | validator + Python compileall + XML parse | PASS in build sandbox |
| Odoo runtime tests | `tests/` | READY / not executed here |
| Fresh install on user Windows Odoo | external runtime | NOT YET VALIDATED |
| Upgrade on actual FleetOne database | external runtime | NOT YET VALIDATED |

Enterprise source completeness does not override the runtime acceptance boundary.

