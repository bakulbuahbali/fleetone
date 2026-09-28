# FleetOne Tracker Security

## Roles

- **Tracker Viewer** — read-only operational visibility.
- **Tracker User** — read access plus controlled Transfer Unit workflow and permitted history calculations.
- **Tracker Manager** — configuration, GPS device/assignment management, and controlled lifecycle operations.
- **Tracker Auditor** — read-only evidence visibility with FleetOne audit role implication.
- **Tracker Administrator** — manager rights plus the narrowly permitted administrative deletions.

Every persistent Tracker model has an allowed-company record rule. Manager/Admin groups imply
the User role and Auditor implies Viewer, so the company scope remains applicable through the
role hierarchy.

## Backend hardening

UI readonly/invisible rules are not treated as security. In particular:

- Tracker Master cannot be created or deleted manually.
- current location snapshots are writable only by private server-side transfer primitives;
- Tracker Master status is writable only by lifecycle actions;
- client-supplied context flags do not bypass lifecycle guards because protected writes also
  require a superuser environment reached only from private server-side helpers;
- direct Tracker History creation is rejected, including forged-context requests;
- GPS device state/status/removal fields are controlled by lifecycle primitives;
- GPS assignment link/dates are controlled by install/remove workflows;
- GPS device event history is append-only and immutable;
- standard Fleet users cannot explicitly modify Tracker-owned vehicle control fields without
  Tracker Manager/Administrator authority.

Narrow `sudo()` calls are used only inside private workflow primitives to create immutable
history or synchronize derived Tracker state. The initiating user's identity is snapshotted
before elevation where evidence requires it.

