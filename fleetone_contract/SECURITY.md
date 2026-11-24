
# FleetOne Contract Security

UI visibility is never authorization. ACLs, multi-company record rules and
backend workflow methods are authoritative.

- **Contract Viewer** — read contract portfolio, scope, Unit coverage and audit evidence.
- **Contract User** — create/update governed Draft/operational details.
- **Contract Auditor** — read evidence with no lifecycle authority.
- **Contract Manager** — activate, hold/resume, expire, renew, close/cancel,
  manage setup and Unit coverage.
- **Contract Administrator** — Contract Manager plus FleetOne Administrator.

`state`, stage, generated Contract Code, activation/closure evidence and renewal
provenance cannot be forged by ordinary RPC/import. `fleetone.contract.event`
is append-only through a module-private non-serializable capability token and
cannot be edited or deleted.

