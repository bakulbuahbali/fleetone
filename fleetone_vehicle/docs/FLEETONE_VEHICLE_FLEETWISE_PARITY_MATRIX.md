



# FleetOne Vehicle — FleetWise V6 Parity Matrix

| FleetWise V6 target | Source pages | Vehicle-stage treatment |
|---|---:|---|
| Unit as vehicle/equipment/fixed asset and unique Unit ID | 41–42 | Canonical `fleet.vehicle`, `fleetone_unit_type`, Base Unit ID, controlled create/adopt/renumber workflow; Unit ID remains the only FleetOne business-required creation input via a neutral native Odoo model fallback |
| General info: VIN/serial, manufacturer/model/year, department/location | 42 | Native Odoo + Base fields + Vehicle equipment serial |
| Specifications: weight/size/tire/axle | 42 | Base weight/dimensions/axle + Vehicle tire configuration |
| Fuel & Meters baseline | 43 | Base baseline only; authoritative history deferred to `fleetone_meter` |
| Highway Tax / Form 2290 | 43 | Base Highway Tax fields |
| Acquisition & Disposal | 44 | Base acquisition/disposal + Vendor integration |
| Insurance & Warranty | 44 | Base summary + insurer partner; full policy/claims deferred |
| User Defined Fields | 45 | Base six UDF fields and company labels |
| Notes | 45 | Base internal notes + Odoo chatter |
| Repair History | 46 | Deliberately deferred to repair/history owners |
| PDF Files | 46–47 | Odoo attachments smart button; classification/expiry deferred to Documents |
| Change Unit ID | 48 | Manager-only audited wizard; record ID/Many2one integrity preserved |
| Unit Component | 49 | `fleetone_component` owner |
| License & Permit | 49 | `fleetone_license` owner |
| Unit Meter | 50 | `fleetone_meter` owner |
| Unit Picture | 51 | Picture gallery kept here |
| Unit PM Schedule | 52–53 | `fleetone_pm` owner |
| Unit Tickler | 54 | `fleetone_tickler` owner |





