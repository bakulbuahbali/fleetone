# Feature Preservation Matrix

| Original active artifact | Runtime feature before rebuild | Corrected treatment |
|---|---|---|
| addon identity/summary | metadata only | preserved and hardened |
| root `__init__.py` | imported generated controller/models | preserved module initialization with real models/wizards; controller compatibility retained |
| generated controllers | commented examples only | retained as safe no-route compatibility placeholder |
| generated `models/models.py` | commented placeholder only | retained as compatibility placeholder; real models split by responsibility |
| `views/views.xml` | commented records only | retained no-op compatibility filename; real views moved to named business files |
| `views/templates.xml` | commented templates only | retained no-op compatibility filename; no public website exposure added |
| `security/ir.model.access.csv` | referenced non-existent generated placeholder model and was not loaded | replaced by explicit enterprise ACL matrix and loaded |
| `demo/demo.xml` | commented sample only | retained as no-op demo placeholder |
| folder structure design note | planned Maintenance History capabilities | implemented substantially: header/detail aggregation, Unit/Repair hooks, settings, reports, filters, cron, tests |
| basenames beginning `0` | user-designated backups | excluded |

No active business workflow existed to remove. The rebuild converts the non-functional scaffold into the requested Maintenance History capability while retaining safe compatibility filenames.

## Planned-but-not-required scaffold items

The original active folder-structure note also listed several optional artifacts. They are not silently omitted:

| Planned item | Decision | Reason |
|---|---|---|
| dedicated History sequence | NOT REQUIRED | one History row is one-to-one with a canonical Repair Order, so a second business number would create competing identity |
| generic server actions | REPLACED BY GUARDED OBJECT ACTIONS | Rebuild/preview/navigation are explicit Python methods with backend authorization |
| Maintenance History mail templates | DEFERRED TO ALERT OWNER | History is a read/audit surface; proactive notifications belong to later `fleetone_alerts` rather than creating duplicate notification ownership |
| custom JS controller | NOT REQUIRED | native Odoo 19 search, wizard, list, smart-button, pivot and graph behavior satisfies the review contract without fragile client code |
| custom SCSS | NOT REQUIRED | native enterprise form/list hierarchy is preferred over decorative styling that adds no business capability |

These decisions are intentional architecture/preservation decisions, not test-driven simplification.

