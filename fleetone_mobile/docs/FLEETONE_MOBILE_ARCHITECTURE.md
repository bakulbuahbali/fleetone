
# FleetOne Mobile — Architecture

FleetOne Mobile #39 is an edge/access layer, not a second business engine. Device, Session,
Sync, Inbox, Media and GPS are Mobile-owned evidence. Assignment, Trip, Workshop, Meter,
Fuel and Alerts remain predecessor-owned.

The HTTP boundary authenticates a trusted Device Session, then owner operations run through
an Environment bound to the paired `res.users` and Session company. Mobile-owned evidence
may use bounded `sudo()` only after identity is authenticated; predecessor operations never
use Mobile sudo. This is the central anti-bypass rule.

PWA assets provide an installable authenticated shell, pairing, workspace and inbox. The
Service Worker caches only GET shell/static resources; mutation endpoints are never cached.
Raw bearer/refresh tokens are held by the browser session, while Odoo persists only hashes.

