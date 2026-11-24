# Release 19.0.2.1.0 (13 Oktober 2026)

Lihat `README_BATCH_ID.md` pada root paket untuk perubahan dan prosedur terbaru. Source/static validation dan 11 isolated logic tests telah dijalankan; runtime Odoo/PostgreSQL dan PDF belum dijalankan. Dokumentasi berikut dipertahankan dari source asal.

# FleetOne Vendor — Odoo 19 Community

`fleetone_vendor` is FleetOne addon **#3**, installed after `fleetone_base` and
`fleetone_security`.  It is the standalone vendor-domain layer for FleetOne:
vendor directory/profile, FleetWise-style Price Level, Terms, Tax references,
vendor contracts/SLA, ZIP/postal service coverage, service ratings, and
append-oriented vendor history.

## Authoritative baseline and preservation

The corrected addon was rebuilt from the **original active FleetOne Vendor
source** contained in the supplied FleetOne composite.  Any file whose basename
starts with character `0` is a backup and is excluded from both the
implementation baseline and final package.

The source-preservation baseline contains:

- 45 active files
- 12 original model identities
- 242 original declared fields
- 100 original declared methods
- 96 original XML IDs
- 9 original ACL IDs

The corrected source preserves all of those structural contracts and adds
focused enterprise hardening without introducing a later-FleetOne dependency.

## Business scope

### Vendor Directory
`fleetone.vendor` keeps `res.partner` as the authoritative company/contact
identity while FleetOne owns vendor-specific code, capabilities, commercial
defaults, coverage, compliance, contract, rating, history, and integration
metadata.

The Vendor form includes a real compliance lifecycle
**Unknown → Pending Review → Approved / Blocked**, manager-only governance
actions, smart buttons for Purchase Orders, Receipts, Contracts, Coverage,
Service Ratings, History, and Contacts, plus a business button for
**Locate Vendors by ZIP**.

### FleetWise commercial references
- **Vendor Price Level** — labor rate, parts markup, effective dates, tax flag.
- **Vendor Terms** — due days, grace, early-payment discount, late fee, optional
  bridge to `account.payment.term`.
- **Vendor Tax Code** — separate parts/labor tax-rate reference with optional
  bridges to FleetOne Base Tax Code, Odoo purchase tax, and fiscal position.

These references remain FleetOne business masters; Odoo accounting models
remain the transaction/accounting authority when linked.

### Contract / SLA
Vendor contracts have a real lifecycle
**Draft → Active / Suspended / Expired / Terminated**, commercial terms, SLA
targets, KPI target, covered units, pricing snapshot, document smart button,
and editable contract lines.  Contract lines include a useful One2many
**Duplicate Line** action.

### Vendor service rating
Service ratings use a real
**Draft → Submitted → Approved / Rejected** workflow with weighted criteria,
operational evidence, generic source hooks, and optional creation of the
original compact vendor-rating record.

### ZIP / Postal locator
The locator implements the FleetWise Vendor History idea of finding vendors by
all or part of a ZIP/postal code.  It supports direct vendor ZIP, detailed
single/range coverage records, capability filters, and a One2many result list
with an **Open Vendor** row action.

### Vendor History
Vendor History keeps generic `source_model` / `source_res_id` hooks so later
Purchase, Receipt, Bill, Inventory, Repair, and other owners can append
timeline evidence without creating hard dependencies from Vendor to those
later FleetOne addons.  Confirmed history is protected as append-oriented audit
evidence.

## Odoo 19 hardening

- All legacy `_sql_constraints` were replaced with `models.Constraint`.
- Odoo 19 `<list>` view syntax is used.
- All independently browsed Vendor models have real search views.
- Generic `base.group_user` full CRUD was removed from Vendor ACLs.
- ACLs, multi-company record rules, and backend method authorization are the
  security boundary.
- Cron method contracts declared by the original source now have real,
  non-destructive model entry points.
- `fleetone.integration.mixin` is actually attached to the Vendor model and its
  public write helpers require FleetOne Manager or an explicit controlled
  internal context.
- The original duplicate `fleetone.vendor.zip.coverage` Python declaration was
  consolidated into one real model plus a compatibility extension, with no
  field/method loss.
- Seeded Net 7/14/30/45/60 and early-payment terms now contain matching
  due-day/discount semantics.

## Dependencies

Direct FleetOne dependencies are only:

1. `fleetone_base`
2. `fleetone_security`

There is no Core247 dependency and no dependency on FleetOne addon #4 or later.

## Validation status

The package contains deterministic source validation and 20 prepared Odoo
transaction-test methods.  ChatGPT has source/static validated the package, but
has **not** executed it against the user's Windows Odoo database.  Fresh
install, upgrade, security/runtime, and production readiness remain a separate
acceptance stage.

See `CODEX_REPORT.md`, `SECURITY.md`, and
`docs/FLEETONE_VENDOR_ENTERPRISE_DEVELOPMENT_GUARDRAIL.md`.

