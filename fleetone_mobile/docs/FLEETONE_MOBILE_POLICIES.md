
# FleetOne Mobile — Operational Policies

1. Device pairing requires Mobile User membership, an assigned active Device record, one-time
   code, stable Device UUID, same-origin AJAX request and expiration window.
2. Revoked Devices cannot be re-paired; create a new Device record to retain audit history.
3. Refresh token rotation does not extend the Session's absolute refresh expiry.
4. Offline operations are idempotent per Device and have bounded retries; deterministic
   authorization/business errors become Dead Letter immediately.
5. Supervisors may reprocess Mobile evidence, but the business operation still executes as
   the original paired User.
6. GPS is Mobile evidence only; it does not rewrite Tracker location/history ownership.
7. Media attachment to a predecessor source requires that User's normal write access.
8. Mobile Fuel creates Draft evidence only; validation/posting remains Fuel owner workflow.

