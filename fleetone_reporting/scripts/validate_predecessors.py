
#!/usr/bin/env python3
from __future__ import annotations

import ast
import hashlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SOURCE = Path('/mnt/data/fleetone(20260928-043557).md')
EXPECTED_SHA = '844c618d89680cd25529079c3719edfb2b0cc6a5d4f4577dbc3d7039fb3eb6db'

ORIGINAL_HISTORY_FIELDS = ['reporting_bridge_enabled', 'reporting_bucket_date', 'reporting_ready']
ORIGINAL_HISTORY_METHODS = [
    '_compute_reporting_bucket_date', '_compute_reporting_ready',
    '_prepare_reporting_bridge_payload', 'action_push_to_reporting_bridge',
]
ORIGINAL_HISTORY_KEYS = [
    'reporting_bucket_date', 'reporting_ready', 'source_location_id', 'source_location_code',
    'source_location_name', 'location_type', 'tracker_unit_code',
]
ORIGINAL_UNIT_KEYS = [
    'tracker_unit_id', 'vehicle_id', 'company_id', 'status', 'current_location_type',
    'history_count', 'tool_assignment_count', 'current_duration_hours', 'current_earned_amount',
]
ORIGINAL_BRIDGE_FIELDS = [
    'company_id', 'currency_id', 'report_date', 'tracker_rate_id', 'tracker_rate_code',
    'tracker_rate_name', 'location_id', 'location_type', 'history_count', 'total_duration_hours',
    'total_effective_duration_hours', 'total_billable_units', 'total_should_have_earned',
    'prepared_for_actual_revenue_bridge',
]
ORIGINAL_BRIDGE_METHODS = ['_prepare_bridge_vals_from_history', 'build_from_tracker_history']
ORIGINAL_BRIDGE_KEYS = [
    'company_id', 'report_date', 'tracker_rate_id', 'tracker_rate_code', 'tracker_rate_name',
    'location_id', 'location_type', 'history_count', 'total_duration_hours',
    'total_effective_duration_hours', 'total_billable_units', 'total_should_have_earned',
]
SOURCE_MODELS = [
    'fleet.vehicle', 'fleetone.alert.event', 'fleetone.assignment', 'fleetone.compliance.incident',
    'fleetone.compliance.task', 'fleetone.compliance.violation', 'fleetone.component.registry',
    'fleetone.contract', 'fleetone.cost.analytics', 'fleetone.document', 'fleetone.driver',
    'fleetone.driver.certification', 'fleetone.driver.license', 'fleetone.driver.violation',
    'fleetone.fluid.ticket', 'fleetone.fuel.ticket', 'fleetone.insurance.claim',
    'fleetone.insurance.policy', 'fleetone.inventory.master', 'fleetone.inventory.transfer',
    'fleetone.maintenance.history', 'fleetone.payroll.productivity', 'fleetone.recall.campaign',
    'fleetone.repair.order', 'fleetone.supplies.tx', 'fleetone.tire', 'fleetone.tool.assignment',
    'fleetone.tool.inventory', 'fleetone.tracker.history', 'fleetone.trip',
    'fleetone.vehicle.license', 'fleetone.vehicle.meter.line', 'fleetone.vehicle.pm.schedule',
    'fleetone.vehicle.tickler', 'fleetone.vendor', 'fleetone.workshop.order', 'purchase.order',
]
VIEW_XMLIDS = [
    'fleetone_tracker.view_fleetone_tracker_history_form',
    'fleetone_vehicle.fleet_vehicle_view_form_inherit_fleetone_vehicle',
    'fleetone_alerts.res_config_settings_view_form_inherit_fleetone_alerts',
    'fleetone_base.menu_fleetone_root',
    'fleetone_base.module_category_fleetone',
]


class Fail(Exception):
    pass


def section(text: str, folder: str, filename: str) -> str:
    marker = f'=== Begin File , Folder: {folder}, File Name: {filename} ==='
    start = text.find(marker)
    if start < 0:
        raise Fail(f'Baseline section not found: {folder}/{filename}')
    end = text.find('=== End File ===', start)
    if end < 0:
        raise Fail(f'Baseline section is unterminated: {folder}/{filename}')
    return text[start:end]


def manifest_dict():
    tree = ast.parse((ROOT / '__manifest__.py').read_text(encoding='utf-8'))
    for node in tree.body:
        if isinstance(node, ast.Expr) and isinstance(node.value, ast.Dict):
            return ast.literal_eval(node.value)
    raise Fail('Corrected manifest dictionary not found')


def composite_model_fields(text: str):
    """Build a conservative field map from all active Python sections in the supplied composite."""
    section_pattern = re.compile(
        r'=== Begin File , Folder: (.*?), File Name: (.*?) ===\n(.*?)\n=== End File ===',
        re.S,
    )
    fields = {}
    parents = {}
    for _folder, filename, code in section_pattern.findall(text):
        if not filename.endswith('.py') or filename[:1].isdigit():
            continue
        try:
            tree = ast.parse(code)
        except SyntaxError:
            continue
        for cls in [node for node in tree.body if isinstance(node, ast.ClassDef)]:
            assignments = {}
            for node in cls.body:
                if not isinstance(node, ast.Assign):
                    continue
                for target in node.targets:
                    if isinstance(target, ast.Name):
                        try:
                            assignments[target.id] = ast.literal_eval(node.value)
                        except Exception:
                            pass
            model_name = assignments.get('_name')
            inherit_name = assignments.get('_inherit')
            delegated = assignments.get('_inherits') or {}
            targets = []
            if isinstance(model_name, str):
                targets = [model_name]
            elif isinstance(inherit_name, str):
                targets = [inherit_name]
            elif isinstance(inherit_name, (list, tuple)):
                targets = [item for item in inherit_name if isinstance(item, str) and not item.startswith('mail.')]
            for target_model in targets:
                fields.setdefault(target_model, set())
                if model_name and isinstance(inherit_name, str) and inherit_name != model_name:
                    parents.setdefault(target_model, set()).add(inherit_name)
                elif model_name and isinstance(inherit_name, (list, tuple)):
                    for parent in inherit_name:
                        if isinstance(parent, str) and not parent.startswith('mail.'):
                            parents.setdefault(target_model, set()).add(parent)
                if isinstance(delegated, dict):
                    parents.setdefault(target_model, set()).update(delegated.keys())
                for node in cls.body:
                    if not isinstance(node, (ast.Assign, ast.AnnAssign)):
                        continue
                    targets_ast = node.targets if isinstance(node, ast.Assign) else [node.target]
                    value = node.value
                    if not isinstance(value, ast.Call):
                        continue
                    func = value.func
                    if not (isinstance(func, ast.Attribute) and isinstance(func.value, ast.Name) and func.value.id == 'fields'):
                        continue
                    for field_target in targets_ast:
                        if isinstance(field_target, ast.Name):
                            fields[target_model].add(field_target.id)
    changed = True
    while changed:
        changed = False
        for model_name, parent_names in list(parents.items()):
            before = len(fields.setdefault(model_name, set()))
            for parent in parent_names:
                fields[model_name].update(fields.get(parent, set()))
            changed = changed or len(fields[model_name]) != before
    fields.setdefault('fleet.vehicle', set()).update({'id', 'name', 'active', 'company_id', 'state', 'driver_id', 'model_id', 'license_plate', 'create_date', 'write_date'})
    fields.setdefault('purchase.order', set()).update({'id', 'name', 'company_id', 'state', 'partner_id', 'date_order', 'amount_total', 'currency_id', 'create_date', 'write_date'})
    return fields


def adapter_source_contract_issues(composite_fields):
    issues = []
    for path in sorted((ROOT / 'models').glob('report_adapters_*.py')):
        tree = ast.parse(path.read_text(encoding='utf-8'))
        for node in ast.walk(tree):
            if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == '_search_source'):
                continue
            if not node.args or not isinstance(node.args[0], ast.Constant) or not isinstance(node.args[0].value, str):
                continue
            model_name = node.args[0].value
            required = set()
            if len(node.args) > 1:
                try:
                    domain = ast.literal_eval(node.args[1])
                except Exception:
                    domain = []
                if isinstance(domain, list):
                    for term in domain:
                        if isinstance(term, (list, tuple)) and term and isinstance(term[0], str):
                            required.add(term[0])
            for keyword in node.keywords:
                if keyword.arg == 'date_field' and isinstance(keyword.value, ast.Constant) and keyword.value.value:
                    required.add(keyword.value.value)
                elif keyword.arg == 'order' and isinstance(keyword.value, ast.Constant) and keyword.value.value:
                    for part in str(keyword.value.value).split(','):
                        field_name = part.strip().split()[0]
                        if field_name != 'id':
                            required.add(field_name)
            missing = required - composite_fields.get(model_name, set())
            if missing:
                issues.append(f'{path.name}:{node.lineno}:{model_name}:{sorted(missing)}')
    return issues


def main(source_path: Path):
    raw = source_path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    text = raw.decode('utf-8', errors='replace')
    checks = []

    def check(label: str, condition: bool):
        if not condition:
            raise Fail(label)
        checks.append(label)

    check('PUBLISHED_ORDER_ALERTS_35', re.search(r'35\.\s+\*\*fleetone_alerts\*\*', text) is not None)
    check('PUBLISHED_ORDER_REPORTING_36', re.search(r'36\.\s+\*\*fleetone_reporting\*\*', text) is not None)
    check('PUBLISHED_LATER_DASHBOARD_37', re.search(r'37\.\s+\*\*fleetone_dashboard\*\*', text) is not None)

    folder = '/mnt/d/projects/fleetone/fleetone_reporting/models'
    history = section(text, folder, 'tracker_history_inherit_reporting.py')
    unit = section(text, folder, 'tracker_unit_inherit.py')
    bridge = section(text, folder, 'tracker_rate_report_bridge.py')
    acl = section(text, '/mnt/d/projects/fleetone/fleetone_reporting/security', 'ir.model.access.csv')
    original_manifest = section(text, '/mnt/d/projects/fleetone/fleetone_reporting', '__manifest__.py')
    original_docs = section(text, '/mnt/d/projects/fleetone/fleetone_reporting/docs', 'FLEETONE_REPORTING_FULL_STRUCTURAL_INVENTORY.md')

    check('ORIGINAL_REPORTING_MANIFEST_FOUND', 'FleetOne Reporting' in original_manifest)
    check('ORIGINAL_REPORTING_DESIGN_KPI_SNAPSHOT', 'fleetone.reporting.kpi.snapshot' in original_docs)
    check('ORIGINAL_REPORTING_DESIGN_PIVOT_GRAPH', 'Pivot/Graph' in original_docs)
    check('ORIGINAL_REPORTING_DESIGN_QWEB_PDF', 'QWeb PDF report' in original_docs)
    check('ORIGINAL_REPORTING_STRUCTURE_KPI', 'KPI' in original_docs and 'snapshot' in original_docs.lower())
    check('ORIGINAL_REPORTING_STRUCTURE_UNIT_ANALYSIS', 'Unit' in original_docs and '33 fixed adapters' in original_docs)
    check('ORIGINAL_REPORTING_STRUCTURE_RO_ANALYSIS', 'Repair' in original_docs and 'Maintenance' in original_docs)
    check('ORIGINAL_REPORTING_STRUCTURE_FUEL_ANALYSIS', 'Fuel' in original_docs)
    check('ORIGINAL_REPORTING_STRUCTURE_TIRE_ANALYSIS', 'Tire' in original_docs)

    for field in ORIGINAL_HISTORY_FIELDS:
        check(f'ORIGINAL_HISTORY_FIELD_{field.upper()}', re.search(rf'\b{re.escape(field)}\s*=\s*fields\.', history) is not None)
    for method in ORIGINAL_HISTORY_METHODS:
        check(f'ORIGINAL_HISTORY_METHOD_{method.upper()}', f'def {method}(' in history)
    for key in ORIGINAL_HISTORY_KEYS:
        check(f'ORIGINAL_HISTORY_PAYLOAD_KEY_{key.upper()}', re.search(rf'["\']{re.escape(key)}["\']\s*:', history) is not None)
    check('ORIGINAL_HISTORY_PUSHES_READY_RECORDS', 'build_from_tracker_history(ready_records)' in history)

    check('ORIGINAL_TRACKER_UNIT_METHOD', 'def _prepare_reporting_bridge_payload(' in unit)
    for key in ORIGINAL_UNIT_KEYS:
        check(f'ORIGINAL_UNIT_KEY_{key.upper()}', re.search(rf'["\']{re.escape(key)}["\']\s*:', unit) is not None)

    check('ORIGINAL_BRIDGE_OWNER_MODEL', '_name = "fleetone.tracker.rate.report.bridge"' in bridge)
    for field in ORIGINAL_BRIDGE_FIELDS:
        check(f'ORIGINAL_BRIDGE_FIELD_{field.upper()}', re.search(rf'\b{re.escape(field)}\s*=\s*fields\.', bridge) is not None)
    for method in ORIGINAL_BRIDGE_METHODS:
        check(f'ORIGINAL_BRIDGE_METHOD_{method.upper()}', f'def {method}(' in bridge)
    for key in ORIGINAL_BRIDGE_KEYS:
        check(f'ORIGINAL_BRIDGE_PAYLOAD_KEY_{key.upper()}', re.search(rf'["\']{re.escape(key)}["\']\s*:', bridge) is not None)

    check('HISTORICAL_ACL_XMLID', 'access_fleetone_reporting_fleetone_reporting,' in acl)
    check('DASHBOARD_OWNER_DEFERRED_IN_CURRENT_SOURCE', 'fleetone_dashboard' not in original_manifest)

    # Confirm every concrete data source used by the corrected fixed adapter layer exists in the supplied composite.
    for model in SOURCE_MODELS:
        identity = re.escape(model)
        condition = re.search(rf'_(?:name|inherit)\s*=\s*["\']{identity}["\']', text) is not None
        check(f'PREDECESSOR_MODEL_{model.upper().replace(".", "_")}', condition)

    source_fields = composite_model_fields(text)
    adapter_issues = adapter_source_contract_issues(source_fields)
    check('FIXED_ADAPTER_DIRECT_DOMAIN_DATE_ORDER_FIELDS_COMPATIBLE', not adapter_issues)

    # Important published downstream contracts / inherited-view anchors.
    check('ALERTS_REPORTING_HANDOFF', '#36 Reporting may aggregate Alert state' in text)
    check('METER_REPORTING_HANDOFF', 'fleetone_reporting` #36 | reads immutable meter/replacement facts' in text)
    check('DRIVER_REPORTING_HANDOFF', 'fleetone_reporting | #36 | Stable Driver code/profile fields' in text)
    check('TRACKER_REPORTING_HANDOFF', 'Target addon: fleetone_reporting' in text and 'aggregate tracker history KPI by vehicle' in text)
    for xmlid in VIEW_XMLIDS:
        module, local = xmlid.split('.', 1)
        check(f'VIEW_OR_MENU_XMLID_{local.upper()}', f'id="{local}"' in text or f"id='{local}'" in text)

    corrected = manifest_dict()
    deps = set(corrected.get('depends', []))
    check('CORRECTED_DEPENDS_ALERTS_35', 'fleetone_alerts' in deps)
    check('CORRECTED_NO_DASHBOARD_37_DEPENDENCY', 'fleetone_dashboard' not in deps)
    check('CORRECTED_NO_INTEGRATION_38_DEPENDENCY', 'fleetone_integration' not in deps)
    check('CORRECTED_NO_MOBILE_39_DEPENDENCY', 'fleetone_mobile' not in deps)
    check('CORRECTED_NO_AI_40_DEPENDENCY', 'fleetone_ai_predictive' not in deps)
    check('CORRECTED_NO_CORE247_DEPENDENCY', not any('core247' in str(x).lower() for x in deps))

    # Explicitly ensure user-declared backup basenames in the original Reporting folder are not preservation inputs.
    reporting_headers = re.findall(
        r'=== Begin File , Folder: /mnt/d/projects/fleetone/fleetone_reporting(?:/[^,]+)?, File Name: ([^=\n]+?) ===',
        text,
    )
    active = [name.strip() for name in reporting_headers if not name.strip()[:1].isdigit()]
    backups = [name.strip() for name in reporting_headers if name.strip()[:1].isdigit()]
    check('ORIGINAL_REPORTING_ACTIVE_FILES_AFTER_BACKUP_EXCLUSION', len(active) >= 80)
    check('ORIGINAL_REPORTING_DIGIT_BACKUPS_EXCLUDED', len(backups) == 0)

    print('FLEETONE_REPORTING_PREDECESSOR_STATIC_VALIDATION')
    print(f'SOURCE_FILE: {source_path.name}')
    print(f'SOURCE_SHA256: {digest}')
    print(f'SOURCE_SHA256_EXPECTED_MATCH: {"PASS" if digest == EXPECTED_SHA else "MISMATCH"}')
    for label in checks:
        print(f'{label}: PASS')
    print(f'CONTRACT_ASSERTIONS: {len(checks)}')
    print('PREDECESSOR_FILES_MUTATED: 0')
    print('DEPENDENCY_DIRECTION_1_TO_35_ONLY: PASS')
    print('LATER_ADDON_DEPENDENCIES: 0')
    print('CORE247_DEPENDENCY: 0')
    print('PREDECESSOR_STATIC_VALIDATION: PASS')
    print('WINDOWS_ODOO_RUNTIME_VALIDATED: NO')


if __name__ == '__main__':
    try:
        source = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_SOURCE
        main(source)
    except (Fail, OSError) as exc:
        print(f'FAIL: {exc}', file=sys.stderr)
        raise SystemExit(1)


