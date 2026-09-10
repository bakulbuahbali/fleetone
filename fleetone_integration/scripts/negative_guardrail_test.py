#!/usr/bin/env python3
from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VALIDATOR = "scripts/validate_manifest.py"


def replace(path, old, new):
    text = path.read_text(encoding="utf-8")
    if old not in text:
        raise RuntimeError(f"mutation anchor missing: {old!r} in {path}")
    path.write_text(text.replace(old, new, 1), encoding="utf-8")


def run_case(name, mutate):
    with tempfile.TemporaryDirectory(prefix="fo_integration_neg_") as temp:
        candidate = Path(temp) / "fleetone_integration"
        shutil.copytree(
            ROOT,
            candidate,
            ignore=shutil.ignore_patterns(
                "__pycache__", "*.pyc", "*.pyo",
                "SOURCE_STATIC_VALIDATION.txt", "PREDECESSOR_STATIC_VALIDATION.txt",
                "NEGATIVE_GUARDRAIL_VALIDATION.txt",
            ),
        )
        mutate(candidate)
        proc = subprocess.run(
            [sys.executable, str(candidate / VALIDATOR)],
            capture_output=True,
            text=True,
        )
        if proc.returncode == 0:
            print(f"FAIL: mutation {name} was not rejected", file=sys.stderr)
            sys.exit(1)
        lines = (proc.stderr or proc.stdout).strip().splitlines()
        detail = lines[-1] if lines else "validator rejected mutation"
        print(f"{name}: PASS — validator return={proc.returncode}; {detail}")


cases = [
    ("DIGIT_BACKUP", lambda d: (d / "0_runtime_backup.py").write_text("# backup\n", encoding="utf-8")),
    ("LEGACY_SQL_CONSTRAINT", lambda d: (d / "models/integration_provider.py").write_text((d / "models/integration_provider.py").read_text(encoding="utf-8") + "\n_sql_constraints=[]\n", encoding="utf-8")),
    ("LATER_ADDON_DEPENDENCY", lambda d: replace(d / "__manifest__.py", '"fleetone_dashboard"\n    ],', '"fleetone_dashboard", "fleetone_mobile"\n    ],')),
    ("CORE247_DEPENDENCY", lambda d: replace(d / "__manifest__.py", '"base", "web", "mail"', '"base", "web", "mail", "core247_base"')),
    ("TRACKER_UNIT_METHOD_LOSS", lambda d: replace(d / "models/tracker_unit_inherit.py", "def _prepare_external_integration_payload", "def _prepare_external_integration_payload_removed")),
    ("TRACKER_UNIT_KEY_LOSS", lambda d: replace(d / "models/tracker_unit_inherit.py", '"current_location_name": self.current_location_name,', '"current_location_name_removed": self.current_location_name,')),
    ("TRACKER_RATE_FIELD_LOSS", lambda d: replace(d / "models/tracker_rate_inherit.py", "external_sync_enabled = fields.Boolean", "external_sync_disabled = fields.Boolean")),
    ("TRACKER_RATE_METHOD_LOSS", lambda d: replace(d / "models/tracker_rate_inherit.py", "def _prepare_external_rate_payload", "def _prepare_external_rate_payload_removed")),
    ("TRACKER_RATE_PREDECESSOR_EXPORT_LOSS", lambda d: replace(d / "models/tracker_rate_inherit.py", "payload = self._prepare_rate_export_payload()", "payload = {}")),
    ("TRACKER_RATE_KEY_LOSS", lambda d: replace(d / "models/tracker_rate_inherit.py", '"external_reference": self.external_reference,', '"external_reference_removed": self.external_reference,')),
    ("HISTORICAL_ACL_LOSS", lambda d: replace(d / "security/ir.model.access.csv", "access_fleetone_integration_fleetone_integration,", "access_fleetone_integration_historical_removed,")),
    ("ODOO19_TREE_TAG", lambda d: (replace(d / "views/integration_provider_views.xml", "<list>", "<tree>"), replace(d / "views/integration_provider_views.xml", "</list>", "</tree>"))),
    ("ODOO19_SEARCH_GROUP_ATTR", lambda d: replace(d / "views/integration_provider_views.xml", "<group><filter", '<group string="Legacy"><filter')),
    ("UNSEARCHABLE_SEARCH_DOMAIN", lambda d: replace(d / "views/integration_channel_views.xml", "domain=\"[('event_ids.state','in',['failed','dead_letter'])]\"", "domain=\"[('failed_event_count','&gt;',0)]\"")),
    ("UNSAFE_ORM_MULTIPLE_BASE", lambda d: replace(d / "models/integration_provider.py", "class FleetOneIntegrationProvider(models.Model):", "class FleetOneIntegrationProvider(models.Model, object):")),
    ("POSTGRES_M2M_IDENTIFIER", lambda d: replace(d / "wizards/retry_events_wizard.py", '"fo_int_retry_event_rel"', '"xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"')),
    ("SEARCH_VIEW_LOSS", lambda d: replace(d / "views/integration_provider_views.xml", '<field name="model">fleetone.integration.provider</field><field name="arch" type="xml"><search', '<field name="model">fleetone.integration.provider.missing</field><field name="arch" type="xml"><search')),
    ("ARBITRARY_SAFE_EVAL", lambda d: (d / "models/unsafe_dynamic.py").write_text("from odoo.tools.safe_eval import safe_eval\ndef bad(x): return safe_eval(x)\n", encoding="utf-8")),
    ("DUPLICATE_XML_ID", lambda d: replace(d / "views/integration_provider_views.xml", 'id="view_integration_provider_list"', 'id="view_integration_provider_search"')),
    ("PREDECESSOR_OWNER_REDEFINITION", lambda d: (d / "models/bad_owner.py").write_text('from odoo import models\nclass Bad(models.Model):\n    _name = "fleetone.fuel.ticket"\n', encoding="utf-8")),
    ("METER_OWNER_API_LOSS", lambda d: replace(d / "models/integration_event.py", 'create_reading_from_source(vehicle,value,reading_date=reading_date,source="api"', 'create_reading_directly(vehicle,value,reading_date=reading_date,source="api"')),
    ("FUEL_PUMP_OWNER_DRAFT_LOSS", lambda d: replace(d / "models/integration_event.py", '"source_kind": "pump_import"', '"source_kind": "manual"')),
    ("FUEL_TANK_OWNER_LOSS", lambda d: replace(d / "models/integration_event.py", '"tank_id": tank.id', '"tank_id_removed": tank.id')),
    ("INBOUND_AUTH_LOSS", lambda d: replace(d / "models/integration_channel.py", "def _authenticate_inbound", "def _authenticate_inbound_removed")),
    ("PAYLOAD_REDACTION_LOSS", lambda d: replace(d / "models/integration_channel.py", "redact_payload(payload)", "payload")),
    ("CUSTOM_HEADER_REDACTION_LOSS", lambda d: replace(d / "models/integration_channel.py", "redact_headers(headers, self.api_key_header)", "redact_headers(headers)")),
    ("OUTBOUND_ALLOWED_HOST_LOSS", lambda d: replace(d / "services/outbound_http.py", "parsed.hostname.lower() != expected_host.lower()", "False")),
    ("OUTBOUND_REDIRECT_GUARD_LOSS", lambda d: replace(d / "services/outbound_http.py", "class _NoRedirectHandler", "class _RedirectHandlerRemoved")),
    ("DASHBOARD_PREDECESSOR_DEPENDENCY_LOSS", lambda d: replace(d / "__manifest__.py", ', "fleetone_reporting",\n        "fleetone_dashboard"', ', "fleetone_reporting"')),
]

print("FLEETONE_INTEGRATION_NEGATIVE_GUARDRAIL_VALIDATION")
for case_name, mutation in cases:
    run_case(case_name, mutation)
print(f"NEGATIVE_FAILURE_CLASSES: {len(cases)}")
print("NEGATIVE_GUARDRAIL_VALIDATION: PASS")
