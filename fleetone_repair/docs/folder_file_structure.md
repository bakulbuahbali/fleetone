

# FleetOne Repair — Human-Friendly File Structure

```text
fleetone_repair/
├── __init__.py / __manifest__.py
├── models/
│   ├── repair_order.py              # RO header, workflow, PM/Tickler/Meter/Vendor handoffs
│   ├── repair_job.py                # Repair Code work lines
│   ├── repair_labor.py              # mechanic / outside vendor cost
│   ├── repair_part.py               # Part + controlled Odoo Stock issue/return
│   ├── repair_part_transaction.py   # immutable RO Part evidence
│   ├── repair_update_log.py         # immutable workflow/update evidence
│   ├── fleet_vehicle.py             # Unit navigation
│   ├── pm_repair_code.py / pm_schedule.py
│   ├── tickler.py / tickler_package.py
│   ├── vendor.py / part.py
│   ├── res_company.py / res_config_settings.py
│   └── tracker_unit_inherit.py      # exact original bridge
├── wizards/                         # close, reopen, Due PM, Due Tickler
├── security/                        # dedicated roles, ACLs, company rules
├── data/                            # sequences, stale-open activity cron
├── views/                           # enterprise browse/form/search/inherited UI
├── report/                          # printable Repair Order
├── tests/                           # owner/security/UI regression tests
├── scripts/                         # deterministic source validator
└── docs/                            # guardrail, preservation, parity, UI, runtime evidence
```


