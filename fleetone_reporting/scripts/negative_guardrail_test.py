
#!/usr/bin/env python3
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VALIDATOR = 'scripts/validate_manifest.py'


def replace(path: Path, old: str, new: str):
    text = path.read_text(encoding='utf-8')
    if old not in text:
        raise RuntimeError(f'mutation anchor missing: {old!r} in {path}')
    path.write_text(text.replace(old, new, 1), encoding='utf-8')


def replace_all(path: Path, old: str, new: str):
    text = path.read_text(encoding='utf-8')
    if old not in text:
        raise RuntimeError(f'mutation anchor missing: {old!r} in {path}')
    path.write_text(text.replace(old, new), encoding='utf-8')


def mutate_tree(dst: Path):
    p = dst / 'views' / 'report_catalog_views.xml'
    replace(p, '<list', '<tree')
    replace(p, '</list>', '</tree>')


def mutate_search_group(dst: Path):
    p = dst / 'views' / 'report_catalog_views.xml'
    replace(p, '<group>', '<group string="Legacy Group">')


def run_case(name, mutate):
    with tempfile.TemporaryDirectory(prefix='fo_reporting_neg_') as temp_dir:
        dst = Path(temp_dir) / 'fleetone_reporting'
        shutil.copytree(
            ROOT, dst,
            ignore=shutil.ignore_patterns(
                '__pycache__', '*.pyc', '*.pyo',
                'SOURCE_STATIC_VALIDATION.txt', 'PREDECESSOR_STATIC_VALIDATION.txt',
                'NEGATIVE_GUARDRAIL_VALIDATION.txt',
            ),
        )
        mutate(dst)
        proc = subprocess.run(
            [sys.executable, str(dst / VALIDATOR)],
            capture_output=True, text=True,
        )
        if proc.returncode == 0:
            print(f'FAIL: mutation {name} was not rejected', file=sys.stderr)
            raise SystemExit(1)
        line = (proc.stderr or proc.stdout).strip().splitlines()[-1]
        print(f'{name}: PASS — validator return={proc.returncode}; {line}')


cases = [
    ('DIGIT_BACKUP', lambda d: (d / '0_runtime_backup.py').write_text('# backup\n', encoding='utf-8')),
    ('LEGACY_SQL_CONSTRAINT', lambda d: (d / 'models' / 'report_catalog.py').write_text((d / 'models' / 'report_catalog.py').read_text() + '\n_sql_constraints=[]\n')),
    ('LATER_ADDON_DEPENDENCY', lambda d: replace(d / '__manifest__.py', '"fleetone_insurance", "fleetone_compliance", "fleetone_alerts"', '"fleetone_insurance", "fleetone_compliance", "fleetone_alerts", "fleetone_dashboard"')),
    ('CORE247_DEPENDENCY', lambda d: replace(d / '__manifest__.py', '"base", "web", "mail"', '"base", "web", "mail", "core247_base"')),
    ('TRACKER_HISTORY_FIELD_LOSS', lambda d: replace(d / 'models' / 'tracker_history_inherit_reporting.py', 'reporting_bridge_enabled = fields.Boolean', 'reporting_bridge_removed = fields.Boolean')),
    ('TRACKER_HISTORY_METHOD_LOSS', lambda d: replace(d / 'models' / 'tracker_history_inherit_reporting.py', 'def _prepare_reporting_bridge_payload', 'def _prepare_reporting_bridge_payload_removed')),
    ('TRACKER_HISTORY_PAYLOAD_KEY_LOSS', lambda d: replace(d / 'models' / 'tracker_history_inherit_reporting.py', '"source_location_code": self.source_location_code,', '"source_location_code_removed": self.source_location_code,')),
    ('TRACKER_UNIT_PAYLOAD_KEY_LOSS', lambda d: replace(d / 'models' / 'tracker_unit_inherit.py', '"current_earned_amount": self.current_earned_amount,', '"current_earned_amount_removed": self.current_earned_amount,')),
    ('BRIDGE_FIELD_LOSS', lambda d: replace(d / 'models' / 'tracker_rate_report_bridge.py', 'prepared_for_actual_revenue_bridge = fields.Boolean', 'prepared_for_actual_revenue_bridge_removed = fields.Boolean')),
    ('BRIDGE_METHOD_LOSS', lambda d: replace(d / 'models' / 'tracker_rate_report_bridge.py', 'def build_from_tracker_history', 'def build_from_tracker_history_removed')),
    ('BRIDGE_PAYLOAD_KEY_LOSS', lambda d: replace(d / 'models' / 'tracker_rate_report_bridge.py', '"total_billable_units": history_record.billable_units,', '"total_billable_units_removed": history_record.billable_units,')),
    ('HISTORICAL_ACL_LOSS', lambda d: replace(d / 'security' / 'ir.model.access.csv', 'access_fleetone_reporting_fleetone_reporting,', 'access_fleetone_reporting_historical_removed,')),
    ('ODOO19_TREE_TAG', mutate_tree),
    ('ODOO19_SEARCH_GROUP', mutate_search_group),
    ('UNSAFE_ORM_MULTIPLE_BASE', lambda d: replace(d / 'models' / 'report_catalog.py', 'class FleetoneReportingReport(models.Model):', 'class FleetoneReportingReport(models.Model, object):')),
    ('POSTGRES_M2M_IDENTIFIER', lambda d: replace(d / 'models' / 'saved_filter.py', '"f1_rpt_filter_vehicle_rel"', '"xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"')),
    ('SEARCH_VIEW_LOSS', lambda d: replace(d / 'views' / 'kpi_snapshot_views.xml', '<field name="model">fleetone.reporting.kpi.snapshot</field>', '<field name="model">fleetone.reporting.kpi.snapshot.missing</field>')),
    ('ARBITRARY_SAFE_EVAL', lambda d: (d / 'models' / 'unsafe_dynamic.py').write_text('from odoo.tools.safe_eval import safe_eval\ndef bad(expr): return safe_eval(expr)\n', encoding='utf-8')),
    ('DUPLICATE_XML_ID', lambda d: replace(d / 'views' / 'report_catalog_views.xml', 'id="view_reporting_report_list"', 'id="view_reporting_report_search"')),
    ('PREDECESSOR_OWNER_REDEFINITION', lambda d: (d / 'models' / 'bad_owner.py').write_text('from odoo import models\nclass Bad(models.Model):\n    _name = "fleetone.alert.event"\n', encoding='utf-8')),
    ('REPORT_ADAPTER_LOSS', lambda d: replace(d / 'models' / 'report_run.py', '"alerts": "_adapter_alerts",', '"alerts_removed": "_adapter_alerts",')),
    ('KPI_SOURCE_LOSS', lambda d: replace(d / 'models' / 'kpi.py', '("open_alert", "Open Alerts"),', '("open_alert_removed", "Open Alerts"),')),
    ('SOURCE_DRILLDOWN_SUDO', lambda d: replace(d / 'models' / 'report_line.py', 'source = self.env[self.source_model].browse', 'source = self.env[self.source_model].sudo().browse')),
    ('IMMUTABLE_LINE_GUARD_LOSS', lambda d: replace_all(d / 'models' / 'report_line.py', 'immutable evidence', 'mutable evidence')),
    ('SNAPSHOT_IMMUTABILITY_GUARD_LOSS', lambda d: replace_all(d / 'models' / 'kpi_snapshot.py', 'KPI snapshots are immutable evidence', 'KPI snapshots are mutable evidence')),
    ('SNAPSHOT_IDEMPOTENCY_LOSS', lambda d: replace(d / 'models' / 'kpi_snapshot.py', 'UNIQUE(kpi_id, company_id, snapshot_date)', 'UNIQUE(kpi_id, company_id, snapshot_date, generated_at)')),
    ('TRACKER_OPTOUT_GUARD_LOSS', lambda d: replace(d / 'models' / 'tracker_history_inherit_reporting.py', 'Only a FleetOne Reporting Manager may disable the Tracker reporting bridge.', 'Tracker bridge disable guard removed.')),
    ('TRACKER_REFRESH_AUTH_LOSS', lambda d: replace(d / 'models' / 'tracker_history_inherit_reporting.py', 'FleetOne Reporting Analyst access is required to refresh Tracker reporting evidence.', 'Tracker refresh authorization removed.')),
    ('TRACKER_REBUILD_AUTH_LOSS', lambda d: replace(d / 'models' / 'tracker_rate_report_bridge.py', 'FleetOne Reporting Analyst access is required to rebuild Tracker reporting evidence.', 'Tracker rebuild authorization removed.')),
    ('TRACKER_IDEMPOTENT_REBUILD_LOSS', lambda d: replace(d / 'models' / 'tracker_rate_report_bridge.py', 'history_model.search(self._bucket_domain(vals))', 'history_records')),
    ('REPORT_LIFECYCLE_BACKEND_GUARD_LOSS', lambda d: replace(d / 'models' / 'report_catalog.py', 'Report lifecycle can only be changed through the governed lifecycle actions.', 'Report lifecycle backend guard removed.')),
    ('SCHEDULE_LIFECYCLE_BACKEND_GUARD_LOSS', lambda d: replace(d / 'models' / 'report_schedule.py', 'Schedule lifecycle/evidence fields can only be changed through governed actions.', 'Schedule lifecycle guard removed.')),
    ('RUN_CREATE_EVIDENCE_GUARD_LOSS', lambda d: replace(d / 'models' / 'report_run.py', 'Reporting execution evidence cannot be supplied during ordinary record creation.', 'Reporting create evidence guard removed.')),
    ('RELATION_TYPED_DRIVER_RESOLVER_LOSS', lambda d: replace(d / 'models' / 'common.py', 'def fleetone_driver_id(record, company=False):', 'def fleetone_driver_id_removed(record, company=False):')),
    ('RELATION_HR_EMPLOYEE_BRIDGE_LOSS', lambda d: replace(d / 'models' / 'common.py', 'm2o_id_if_model(record, ["driver_id", "employee_id"], "hr.employee")', 'False')),
    ('RELATION_UNTYPED_M2O_REINTRODUCED', lambda d: replace(d / 'models' / 'report_run.py', 'vehicle_id = vehicle_id or fleet_vehicle_id(record)', 'vehicle_id = vehicle_id or first_m2o_id(record, ["vehicle_id"])')),
    ('SOURCE_FILTER_COMODEL_GUARD_LOSS', lambda d: replace(d / 'models' / 'report_run.py', 'driver_comodel == "hr.employee"', 'driver_comodel == "removed.hr.employee"')),
    ('RELATION_COMPANY_SCOPE_GUARD_LOSS', lambda d: replace(d / 'models' / 'report_run.py', 'target.company_id != self.company_id', 'False')),
 ('RELATION_PREINSERT_VALIDATION_LOSS', lambda d: replace(d / 'models' / 'report_run.py', 'record._assert_line_relation_targets(rows)', '# relation validation removed')),
    ('REPORT_EXECUTION_SAVEPOINT_LOSS', lambda d: replace(d / 'models' / 'report_run.py', 'with self.env.cr.savepoint():', 'if True:')),
    ('REPORT_DOMAIN_SEARCHABILITY_GUARD_LOSS', lambda d: replace(d / 'models' / 'report_run.py', 'def _assert_domain_sql_safe(self, model, domain):', 'def _assert_domain_sql_safe_removed(self, model, domain):')),
    ('REPORT_ORDER_SEARCHABILITY_GUARD_LOSS', lambda d: replace(d / 'models' / 'report_run.py', 'def _assert_order_sql_safe(self, model, order):', 'def _assert_order_sql_safe_removed(self, model, order):')),
    ('PM_DUE_NONSTORED_ORDER_REINTRODUCED', lambda d: replace(d / 'models' / 'report_adapters_operations.py', 'order="vehicle_id, service_level, repair_code, id"', 'order="next_due_date, id"')),
    ('REPORT_LIVE_DATE_SORT_HELPER_LOSS', lambda d: replace(d / 'models' / 'report_run.py', 'def _sort_live_date_records(self, records, field_name):', 'def _sort_live_date_records_removed(self, records, field_name):')),
    ('VEHICLE_LICENSE_NONSTORED_ORDER_REINTRODUCED', lambda d: replace(d / 'models' / 'report_adapters_operations.py', 'order="unit_license_id, id"', 'order="expiry_date, id"')),
    ('VEHICLE_LICENSE_LIVE_SORT_LOSS', lambda d: replace(d / 'models' / 'report_adapters_operations.py', 'records = self._sort_live_date_records(records, "expiry_date")', '# delegated expiry live sort removed')),
    ('VEHICLE_LICENSE_EXPIRY_PERIOD_LOSS', lambda d: replace(d / 'models' / 'report_adapters_operations.py', 'date_field="expiry_date",', 'date_field=False,')),
    ('KPI_DOMAIN_SEARCHABILITY_GUARD_LOSS', lambda d: replace(d / 'models' / 'kpi.py', 'def _assert_kpi_domain_sql_safe(self, model, domain):', 'def _assert_kpi_domain_sql_safe_removed(self, model, domain):')),
    ('TIRE_KPI_LIVE_EVALUATION_LOSS', lambda d: replace(d / 'models' / 'kpi.py', 'count = self._count_live(\n                "fleetone.tire",\n                company,\n                lambda record: record.condition_state in {"warning", "replace", "critical", "unsafe"},\n            )', 'count = self._count("fleetone.tire", company, [("condition_state", "in", ["warning", "replace", "critical", "unsafe"])])')),
]

start = int(os.environ.get('FLEETONE_REPORTING_NEGATIVE_START', '0'))
end = int(os.environ.get('FLEETONE_REPORTING_NEGATIVE_END', str(len(cases))))
start = max(0, min(start, len(cases)))
end = max(start, min(end, len(cases)))
print('FLEETONE_REPORTING_NEGATIVE_GUARDRAIL_VALIDATION')
print(f'NEGATIVE_SLICE: {start}:{end} of {len(cases)}')
for name, mutate in cases[start:end]:
    run_case(name, mutate)
print(f'NEGATIVE_FAILURE_CLASSES_SLICE: {end-start}')
print('NEGATIVE_GUARDRAIL_VALIDATION: PASS')


