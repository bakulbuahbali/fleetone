

# -*- coding: utf-8 -*-
"""Stable ownership registry with exact post-reset rebind semantics."""
from odoo import api, models, _
from odoo.exceptions import ValidationError
from .demo_internal import internal_context

_REBIND_TOKEN = object()
_REBINDABLE_STATES = {"reset_deleted", "cascade_deleted"}

class FleetOneDemoRegistryService(models.AbstractModel):
    _name = "fleetone.demo.registry.service"
    _description = "FleetOne Demo Explicit Ownership Registry Service"

    @api.model
    def _company_id(self, record):
        company = record.company_id if "company_id" in record._fields else False
        return company.id if company else False

    @api.model
    def register_exact(self, *, dataset, model_key, record, logical_demo_key,
                       generation_step, ownership_type, delete_strategy,
                       delete_priority=0, parent_logical_key=None,
                       provenance_record=None):
        dataset.ensure_one(); record.ensure_one()
        if not self.env.context.get("_fleetone_demo_operation_revision"):
            raise ValidationError(
                _("Ownership registration requires an active Demo operation revision.")
            )
        adapter = self.env["fleetone.demo.reset.adapter.registry"].get_fixed_adapter(model_key)
        if ownership_type not in ("reference_only", "retained_immutable") and not adapter:
            raise ValidationError(
                _("Owned Demo model key has no fixed reset identity binding: %s") % model_key
            )
        if adapter and adapter["model_name"] != record._name:
            raise ValidationError(
                _("Registry model key does not match exact record model: %s") % model_key
            )
        Registry = self.env["fleetone.demo.record"]
        slot = Registry.search([
            ("dataset_id", "=", dataset.id),
            ("logical_demo_key", "=", logical_demo_key),
        ], limit=1)
        values = {
            "company_id": self._company_id(record),
            "model_key": model_key,
            "model_name": record._name,
            "record_id": record.id,
            "logical_demo_key": logical_demo_key,
            "generation_step": generation_step,
            "ownership_type": ownership_type,
            "delete_strategy": delete_strategy,
            "delete_priority": int(delete_priority or 0),
            "display_label": record.display_name,
            "parent_logical_key": parent_logical_key or False,
            "provenance_model_key": provenance_record._name if provenance_record else False,
            "provenance_record_id": provenance_record.id if provenance_record else False,
            "registry_state": "active",
            "reset_result": False,
            "reset_note": False,
        }
        if not slot:
            values.update({"dataset_id": dataset.id, "binding_revision": 1})
            return Registry.with_context(**internal_context()).create(values)
        if slot.ownership_type in ("reference_only", "retained_immutable") or ownership_type in ("reference_only", "retained_immutable"):
            if slot.ownership_type != ownership_type:
                raise ValidationError(_("Reference-only registry slots can never be rebound as owned payload."))
            if slot.model_name != record._name or slot.record_id != record.id or slot.model_key != model_key:
                raise ValidationError(_("Reference-only logical key drift detected: %s") % logical_demo_key)
            return slot
        if slot.registry_state == "active":
            if slot.model_name == record._name and slot.record_id == record.id and slot.model_key == model_key:
                return slot
            raise ValidationError(_("Active Demo logical key cannot be rebound: %s") % logical_demo_key)
        if slot.registry_state not in _REBINDABLE_STATES:
            raise ValidationError(_("Demo logical key is not in a rebindable terminal state: %s") % logical_demo_key)
        if self.env["fleetone.demo.reset.adapter.registry"]._fleetone_demo_phase25_rebind_probe(slot):
            raise ValidationError(_("Old target still exists; exact Demo logical-key rebind is refused: %s") % logical_demo_key)
        values["binding_revision"] = slot.binding_revision + 1
        slot.with_context(**internal_context(), _fleetone_demo_rebind_internal=True,
                          _fleetone_demo_rebind_token=_REBIND_TOKEN).write(values)
        return slot

    @api.model
    def register_created(self, dataset, record, logical_key, generation_step,
                         delete_strategy, parent_logical_key=False, model_key=None,
                         delete_priority=0):
        return self.register_exact(
            dataset=dataset, model_key=model_key or record._name, record=record,
            logical_demo_key=logical_key, generation_step=generation_step,
            ownership_type="created_owned", delete_strategy=delete_strategy,
            delete_priority=delete_priority, parent_logical_key=parent_logical_key,
        )

    @api.model
    def register_side_effect(self, dataset, record, logical_key, generation_step,
                             delete_strategy, provenance_record,
                             parent_logical_key=False, model_key=None,
                             delete_priority=0):
        return self.register_exact(
            dataset=dataset, model_key=model_key or record._name, record=record,
            logical_demo_key=logical_key, generation_step=generation_step,
            ownership_type="side_effect_owned", delete_strategy=delete_strategy,
            delete_priority=delete_priority, parent_logical_key=parent_logical_key,
            provenance_record=provenance_record,
        )

    @api.model
    def register_reference(self, dataset, record, logical_key, generation_step,
                           model_key=None):
        return self.register_exact(
            dataset=dataset, model_key=model_key or record._name, record=record,
            logical_demo_key=logical_key, generation_step=generation_step,
            ownership_type="reference_only", delete_strategy="REFERENCE_ONLY",
            delete_priority=0,
        )


