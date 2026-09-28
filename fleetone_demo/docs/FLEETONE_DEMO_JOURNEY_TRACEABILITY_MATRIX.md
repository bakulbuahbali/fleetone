

# FleetOne Demo — Journey Traceability Matrix

Version: `19.0.3.0.4` / catalog `2026.09.21.MBM2`

## Quick profile

| Seq | Journey Key | Scope | Expected Evidence | Runtime Owner |
|---:|---|---|---:|---|
| 10 | source.compatibility | Source/runtime compatibility | 1 | fleetone_demo |
| 20 | quick.foundation | Reusable Foundation | 20 refs | foundation service |
| 30 | quick.master.supplement | Supporting masters | 23 | Quick master generator |
| 40 | quick.inventory.master | Inventory masters | 6 | E4 bounded group |
| 50 | quick.fuel_fluid | Fuel + Fluid | 3 | E4 bounded group |
| 60 | quick.inventory_movement | Transfer + Supplies | 2 | E4 bounded group |
| 70 | quick.purchase | Purchase aggregate | 2 | E4 bounded group |
| 80 | quick.tire | Tire aggregate | 4 | E4 bounded group |
| 90 | quick.pm | PM | 1 | E4 bounded group |
| 100 | quick.workshop | Workshop | 1 | E4 bounded group |
| 110 | quick.tickler | Tickler + event | 2 | E4 bounded group |
| 120 | quick.tools | Tool inventory/assignment + events | 6 | E4 bounded group |
| 130 | quick.assignment | Assignment + history | 2 | E4 bounded group |
| 140 | quick.trip | Trip + event | 2 | E4 bounded group |
| 150 | final.validation | Final dataset validation | 1 | validation service |

Quick owned/side-effect evidence totals 54; Foundation remains 20 reusable references.

## Full/Sales/Training migration base

The source-backed enterprise spine is decomposed into bounded source references, company, partners, locations, vehicle models, people/drivers and hero units. Downstream official FleetOne domains remain traceable in dependency order. Where the former generator has no bounded producer yet, the Journey Registry records that scope as `Pending Producer` and execution stops `BLOCKED`. This is intentional no-scope-reduction behavior.

## Official domain traceability

The active enterprise catalog retains explicit requirements for Component, Driver License/Certification, Vehicle License/Permit, Documents, Tracker, Meter, Inventory, Fluid, Fuel, Transfer, Supplies, Purchase, Tire, PM, Tickler, Repair, Workshop, Maintenance History, Recall, Assignment, Trip, Payroll/Time, Violation, Tool Inventory, Tool, Contract, Insurance, Compliance, Alerts, Reporting, Dashboard, Integration, Mobile and AI Predictive.

`fleetone_maintenance_recall` remains supplemental/optional and is not promoted to official addon #41.

## Reporting acceptance

The registry includes explicit hard gates for L1 Operational, L2 Exception & Control, L3 Management, L4 KPI, L5 Analytical, L6 Executive, L7 Compliance/Audit and L8 Stakeholder reporting sufficiency. No level passes merely because one token record exists.


