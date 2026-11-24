
#!/usr/bin/env python3
from __future__ import annotations

import argparse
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


def append(path, text):
    path.write_text(path.read_text(encoding="utf-8") + text, encoding="utf-8")


def run_case(name, mutate):
    with tempfile.TemporaryDirectory(prefix="fo_mobile_neg_") as tempdir:
        dst = Path(tempdir) / "fleetone_mobile"
        shutil.copytree(
            ROOT,
            dst,
            ignore=shutil.ignore_patterns(
                "__pycache__", "*.pyc", "SOURCE_STATIC_VALIDATION.txt",
                "PREDECESSOR_STATIC_VALIDATION.txt", "NEGATIVE_GUARDRAIL_VALIDATION.txt",
            ),
        )
        mutate(dst)
        proc = subprocess.run(
            [sys.executable, str(dst / VALIDATOR)],
            capture_output=True,
            text=True,
            timeout=20,
        )
        if proc.returncode == 0:
            print(f"FAIL: mutation {name} was not rejected", file=sys.stderr)
            sys.exit(1)
        lines = (proc.stderr or proc.stdout).strip().splitlines()
        line = lines[-1] if lines else "validator rejected mutation"
        print(f"{name}: PASS — validator return={proc.returncode}; {line}")


def lose_two_constraints(d):
    replace(d / "models/mobile_device.py", "models.Constraint(", "models.ConstraintRemoved(")
    replace(d / "models/mobile_session.py", "models.Constraint(", "models.ConstraintRemoved(")


def lose_pwa_asset(d):
    (d / "static/src/js/sw.js").unlink()


def lose_report(d):
    (d / "report/mobile_reports.xml").unlink()


def add_raw_access_token(d):
    replace(
        d / "models/mobile_device.py",
        '    name = fields.Char(required=True, tracking=True, index=True)\n',
        '    name = fields.Char(required=True, tracking=True, index=True)\n    access_token = fields.Char()\n',
    )


def add_unsearchable_filter(d):
    replace(
        d / "views/mobile_device_views.xml",
        '<filter name="paired" string="Paired" domain="[(\'state\',\'=\',\'paired\')]"/>',
        '<filter name="paired" string="Paired" domain="[(\'active_session_count\',\'>\',0)]"/>',
    )


CASES = [
    ("DIGIT_BACKUP", lambda d: (d / "0_runtime_backup.py").write_text("# backup\n")),
    ("LEGACY_SQL_CONSTRAINT", lambda d: append(d / "models/mobile_device.py", "\n_sql_constraints = []\n")),
    ("LATER_ADDON_DEPENDENCY", lambda d: replace(d / "__manifest__.py", '"fleetone_trip", "fleetone_workshop", "fleetone_alerts"', '"fleetone_trip", "fleetone_workshop", "fleetone_alerts", "fleetone_ai_predictive"')),
    ("CORE247_DEPENDENCY", lambda d: replace(d / "__manifest__.py", '"base", "web", "mail"', '"base", "web", "mail", "core247_base"')),
    ("TRACKER_BRIDGE_METHOD_LOSS", lambda d: replace(d / "models/tracker_unit_inherit.py", "def _prepare_mobile_bridge_payload", "def _prepare_mobile_bridge_payload_removed")),
    ("TRACKER_BRIDGE_KEY_LOSS", lambda d: replace(d / "models/tracker_unit_inherit.py", '"vehicle_license_plate": self.vehicle_license_plate,', '"vehicle_license_plate_removed": self.vehicle_license_plate,')),
    ("HISTORICAL_ACL_LOSS", lambda d: replace(d / "security/ir.model.access.csv", "access_fleetone_mobile_fleetone_mobile,", "access_fleetone_mobile_removed,")),
    ("ODOO19_TREE_TAG", lambda d: (replace(d / "views/mobile_device_views.xml", "<list ", "<tree "), replace(d / "views/mobile_device_views.xml", "</list>", "</tree>"))),
    ("ODOO19_SEARCH_GROUP", lambda d: replace(d / "views/mobile_device_views.xml", "<group><filter name=\"group_state\"", "<group string=\"Legacy\"><filter name=\"group_state\"")),
    ("UNSAFE_ORM_MULTIPLE_BASE", lambda d: replace(d / "models/mobile_device.py", "class FleetOneMobileDevice(models.Model):", "class FleetOneMobileDevice(models.Model, object):")),
    ("SEARCH_VIEW_LOSS", lambda d: replace(d / "views/mobile_gps_views.xml", '<field name="model">fleetone.mobile.gps</field><field name="arch" type="xml"><search>', '<field name="model">fleetone.mobile.gps.missing</field><field name="arch" type="xml"><search>')),
    ("UNSEARCHABLE_SEARCH_DOMAIN", add_unsearchable_filter),
    ("ARBITRARY_SAFE_EVAL", lambda d: append(d / "models/mobile_sync.py", "\nfrom odoo.tools.safe_eval import safe_eval\ndef bad(x): return safe_eval(x)\n")),
    ("DYNAMIC_GETATTR_DISPATCH", lambda d: append(d / "models/mobile_sync.py", "\ndef bad_dispatch(obj, method): return getattr(obj, method)()\n")),
    ("DUPLICATE_XML_ID", lambda d: replace(d / "views/mobile_device_views.xml", 'id="view_mobile_device_list"', 'id="view_mobile_device_search"')),
    ("PREDECESSOR_OWNER_REDEFINITION", lambda d: append(d / "models/mobile_device.py", '\nclass BadOwner(models.Model):\n    _name = "fleetone.trip"\n')),
    ("RAW_ACCESS_TOKEN_PERSISTENCE", add_raw_access_token),
    ("OPERATION_WHITELIST_LOSS", lambda d: replace(d / "models/mobile_sync.py", '("alert_resolve", "Alert — Resolve"),', '("alert_resolve_removed", "Alert — Resolve"),')),
    ("ARBITRARY_OPERATION_ADDITION", lambda d: replace(d / "models/mobile_sync.py", '("alert_resolve", "Alert — Resolve"),', '("alert_resolve", "Alert — Resolve"),\n    ("arbitrary_rpc", "Arbitrary RPC"),')),
    ("PAIR_ROUTE_LOSS", lambda d: replace(d / "controllers/mobile_api.py", '"/fleetone/mobile/pair"', '"/fleetone/mobile/pair-removed"')),
    ("PWA_ROUTE_LOSS", lambda d: replace(d / "controllers/pwa.py", '"/fleetone/mobile/app"', '"/fleetone/mobile/app-removed"')),
    ("LEGACY_GET_MODULE_RESOURCE", lambda d: (
        replace(d / "controllers/pwa.py", "from odoo.tools import file_open", "from odoo.modules.module import get_module_resource"),
        replace(d / "controllers/pwa.py", 'with file_open(resource, mode="r", filter_ext=(".js", ".json")) as stream:', 'with open(get_module_resource("fleetone_mobile", *parts), mode="r", encoding="utf-8") as stream:'),
    )),
    ("SENSITIVE_HASH_GROUP_LOSS", lambda d: replace(d / "models/mobile_session.py", 'groups="fleetone_mobile.group_fleetone_mobile_manager",', 'groups="base.group_user",')),
    ("PWA_SERVICE_WORKER_LOSS", lose_pwa_asset),
    ("REPORT_ACTION_LOSS", lose_report),
    ("CONSTRAINT_GATE_LOSS", lose_two_constraints),
    ("TRIP_INSPECTION_OWNER_VALUE_DRIFT", lambda d: replace(d / "models/mobile_sync.py", 'inspection_type not in ("pretrip", "posttrip")', 'inspection_type not in ("pre_trip", "post_trip")')),
    ("TRIP_INSPECTION_COMMENT_FIELD_DRIFT", lambda d: replace(d / "models/mobile_sync.py", '"comment": payload.get("comment") or payload.get("notes")', '"notes": payload.get("notes")')),
    ("FUEL_DRIVER_OWNER_MAPPING_LOSS", lambda d: replace(d / "models/mobile_sync.py", 'vals["driver_id"] = driver.employee_id.id', 'vals["driver_id"] = driver.id')),
    ("FUEL_PUMP_IMPORT_OWNERSHIP_BYPASS", lambda d: replace(d / "models/mobile_sync.py", 'source_kind not in ("manual", "external_vendor")', 'source_kind not in ("manual", "external_vendor", "pump_import")')),
    ("PAIRING_HEADER_GUARD_LOSS", lambda d: replace(d / "controllers/mobile_api.py", 'request.httprequest.headers.get("X-FleetOne-Mobile") != "pairing"', 'False')),
    ("PAIRING_ROLE_GUARD_LOSS", lambda d: replace(d / "controllers/mobile_api.py", 'require_mobile_user(request.env)', '# role guard removed')),
    ("MEDIA_WRITE_ACCESS_GUARD_LOSS", lambda d: replace(d / "controllers/mobile_api.py", 'source.check_access("write")', 'source.check_access("read")')),
    ("REFRESH_ABSOLUTE_EXPIRY_GUARD_LOSS", lambda d: replace(d / "models/mobile_session.py", 'rotation does not extend it', 'rotation extends expiry')),
    ("PWA_TOKEN_LOCALSTORAGE", lambda d: replace(d / "static/src/js/mobile_app.js", 'sessionStorage.setItem("fleetone_mobile_access_token"', 'localStorage.setItem("fleetone_mobile_access_token"')),
]

def main():
    parser = argparse.ArgumentParser(description="Run FleetOne Mobile negative guardrail mutations.")
    parser.add_argument("--start", type=int, default=0, help="Zero-based first case index.")
    parser.add_argument("--end", type=int, default=None, help="Exclusive case index; default runs to the end.")
    args = parser.parse_args()

    start = max(args.start, 0)
    end = len(CASES) if args.end is None else min(max(args.end, start), len(CASES))
    selected = CASES[start:end]

    print("FLEETONE_MOBILE_NEGATIVE_GUARDRAIL_VALIDATION")
    print(f"CASE_RANGE: {start}:{end}")
    for name, mutate in selected:
        run_case(name, mutate)
    print(f"NEGATIVE_FAILURE_CLASSES_EXECUTED: {len(selected)}")
    if start == 0 and end == len(CASES):
        print(f"NEGATIVE_FAILURE_CLASSES: {len(CASES)}")
        print("NEGATIVE_GUARDRAIL_VALIDATION: PASS")


if __name__ == "__main__":
    main()

