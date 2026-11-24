/** @odoo-module **/

import { Component, onWillStart, useState } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

export class FleetOneEnterpriseDashboard extends Component {
    static template = "fleetone_dashboard.EnterpriseDashboard";

    setup() {
        this.orm = useService("orm");
        this.actionService = useService("action");
        this.notification = useService("notification");
        const params = this.props.action?.params || {};
        this.state = useState({
            loading: true,
            workspaces: [],
            workspaceId: params.workspace_id || false,
            period: params.period || "mtd",
            dateFrom: params.date_from || false,
            dateTo: params.date_to || false,
            payload: { tiles: [], alerts: {}, recent_runs: [], period: {}, workspace: {}, company: {}, permissions: {} },
            error: false,
        });
        onWillStart(async () => {
            await this.loadWorkspaces();
            await this.loadDashboard();
        });
    }

    async loadWorkspaces() {
        this.state.workspaces = await this.orm.call("fleetone.dashboard.workspace", "list_available_workspaces", []);
        if (!this.state.workspaceId && this.state.workspaces.length) {
            this.state.workspaceId = this.state.workspaces[0].id;
            this.state.period = this.state.workspaces[0].default_period || this.state.period;
        }
    }

    async loadDashboard() {
        if (!this.state.workspaceId) {
            this.state.loading = false;
            return;
        }
        this.state.loading = true;
        this.state.error = false;
        try {
            this.state.payload = await this.orm.call(
                "fleetone.dashboard.workspace",
                "get_dashboard_payload",
                [this.state.workspaceId],
                { period: this.state.period, date_from: this.state.dateFrom, date_to: this.state.dateTo }
            );
        } catch (error) {
            this.state.error = error.message || String(error);
            this.notification.add(this.state.error, { type: "danger" });
        } finally {
            this.state.loading = false;
        }
    }

    async onWorkspaceChange(ev) {
        this.state.workspaceId = Number(ev.target.value);
        await this.loadDashboard();
    }

    async onPeriodChange(ev) {
        this.state.period = ev.target.value;
        this.state.dateFrom = false;
        this.state.dateTo = false;
        await this.loadDashboard();
    }

    async refreshNow() {
        this.state.loading = true;
        try {
            await this.orm.call("fleetone.dashboard.workspace", "action_refresh_now", [[this.state.workspaceId]]);
            this.notification.add("FleetOne Dashboard refreshed.", { type: "success" });
            await this.loadDashboard();
        } catch (error) {
            this.notification.add(error.message || String(error), { type: "danger" });
            this.state.loading = false;
        }
    }

    async openTile(tile) {
        if (tile.action) {
            await this.actionService.doAction(tile.action);
        }
    }

    async openReportRun(run) {
        await this.actionService.doAction({
            type: "ir.actions.act_window",
            name: run.name,
            res_model: "fleetone.reporting.run",
            res_id: run.id,
            views: [[false, "form"]],
            target: "current",
        });
    }

    formatValue(tile) {
        const value = Number(tile.value || 0);
        if (tile.display_type === "monetary") {
            return new Intl.NumberFormat(undefined, { maximumFractionDigits: 0 }).format(value);
        }
        if (tile.display_type === "percentage") {
            return `${value.toFixed(1)}%`;
        }
        if (tile.display_type === "decimal") {
            return value.toLocaleString(undefined, { maximumFractionDigits: 2 });
        }
        return Math.round(value).toLocaleString();
    }

    sparkbarStyle(point) {
        // Keep numeric conversion in JavaScript: Owl resolves Number in XML as ctx.Number.
        const numeric = Number(point?.value || 0);
        const value = Number.isFinite(numeric) ? numeric : 0;
        const height = Math.max(4, Math.min(30, Math.abs(value) % 30 + 4));
        return `height:${height}px`;
    }

    tileClass(tile) {
        return `o_fleetone_kpi_card o_fleetone_kpi_${tile.status || "neutral"}`;
    }
}

registry.category("actions").add("fleetone_dashboard.enterprise_dashboard", FleetOneEnterpriseDashboard);

