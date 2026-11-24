/** @odoo-module **/

import { _t } from "@web/core/l10n/translation";
import { registry } from "@web/core/registry";


function normalizeWindowAction(rawAction) {
    if (!rawAction || rawAction.type !== "ir.actions.act_window") {
        return rawAction;
    }
    if (Array.isArray(rawAction.views) && rawAction.views.length) {
        return rawAction;
    }
    const modes = String(rawAction.view_mode || "form")
        .split(",")
        .map((mode) => mode.trim())
        .filter(Boolean);
    return {
        ...rawAction,
        views: (modes.length ? modes : ["form"]).map((mode) => [false, mode]),
    };
}

function errorMessage(error) {
    return error?.data?.message || error?.message || _t("The AlertOne action could not be completed.");
}

export const alertOnePopupService = {
    dependencies: ["bus_service", "notification", "action", "orm"],

    start(env, { bus_service, notification, action, orm }) {
        bus_service.subscribe("alertone_popup", (payload = {}) => {
            const alertId = Number(payload.alert_id || 0);
            const permissions = payload.actions || {};
            let closePopup = () => {};

            const showError = (error) => {
                notification.add(errorMessage(error), {
                    title: _t("AlertOne"),
                    type: "danger",
                    sticky: true,
                });
            };

            const buttons = [];

            if (alertId && permissions.open) {
                buttons.push({
                    name: _t("Open Alert"),
                    icon: "fa-external-link",
                    primary: true,
                    onClick: async () => {
                        try {
                            closePopup();
                            await action.doAction({
                                type: "ir.actions.act_window",
                                name: payload.reference || _t("AlertOne Alert"),
                                res_model: "alertone.alert",
                                res_id: alertId,
                                view_mode: "form",
                                views: [[false, "form"]],
                                target: "current",
                            });
                        } catch (error) {
                            showError(error);
                        }
                    },
                });
            }

            if (alertId && permissions.acknowledge) {
                buttons.push({
                    name: _t("Acknowledge"),
                    icon: "fa-check",
                    onClick: async () => {
                        try {
                            await orm.call("alertone.alert", "action_acknowledge", [[alertId]]);
                            closePopup();
                            notification.add(_t("Alert acknowledged."), {
                                title: payload.reference || _t("AlertOne"),
                                type: "success",
                            });
                        } catch (error) {
                            showError(error);
                        }
                    },
                });
            }

            if (alertId && permissions.snooze) {
                buttons.push({
                    name: _t("Snooze"),
                    icon: "fa-clock-o",
                    onClick: async () => {
                        try {
                            const wizardAction = await orm.call(
                                "alertone.alert",
                                "action_open_snooze_wizard",
                                [[alertId]]
                            );
                            closePopup();
                            if (wizardAction) {
                                await action.doAction(normalizeWindowAction(wizardAction));
                            }
                        } catch (error) {
                            showError(error);
                        }
                    },
                });
            }

            if (alertId && permissions.dismiss) {
                buttons.push({
                    name: _t("Dismiss"),
                    icon: "fa-ban",
                    onClick: async () => {
                        try {
                            const wizardAction = await orm.call(
                                "alertone.alert",
                                "action_open_dismiss_wizard",
                                [[alertId]]
                            );
                            closePopup();
                            if (wizardAction) {
                                await action.doAction(normalizeWindowAction(wizardAction));
                            }
                        } catch (error) {
                            showError(error);
                        }
                    },
                });
            }

            if (permissions.close !== false) {
                buttons.push({
                    name: _t("Close"),
                    icon: "fa-times",
                    onClick: () => closePopup(),
                });
            }

            closePopup = notification.add(payload.message || _t("AlertOne notification"), {
                title: payload.title || _t("AlertOne"),
                type: payload.type || "info",
                // AlertOne popups are actionable. Never auto-close them while the
                // user is deciding between Acknowledge/Snooze/Dismiss/Close.
                // Backend also sends sticky=true; this frontend guard prevents a
                // malformed or older payload from re-enabling auto-close.
                sticky: true,
                className: "o_alertone_interactive_popup",
                buttons,
            });
        });

        bus_service.start();
    },
};

registry.category("services").add("alertone.interactive_popup", alertOnePopupService);
