# FleetOne License — FleetWise V6 Parity Matrix

| FleetWise Unit License & Permit intent | FleetOne #9 implementation |
|---|---|
| Unlimited licenses and permits per Unit | `fleetone.unit.license` One2many register linked to canonical `fleet.vehicle`. |
| License/Permit Type classifies each document | Shared `fleetone.license.type` from #8 plus #9 `fleetone.permit.type`. |
| Unit ID cannot be changed on established record | `vehicle_id` is backend identity-locked after create. |
| License Type cannot be changed on established record | `license_type_id` / `permit_type_id` are backend identity-locked after create. |
| Expiring documents appear in reminders | expiry status, warning lists, scheduled review activities and reminder dates. |
| Unit Master remains separate from License & Permit | Odoo `fleet.vehicle` stays canonical; smart buttons/tabs navigate regulatory evidence. |
| Operational browsing/searching | dedicated Odoo 19 search views, filters, grouping and enterprise lists. |
| Modern audit/evidence | chatter/activity on canonical Unit document, attachments, controlled renewal reason and lifecycle buttons. |

The implementation modernizes the FleetWise desktop form while preserving its
business invariants rather than recreating its legacy UI literally.

