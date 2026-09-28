# FleetOne License & Certification — Cross-Addon Reference Scan

A read-only scan of the supplied active FleetOne source (excluding every digit-prefixed basename) was used to identify cross-addon contracts relevant to addon #8.

## Significant findings

- `fleetone.driver.license` is referenced by the active License/Cert source and by finished Driver helper/registry documentation; Driver explicitly hands ownership to #8.
- `fleetone.driver.medical` and `fleetone.driver.training` are explicit Driver #7 handoff identities to #8.
- `fleetone.driver.certification` is internal to License/Cert bridges and type master navigation.
- `fleetone.license.type` appears in both #8 Driver License and old addon #9 employee/unit license code. This is a real shared-master collision and is resolved by early canonical ownership in #8.
- old addon #9 `fleetone.employee.license` overlaps the Employee/Driver license domain now owned by #8; it must be reconciled during addon #9 build instead of installed as a parallel employee license register.
- Traffic Violation, Time Tracker, Documents and Unit License/Permit remain later named-owner domains.

## Dependency result

Addon #8 requires only standard Odoo modules and completed predecessors. No executable reference forces a hard dependency on `fleetone_license`, `fleetone_documents`, `fleetone_payroll_time`, or any Core247 module.

