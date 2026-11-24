

# FleetOne Repair — Downstream Contract Matrix

| Later owner | Repair contract exposed / boundary | Rule |
|---|---|---|
| #23 `fleetone_workshop` | may relate technicians/capacity to Repair Order/Job | Repair does not own workshop capacity |
| #24 `fleetone_maintenance_history` | may aggregate closed Repair/PM/Tire/Meter evidence | Repair immutable evidence remains source fact |
| #25 `fleetone_recall` | may create Repair Orders/Ticklers through normal secured APIs | no Recall engine in Repair |
| #26/#27 Assignment/Trip | may read open-repair availability/context | no reverse dependency |
| #28 Payroll Time | may compare mechanic actual repair labor to standard hours | Repair owns RO labor facts, Payroll owns payroll/time |
| #33/#34 Insurance/Compliance | may inspect Repair evidence | no claim/compliance engine here |
| #35 Alerts | may inspect stale/open/waiting Repair Orders | Repair already owns basic stale activity, Alerts owns cross-module policy |
| #36 Reporting / #37 Dashboard | read Repair facts/totals/evidence | no reporting ownership pulled backward |
| #38 Integration / #39 Mobile | call normal secured Repair operations | no direct immutable-evidence writes |
| #40 AI Predictive | consume historical Repair facts | no predictive engine in Repair |


