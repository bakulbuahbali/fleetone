# FleetOne Documents — FleetWise V6 Parity Matrix

FleetWise V6 is used as the functional direction, adapted to Odoo relational/document conventions rather than copying the VB storage design.

| FleetWise target / principle | FleetOne Documents implementation | Status |
|---|---|---|
| Common browse/search controls across forms | Odoo 19 list/search/form, filters, group-by and direct record navigation | IMPLEMENTED IN ODOO STYLE |
| Employee information and evidence | Documents can be linked to canonical `fleetone.driver` and `hr.employee`; #8 owns license/certification/medical/training lifecycle | IMPLEMENTED / OWNER-SAFE |
| Unit regulatory evidence | Documents link to Unit License / Vehicle License / Permit owned by #9 | IMPLEMENTED / OWNER-SAFE |
| Unit Picture: unlimited pictures per Unit | Kept in `fleetone_vehicle` as `fleetone.vehicle.picture`; #10 does not duplicate it | PRESERVED WITH NAMED OWNER |
| Shared digital files | Odoo `ir.attachment` + `fleetone.document.line` version evidence replaces network-path dependence | IMPLEMENTED |
| Expiry/reminder operational work | Stored expiry/compliance state + daily refresh + native Odoo activity scheduling | IMPLEMENTED |
| Auditability and non-destructive history | Lifecycle/archive, chatter, version lines, retention policy, guarded delete | HARDENED |
| Search by meaningful business criteria | document number/name/reference/type/Unit/Driver/component/partner/responsible + expiry/compliance filters | IMPLEMENTED |

FleetWise later domains such as Repair, Contract, Insurance and Compliance are not pulled backward into addon #10.

