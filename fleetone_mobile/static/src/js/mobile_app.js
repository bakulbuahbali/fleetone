
/** FleetOne Mobile PWA shell. Authorization stays in Odoo backend methods. */

const API = Object.freeze({
    pair: "/fleetone/mobile/pair",
    refresh: "/fleetone/mobile/refresh",
    bootstrap: "/fleetone/mobile/bootstrap",
    inbox: "/fleetone/mobile/inbox",
    inboxRead: "/fleetone/mobile/inbox/read",
    sync: "/fleetone/mobile/sync",
});

const state = {
    accessToken: sessionStorage.getItem("fleetone_mobile_access_token") || "",
    refreshToken: sessionStorage.getItem("fleetone_mobile_refresh_token") || "",
    sessionId: Number(sessionStorage.getItem("fleetone_mobile_session_id") || 0),
};

function deviceUuid() {
    let value = localStorage.getItem("fleetone_mobile_device_uuid");
    if (!value) {
        value = (crypto.randomUUID && crypto.randomUUID()) || `${Date.now()}-${Math.random().toString(16).slice(2)}`;
        localStorage.setItem("fleetone_mobile_device_uuid", value);
    }
    return value;
}

function setStatus(text, kind = "secondary") {
    const target = document.querySelector("#fo-mobile-status");
    if (!target) return;
    target.className = `alert alert-${kind}`;
    target.textContent = text;
}

async function jsonFetch(url, options = {}) {
    const headers = new Headers(options.headers || {});
    headers.set("Accept", "application/json");
    if (options.body) headers.set("Content-Type", "application/json");
    if (state.accessToken) headers.set("Authorization", `Bearer ${state.accessToken}`);
    const response = await fetch(url, {...options, headers});
    const payload = await response.json();
    if (!response.ok || payload.ok === false) {
        throw new Error(payload.error || `HTTP ${response.status}`);
    }
    return payload;
}

function saveTokens(payload) {
    state.accessToken = payload.access_token || "";
    state.refreshToken = payload.refresh_token || "";
    state.sessionId = Number(payload.session_id || 0);
    sessionStorage.setItem("fleetone_mobile_access_token", state.accessToken);
    sessionStorage.setItem("fleetone_mobile_refresh_token", state.refreshToken);
    sessionStorage.setItem("fleetone_mobile_session_id", String(state.sessionId));
}

function clearTokens() {
    state.accessToken = "";
    state.refreshToken = "";
    state.sessionId = 0;
    sessionStorage.removeItem("fleetone_mobile_access_token");
    sessionStorage.removeItem("fleetone_mobile_refresh_token");
    sessionStorage.removeItem("fleetone_mobile_session_id");
}

async function pairDevice(code) {
    const payload = await jsonFetch(API.pair, {
        method: "POST",
        headers: {"X-FleetOne-Mobile": "pairing"},
        body: JSON.stringify({pairing_code: code, device_uuid: deviceUuid()}),
    });
    saveTokens(payload);
    return payload;
}

async function refreshSession() {
    if (!state.sessionId || !state.refreshToken) throw new Error("No refreshable Mobile Session is available.");
    const payload = await jsonFetch(API.refresh, {
        method: "POST",
        body: JSON.stringify({session_id: state.sessionId, refresh_token: state.refreshToken}),
    });
    saveTokens(payload);
    return payload;
}

function renderCards(containerId, records, emptyText) {
    const target = document.querySelector(containerId);
    if (!target) return;
    target.replaceChildren();
    if (!records.length) {
        const item = document.createElement("div");
        item.className = "text-muted small";
        item.textContent = emptyText;
        target.append(item);
        return;
    }
    for (const record of records) {
        const card = document.createElement("div");
        card.className = "fo-mobile-card border rounded p-2 mb-2";
        const title = document.createElement("strong");
        title.textContent = record.title || record.name || `#${record.id}`;
        const meta = document.createElement("div");
        meta.className = "text-muted small";
        meta.textContent = [record.state, record.severity].filter(Boolean).join(" · ");
        card.append(title, meta);
        target.append(card);
    }
}

async function loadWorkspace() {
    try {
        const payload = await jsonFetch(API.bootstrap, {method: "GET"});
        document.querySelector("#fo-mobile-identity").textContent = `${payload.user.name} · ${payload.company.name}`;
        renderCards("#fo-mobile-assignments", payload.assignments || [], "No authorized active Assignment.");
        renderCards("#fo-mobile-trips", payload.trips || [], "No authorized active Trip.");
        renderCards("#fo-mobile-workshop", payload.workshop || [], "No authorized Workshop Assignment.");
        renderCards("#fo-mobile-alerts", payload.alerts || [], "No authorized open Alert.");
        setStatus("Trusted Mobile Session is active.", "success");
    } catch (error) {
        setStatus(error.message, "warning");
        throw error;
    }
}

async function loadInbox() {
    const payload = await jsonFetch(API.inbox, {method: "GET"});
    renderCards("#fo-mobile-inbox", payload.messages || [], "No Mobile Inbox messages.");
}

function bindEvents() {
    const form = document.querySelector("#fo-mobile-pair-form");
    form?.addEventListener("submit", async (event) => {
        event.preventDefault();
        const code = document.querySelector("#fo-mobile-pair-code").value.trim();
        try {
            setStatus("Pairing trusted Device…", "info");
            await pairDevice(code);
            document.querySelector("#fo-mobile-pair-code").value = "";
            await loadWorkspace();
            await loadInbox();
        } catch (error) {
            setStatus(error.message, "danger");
        }
    });

    document.querySelector("#fo-mobile-refresh")?.addEventListener("click", async () => {
        try {
            if (!state.accessToken) await refreshSession();
            await loadWorkspace();
            await loadInbox();
        } catch (error) {
            setStatus(error.message, "danger");
        }
    });

    document.querySelector("#fo-mobile-forget")?.addEventListener("click", () => {
        clearTokens();
        setStatus("Browser token copy cleared. Re-pair to create a new Mobile Session.", "secondary");
    });
}

async function boot() {
    bindEvents();
    if ("serviceWorker" in navigator) {
        navigator.serviceWorker.register("/fleetone/mobile/sw.js", {scope: "/fleetone/mobile/"}).catch(() => {});
    }
    if (state.accessToken) {
        try {
            await loadWorkspace();
            await loadInbox();
            return;
        } catch (_error) {
            try {
                await refreshSession();
                await loadWorkspace();
                await loadInbox();
                return;
            } catch (_refreshError) {
                clearTokens();
            }
        }
    }
    setStatus("Enter the one-time pairing code issued by FleetOne Mobile Manager.", "info");
}

document.addEventListener("DOMContentLoaded", boot);

