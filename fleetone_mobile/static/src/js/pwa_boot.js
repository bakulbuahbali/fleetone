
/** @odoo-module **/

/**
 * Tiny frontend helper: expose FleetOne Mobile API endpoints to a later PWA shell.
 * Business workflow remains in the owner-safe backend; no client-side authorization.
 */
export const fleetOneMobileApi = Object.freeze({
    pair: "/fleetone/mobile/pair",
    refresh: "/fleetone/mobile/refresh",
    bootstrap: "/fleetone/mobile/bootstrap",
    sync: "/fleetone/mobile/sync",
    inbox: "/fleetone/mobile/inbox",
    inboxRead: "/fleetone/mobile/inbox/read",
    gps: "/fleetone/mobile/gps",
    media: "/fleetone/mobile/media",
});

