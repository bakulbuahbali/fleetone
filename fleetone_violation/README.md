# FleetOne Violations — Odoo 19 Community

`fleetone_violation` is FleetOne addon **#29**. It owns traffic-violation cases after Driver, Assignment, Trip, and Payroll Time are available. Canonical identities stay in their predecessor owners: Driver=`fleetone.driver`, Unit=`fleet.vehicle`, Assignment=`fleetone.assignment`, Trip=`fleetone.trip`, Payroll=`fleetone.payroll.*`.

FleetWise V6 defines a Violation Code master and an Employee Traffic Violation form: unlimited events per employee, event date, employee, optional vehicle, and unlimited violation details per event. FleetOne keeps that contract and adds controlled workflow, points, appeals, operational settlement evidence, deadline follow-up, immutable audit history, predecessor provenance, analytics, reports, and multi-company security.

Driver #7 explicitly handed `fleetone.driver.violation` and `.line` to addon #29. This addon preserves the complete published contracts: **11 event fields + 8 event methods** and **10 detail fields + 2 detail methods**. The active Tracker method `_prepare_violation_bridge_payload()` is preserved.

Main lifecycle is **Draft → Under Review → Confirmed → Appealed / Settled → Paid → Closed**, with Cancelled as a controlled terminal path. Original public states `draft`, `confirmed`, `paid`, `closed`, `cancelled` remain; enterprise states are additive.

Point-ledger rows and audit events are immutable. Posted settlement evidence is locked. Payroll-deduction flags and Payroll Period links are references only: this addon creates no salary deduction, invoice, journal entry, or `account.move`.

The main form has a real statusbar, workflow actions, smart buttons, body actions, One2many row actions, Trip/Assignment/Tracker provenance, and two QWeb reports. All nine independently browsed persistent models have dedicated Odoo 19 Search/List/Form views; main cases add Kanban/Calendar/Pivot/Graph and details add Pivot/Graph.

Authoritative source: `fleetone(20260821-085119).md`, SHA256 `2ba074716573e17e6882306515a8cbab6733245d0191b6365217b4a1beb9d205`. Every basename beginning with a digit is excluded. Core247 and FleetOne #30+ executable dependencies are forbidden.

Source/static validation is not Windows Odoo runtime acceptance. Install, upgrade, permissions, reports, cron, and workflows must be proven separately in the user's Odoo 19 environment.
