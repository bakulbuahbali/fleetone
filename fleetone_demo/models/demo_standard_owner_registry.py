# -*- coding: utf-8 -*-
from odoo import api, models

class FleetOneDemoStandardOwnerRegistry(models.AbstractModel):
    _name = "fleetone.demo.standard.owner.registry"
    _description = "FleetOne Demo Standard Owner Registry Bindings"

    @api.model
    def register_purchase_tree(self, dataset, purchase, logical_key, generation_step):
        registry = self.env["fleetone.demo.registry.service"]
        root = registry.register_exact(
            dataset=dataset, model_key="standard.purchase.order", record=purchase,
            logical_demo_key=logical_key, generation_step=generation_step,
            ownership_type="created_owned", delete_strategy="OWNER_ACTION_THEN_RESETTABLE",
            delete_priority=9350,
        )
        for index, line in enumerate(purchase.order_line, start=1):
            registry.register_exact(
                dataset=dataset, model_key="standard.purchase.order.line", record=line,
                logical_demo_key=f"{logical_key}/LINE/{index:02d}", generation_step=generation_step,
                ownership_type="side_effect_owned", delete_strategy="CASCADE_RESETTABLE",
                delete_priority=9355, parent_logical_key=logical_key,
                provenance_record=purchase,
            )
        return root







