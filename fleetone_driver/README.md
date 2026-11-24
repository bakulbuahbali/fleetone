

# Release 19.0.2.1.0 (13 Oktober 2026)

Lihat `README_BATCH_ID.md` pada root paket untuk perubahan dan prosedur terbaru. Source/static validation dan 11 isolated logic tests telah dijalankan; runtime Odoo/PostgreSQL dan PDF belum dijalankan. Dokumentasi berikut dipertahankan dari source asal.

# FleetOne Driver — Odoo 19 Community

`fleetone_driver` is addon #7 in the standalone FleetOne development order. It owns the FleetOne **Employee / Driver Master** layer and keeps Odoo `hr.employee`, `res.partner`, and `fleet.vehicle` synchronized through explicit, auditable contracts.

## Authoritative baseline

- Current active FleetOne export supplied on 14 Aug 2026.
- Every file whose basename begins with `0` is a user backup and is excluded.
- Functional blueprint: FleetWise Documentation Version 6, Employee Forms pages 35–40.
- Predecessors used directly: `fleetone_base`, `fleetone_security`, and `fleetone_vehicle`.
- Core247 is not a dependency or integration target.

## Driver-owned scope

The addon implements the FleetWise Employee Master responsibilities:
- stable Employee/Driver Code;
- driver and mechanic roles;
- default Repair Order billing rate for mechanics;
- employee number, hire / termination dates, emergency contact, and notes;
- operational lifecycle with controlled status transitions;
- unlimited structured notes;
- immutable lifecycle status history;
- Odoo HR Employee, Contact, and Unit integration;
- current Unit smart navigation;
- company isolation, audit trail, and backend authorization.

The FleetOne Unit continues to be `fleet.vehicle`; this addon never creates a second vehicle master.

## Ownership boundaries

The original Driver source mixed later FleetOne transaction domains into addon #7. They are accounted for, not silently deleted:

- driver licenses / certifications / medical / training → `fleetone_license_cert` (#8);
- driver document records → `fleetone_documents` (#10);
- assignment history / clash engine → `fleetone_assignment` (#26);
- non-RO/payroll time → `fleetone_payroll_time` (#28);
- traffic violations → `fleetone_violation` (#29);
- shared mail-thread helper → already owned by `fleetone_base`.

See `docs/FLEETONE_DRIVER_MASTER_MODEL_REGISTRY.md`.

## Enterprise UI

The Driver form has a real lifecycle statusbar and controlled action buttons. Smart buttons open current Units, HR Employee, Contact, Notes, lifecycle History, and Base audit logs. Notes and lifecycle history use embedded One2many lists with row-level **Open** buttons. Driver, Note, and History models have dedicated Odoo 19 list/form/search actions.

## Security

UI visibility is not a security boundary. Driver lifecycle, identity edits, archive/delete rules, immutable history, and company consistency are enforced in Python plus ACLs/record rules. Driver User is read-only on the Driver Master, Compliance Officer can maintain non-lifecycle profile information, and Driver Manager controls lifecycle/identity administration.

## Validation status

The package includes deterministic static validation and meaningful Odoo test sources. The package has **not** been installed or executed against the user's Windows Odoo runtime by ChatGPT. Fresh install, upgrade, view-registry, security-runtime, and business smoke acceptance remain separate runtime gates.



