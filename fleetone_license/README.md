# Release 19.0.2.2.0 — Batch03 (13 Oktober 2026)

Lihat README_BATCH03_ID.md pada root paket untuk perubahan dan upgrade terbaru. Source/static validation serta 32 isolated source-logic tests telah dijalankan. Runtime Odoo/PostgreSQL/Windows dan cetak PDF belum dijalankan. Dokumentasi source sebelumnya dipertahankan di bawah.

# FleetOne Vehicle License & Permit — Odoo 19 Community

`fleetone_license` is addon #9 in the standalone FleetOne development order. It
implements the FleetWise-style **Unit License & Permit** domain on the canonical
Odoo Unit master `fleet.vehicle`.

## Functional ownership

This addon owns:

- the combined Unit License / Permit register (`fleetone.unit.license`);
- specialized Vehicle License / Registration (`fleetone.vehicle.license`);
- specialized Unit Permit (`fleetone.permit`);
- Permit Type (`fleetone.permit.type`);
- Unit regulatory compliance summaries on `fleet.vehicle`;
- renewal workflow, expiry reminders, evidence navigation and configuration;
- a read-only compatibility index for the old `fleetone.employee.license`
  identity, backed by the canonical employee/driver evidence owned by addon #8.

`fleetone.license.type` is **not recreated here**. Addon #8
`fleetone_license_cert` became its early canonical owner because Driver License
needed the same shared master first. Addon #9 depends on #8 and extends that
same model.

## FleetWise parity

FleetWise V6 Unit License & Permit allows an unlimited number of licenses and
permits per Unit, surfaces expiring documents in reminders, and locks Unit ID
and License Type after the record is established. FleetOne preserves that
business intent with Odoo 19 workflow, audit-friendly records, search/list
views, multi-company rules and controlled renewal.

## Key architectural decision

`fleetone.unit.license` is the one combined Unit-document master. Specialized
Vehicle License and Permit models use delegated inheritance (`_inherits`) so
they share the same Unit-document row instead of duplicating lifecycle data.
This preserves the original #9 Unit License identity and the explicit #8
handoff identities at the same time.

The old `fleetone.employee.license` overlaps addon #8. It therefore remains
available only as a read-only compatibility register over Driver License,
Certification, Medical and Training evidence. It is not a second employee
compliance engine.

## Dependencies

Direct FleetOne dependencies are limited to completed predecessors:
`fleetone_base`, `fleetone_security`, `fleetone_vehicle`, and
`fleetone_license_cert`.

There is no Core247 dependency and no dependency on addon #10 or any later
FleetOne addon.

## Source validation

Run from the addon root:

```bash
python3 scripts/validate_manifest.py
```

Static PASS means only that the source package passed deterministic source
gates. Real Windows Odoo 19 install/upgrade/test status remains separate.

