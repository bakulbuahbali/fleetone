# FleetOne Component — FleetWise Version 6 Parity Matrix

| FleetWise V6 target | FleetOne implementation | Status |
|---|---|---|
| Common browse/search behavior (pp. 9–16) | Odoo 19 form/list/search, filters, groupings, smart navigation and analysis actions | IMPLEMENTED IN ODOO STYLE |
| Assembly Code concept (pp. 17–18) | Hierarchical `fleetone.component.category` supports major system/assembly grouping and later repair-cost analysis | IMPLEMENTED FOUNDATION |
| Component Code Form (p. 19) | `fleetone.component.template` is the canonical Component Code/template, backed by brand/model/category and serial/warranty/service rules | IMPLEMENTED / ENRICHED |
| Component Code identifies engine/transmission-style primary components (p. 19) | Categories/templates + derived primary Unit Engine/Transmission/Battery fields | IMPLEMENTED |
| Unit Component Form (p. 49) | Serialized `fleetone.component.registry` linked to one current `fleet.vehicle` plus immutable event history | IMPLEMENTED / ENRICHED |
| Unlimited components per Unit (p. 49) | Unit relation is One2many from `fleet.vehicle`; no fixed component-row limit | IMPLEMENTED |
| Serial number per Unit Component (p. 49) | Registry `serial_no` with template serial-required policy and company uniqueness | IMPLEMENTED |
| Warranty information and later RO warning contract (p. 49) | Registry warranty snapshot/status + policies/reminders; later `fleetone_repair` can consume stable warranty status | FOUNDATION IMPLEMENTED |
| Unit ID and Component Code cannot be casually changed after establishment (p. 49) | Unit identity stays on finished `fleet.vehicle`; Registry company/template is backend-immutable after lifecycle begins | IMPLEMENTED / HARDENED |
| Major component lifecycle across replacement | Receive/Install/Remove/Replace/Scrap controlled actions with event evidence | ENTERPRISE EXTENSION |
| Unit License & Permit / Unit Meter / Unit PM / Tickler are separate forms (pp. 49–54) | Explicitly not recreated in Component; later named owner addons retain scope | OWNERSHIP PRESERVED |

The FleetWise blueprint is adapted to Odoo relational identity: Unit ID renumbering does not require rewriting component foreign keys because components reference the stable `fleet.vehicle` database identity.




