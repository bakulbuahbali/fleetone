# QueryOne — Registered Bridge Handler API

## Purpose

Use a registered handler when an application-specific demo scenario needs business logic that should stay outside QueryOne core. The bridge addon owns the model, method, stable-key rules, and business-specific ORM workflow.

QueryOne only owns orchestration, limits, audit and provenance validation.

## Registry Extension

Example in a bridge addon such as `fleetone_demo`:

```python
from odoo import models


class QueryOneHandlerRegistry(models.AbstractModel):
    _inherit = "queryone.handler.registry"

    def _get_handlers(self):
        handlers = super()._get_handlers()
        handlers.update({
            "fleetone.demo.driver": {
                "model": "fleetone.demo.builder",
                "method": "_queryone_handler_create_demo_driver",
                "risk_level": "medium",
                "reset_safe": True,
            },
        })
        return handlers
```

The database stores only the handler code (`fleetone.demo.driver`). It does not store an arbitrary Python model/method pair.

## Handler Method Contract

```python
from odoo import _, models


class FleetOneDemoBuilder(models.AbstractModel):
    _name = "fleetone.demo.builder"
    _description = "FleetOne QueryOne Demo Builder"

    def _queryone_handler_create_demo_driver(self, *, parameters, preview, max_rows):
        external_key = "FLEET-DEMO-DRIVER-001"
        existing = self.env["fleet.driver"].search(
            [("demo_external_key", "=", external_key)],
            limit=1,
        )

        if preview:
            return {
                "row_count": 1 if existing else 0,
                "rows": [[existing.id, existing.name]] if existing else [],
                "columns": [
                    {"name": "id", "type_code": "integer"},
                    {"name": "name", "type_code": "char"},
                ],
                "message": _("Preview completed."),
            }

        if existing:
            return {
                "affected_rows": 0,
                "message": _("Existing demo driver reused."),
                "provenance": [{
                    "model_name": "fleet.driver",
                    "res_id": existing.id,
                    "external_key": external_key,
                    "ownership_type": "reused",
                }],
            }

        driver = self.env["fleet.driver"].create({
            "name": "Budi Santoso",
            "demo_external_key": external_key,
        })
        return {
            "affected_rows": 1,
            "message": _("Demo driver created."),
            "provenance": [{
                "model_name": "fleet.driver",
                "res_id": driver.id,
                "external_key": external_key,
                "ownership_type": "created",
            }],
        }
```

## Return Dictionary

Supported keys:

| Key | Type | Meaning |
|---|---|---|
| `affected_rows` | int | Number of business rows changed |
| `row_count` | int | Preview/read rows returned |
| `truncated` | bool | Result was capped |
| `columns` | list | Result column metadata |
| `rows` | list | Bounded result preview |
| `message` | str | Human-readable outcome |
| `provenance` | list | Demo ownership evidence |

QueryOne rejects a handler that reports `affected_rows` above the active policy limit.

## Provenance Item

```python
{
    "model_name": "fleet.driver",
    "res_id": driver.id,
    "external_key": "FLEET-DEMO-DRIVER-001",
    "ownership_type": "created",  # created | reused | updated
    "note": "optional audit note",
}
```

For a resettable Demo scenario:

- registry entry must declare `reset_safe=True`;
- `created` is reset-owned and may be deleted by Reset;
- `reused` is never deleted by Reset;
- `updated` is rejected because QueryOne does not claim to preserve/restore arbitrary prior business values.

## Security Rules for Bridge Authors

1. Use normal ORM for business records unless an approved architecture says otherwise.
2. Do not call `sudo()` simply to make the demo work.
3. Do not accept model names or method names from user parameters.
4. Validate stable-key collisions using the business owner's natural key.
5. Respect `preview=True`; do not change business data during preview.
6. Respect `max_rows` and return deterministic bounded work.
7. Do not add retry loops; surface the concrete failure to QueryOne.
8. Keep business-specific fields/workflows in the bridge addon, not QueryOne core.
