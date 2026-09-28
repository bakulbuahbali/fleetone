# FleetOne Recall — FleetWise Version 6 Parity Matrix

FleetWise V6 page 71 defines Recall Campaign behavior. The implementation translates that behavior into Odoo 19 while reusing FleetOne predecessor owners.

| FleetWise Recall target | FleetOne implementation | Status |
|---|---|---|
| Select Repair Code | `repair_code_id` → canonical `fleetone.pm.repair.code` | IMPLEMENTED |
| Select Manufacturer | `manufacturer_id` → standard Fleet vehicle model brand | IMPLEMENTED |
| Select Model | `model_id` → standard `fleet.vehicle.model`, constrained to manufacturer | IMPLEMENTED |
| Choose Repair Orders or Ticklers | `action_type` locks one canonical generation path per campaign | IMPLEMENTED |
| Detailed instructions | required `instructions` on campaign, copied into generated job/tickler work description | IMPLEMENTED |
| Select Units | dedicated FleetWise-style selection wizard | IMPLEMENTED |
| Select each Unit for recall | multi-select matching managed Units, with server-side revalidation | IMPLEMENTED / ODOO ENHANCED |
| Employee displayed | current canonical `fleetone_driver` captured as Unit snapshot | IMPLEMENTED |
| Location displayed | FleetOne Unit location captured as snapshot | IMPLEMENTED |
| Department displayed | FleetOne Unit department captured as snapshot | IMPLEMENTED |
| Unlimited Units per campaign | One2many campaign membership, database uniqueness only per Campaign+Unit | IMPLEMENTED |
| Save & New style iterative addition | wizard can be reopened repeatedly and can add multiple Units per pass | IMPLEMENTED IN ODOO STYLE |
| Generated Repair Order | canonical `fleetone.repair.order` + one Repair Job using campaign Repair Code | IMPLEMENTED |
| Generated Tickler | canonical `fleetone.vehicle.tickler` | IMPLEMENTED |
| Progress/history | Unit states, generated provenance, immutable events, Maintenance History backlink | ENTERPRISE EXTENSION |
| Recall Brief / Progress printing | two QWeb PDF reports | ENTERPRISE EXTENSION |

Recall does not duplicate Repair, Tickler, Workshop, Unit, PM Repair Code, vendor, or Maintenance History engines.

