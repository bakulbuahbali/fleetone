

# -*- coding: utf-8 -*-
"""Deterministic Demo-only display identity for Component lifecycle events.

The Component owner creates immutable Receive/Install events through its own
lifecycle API.  On older databases the owner sequence can be absent or unusable,
causing both events to fall back to ``New`` while the owner model requires
UNIQUE(company_id, name).  This extension does not bypass the owner lifecycle;
it only supplies a deterministic Demo display reference before owner ``create``
normalization when the bounded Demo context explicitly opts in.
"""

from odoo import api, models, _
from odoo.exceptions import ValidationError


_DEMO_COMPONENT_EVENT_IDENTITY_CTX = "_fleetone_demo_component_event_identity"


class FleetOneComponentEventDemoIdentity(models.Model):
    _inherit = "fleetone.component.event"

    @api.model_create_multi
    def create(self, vals_list):
        if not self.env.context.get(_DEMO_COMPONENT_EVENT_IDENTITY_CTX):
            return super().create(vals_list)

        prepared = []
        Registry = self.env["fleetone.component.registry"]
        for source_vals in vals_list:
            vals = dict(source_vals or {})
            current_name = vals.get("name")
            if current_name in (False, None, "New", _("New")):
                registry_id = vals.get("registry_id")
                event_type = vals.get("event_type")
                registry = Registry.browse(registry_id).exists() if registry_id else Registry.browse()
                if not registry or not registry.serial_no or not event_type:
                    raise ValidationError(_(
                        "Demo Component lifecycle event identity requires registry serial and event type."
                    ))
                if not str(registry.serial_no).startswith("DEMO-"):
                    raise ValidationError(_(
                        "Demo Component lifecycle identity context may only be used for deterministic DEMO-* components."
                    ))
                company_id = vals.get("company_id") or registry.company_id.id
                if registry.company_id and company_id != registry.company_id.id:
                    raise ValidationError(_(
                        "Demo Component lifecycle event company must match the Component Registry company."
                    ))
                vals["name"] = "DEMO-CME-%s-%s" % (
                    registry.serial_no,
                    str(event_type).upper(),
                )
            prepared.append(vals)
        return super().create(prepared)


