


# FleetOne Fuel Security

Roles: Fuel Viewer, Fuel User, Fuel Auditor, Fuel Integration Operator, Fuel Manager and Fuel Administrator.

UI visibility is not the security boundary. Backend model methods protect ticket lifecycle/state evidence, stock links, Tank Receipt evidence, Pump Import evidence and Recovery evidence. Process-local Python capability objects are used for controlled internal owner workflows and cannot be serialized by RPC clients.

Fuel User necessarily implies Inventory User and Meter User because posting calls predecessor-owned stock/meter services. Fuel Manager also receives the required Inventory Manager rights for Update Tank configuration/cost operations. Fuel Integration Operator may run Pump Interface import but the import only creates Draft tickets.

Allowed-company record rules are defined for all Fuel-owned persistent models. Posted/Voided ticket evidence, import lines/batches and recovery runs cannot be rewritten merely by manipulating view attributes or RPC context values.
