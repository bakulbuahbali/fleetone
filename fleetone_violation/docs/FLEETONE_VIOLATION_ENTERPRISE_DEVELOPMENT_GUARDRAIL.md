# FleetOne Violation — Enterprise Development Guardrail

This document is a hard gate, not optional guidance.

| Gate | Requirement | #29 decision | Status |
|---|---|---|---|
| 0 | PROJECT IDENTITY PREFLIGHT | FleetOne standalone; `fleetone_violation`; #29; Odoo 19 CE; predecessors #1–#28 only | PASS |
| 1 | CODEX BUKAN ARCHITECT | Architecture/ownership/security fixed before implementation; Codex not executed | PASS |
| 2 | EXISTING FUNCTION PRESERVATION | Driver handoff 11 fields/8 methods + line 10/2; Tracker bridge; historical ACL ID | PASS |
| 3 | ENTERPRISE COMPLETENESS BUKAN SEKADAR TEST PASS | Real workflow, points, appeal, settlement evidence, provenance, security, reporting, runtime boundary | PASS |
| 4 | FULL STRUCTURAL INVENTORY | Scaffold, active source, named-owner contracts, model/UI/security/report assets inventoried | PASS |
| 5 | HUMAN-FRIENDLY CODING STRUCTURE | Focused files by business concern; explicit helpers; no hidden framework | PASS |
| 6 | PROFESSIONAL FORM DESIGN | Statusbar, header actions, smart buttons, body actions, evidence tabs, One2many actions | PASS |
| 7 | UI/UX MATRIX PER MODEL | Dedicated matrix covers every owned persistent model and extensions | PASS |
| 8 | SEARCH VIEW WAJIB | Dedicated Odoo 19 Search view for all nine browsed persistent models | PASS |
| 9 | LIST VIEW ENTERPRISE QUALITY | Operational identifiers/state/date/resource/severity/points/fines + badges, sums, row actions | PASS |
| 10 | SECURITY TIDAK BOLEH DIKALAHKAN UI | ACL + rules + backend authorization + immutable evidence | PASS |
| 11 | DATABASE IDENTIFIER & ORM NAMING SAFETY | `models.Constraint`, no `_sql_constraints`, <=63-byte identifiers, explicit short M2M, safe ORM bases | PASS |
| 12 | CODE STYLE HUMAN FRIENDLY | Direct ORM, descriptive actions, shallow helpers, stable XML IDs | PASS |
| 13 | COMMENTS YANG BERGUNA | Comments explain ownership/security/non-posting/provenance decisions | PASS |
| 14 | CODEX RETRY LIMIT | Future Codex runtime repair max 2 bounded cycles per proven failure family | PASS |
| 15 | ENTERPRISE COMPLETENESS MATRIX | Product/workflow/UI/security/integration/reports/tests/runtime truth accounted separately | PASS |

Codex may never choose architecture, simplify away predecessor contracts, add later dependencies, weaken security, fabricate accounting/payroll behavior, or retry indefinitely. If later runtime evidence requires Codex, it receives only the proven root-cause family and must stop after two failed bounded correction cycles.
