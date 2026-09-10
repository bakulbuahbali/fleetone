# -*- coding: utf-8 -*-
"""Phase 7 / Phase 25 single business-payload atomic boundary."""
from odoo import api, fields, models
from .demo_internal import internal_context

class FleetOneDemoOperationRuntime(models.AbstractModel):
    _name = "fleetone.demo.operation.runtime"
    _description = "FleetOne Demo Atomic Operation Runtime"

    @api.model
    def run_atomic_payload(self, dataset, operation_type, payload_callable, final_state):
        dataset.ensure_one()
        revision = dataset.operation_revision + 1
        operation_ctx = dict(internal_context(), _fleetone_demo_operation_internal=True)
        dataset.with_context(**operation_ctx).write({
            "operation_revision": revision,
            "current_operation_type": operation_type,
            "operation_started_at": fields.Datetime.now(),
            "failure_step": False,
            "failure_message": False,
            "state": "generating" if operation_type == "generate" else dataset.state,
            "generation_started_at": fields.Datetime.now() if operation_type == "generate" else dataset.generation_started_at,
        })
        Log = self.env["fleetone.demo.generation.log"].with_context(**internal_context())
        Log.create({
            "dataset_id": dataset.id,
            "operation_revision": revision,
            "operation_type": operation_type,
            "step": "DOMAIN_PAYLOAD",
            "result": "started",
            "message": "Accepted operation revision entered the single DOMAIN_PAYLOAD savepoint.",
        })
        runtime_ctx = dict(internal_context(), _fleetone_demo_operation_revision=revision)
        try:
            with self.env.cr.savepoint():
                runtime_env = self.with_context(**runtime_ctx).env
                runtime_log = Log.with_context(**runtime_ctx)
                result = payload_callable(runtime_env, runtime_log)
        except Exception as exc:
            dataset.with_context(**operation_ctx).write({
                "state": "failed",
                "failure_step": "DOMAIN_PAYLOAD",
                "failure_message": str(exc),
                "generation_finished_at": fields.Datetime.now(),
            })
            Log.create({
                "dataset_id": dataset.id,
                "operation_revision": revision,
                "operation_type": operation_type,
                "step": "DOMAIN_PAYLOAD",
                "result": "fail",
                "message": str(exc),
            })
            raise
        dataset.with_context(**operation_ctx).write({
            "state": final_state,
            "generation_finished_at": fields.Datetime.now(),
            "generated_by_id": self.env.user.id,
            "failure_step": False,
            "failure_message": False,
        })
        Log.create({
            "dataset_id": dataset.id,
            "operation_revision": revision,
            "operation_type": operation_type,
            "step": "DOMAIN_PAYLOAD",
            "result": "pass",
            "message": "Business payload and registry evidence completed inside the accepted operation revision.",
        })
        return result if result is not None else {"ok": True}







