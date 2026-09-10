#!/usr/bin/env python3
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
VALIDATOR = "scripts/validate_manifest.py"


def replace(path, old, new):
    text = path.read_text()
    if old not in text:
        raise RuntimeError(f"Mutation anchor missing in {path.name}: {old}")
    path.write_text(text.replace(old, new, 1))


def run_case(name, mutation):
    with tempfile.TemporaryDirectory(prefix="fo_mr_neg_") as td:
        candidate = Path(td) / "fleetone_maintenance_recall"
        shutil.copytree(
            ROOT,
            candidate,
            ignore=shutil.ignore_patterns(
                "__pycache__", "*.pyc", "SOURCE_STATIC_VALIDATION.txt",
                "PREDECESSOR_STATIC_VALIDATION.txt", "NEGATIVE_GUARDRAIL_VALIDATION.txt"
            ),
        )
        mutation(candidate)
        proc = subprocess.run(
            [sys.executable, str(candidate / VALIDATOR)],
            capture_output=True,
            text=True,
        )
        output = (proc.stderr or proc.stdout).strip().splitlines()
        tail = output[-1] if output else "no validator output"
        if proc.returncode == 0:
            print(f"FAIL: {name} mutation was not rejected")
            sys.exit(1)
        print(f"{name}: PASS — {tail}")


cases = [
    ("DIGIT_BACKUP", lambda d: (d / "0_backup.py").write_text("# backup")),
    ("LEGACY_SQL_CONSTRAINT", lambda d: (d / "models/maintenance_recall_checkpoint.py").write_text((d / "models/maintenance_recall_checkpoint.py").read_text() + "\n_sql_constraints=[]\n")),
    ("CORE247_DEPENDENCY", lambda d: replace(d / "__manifest__.py", '"base",', '"base", "core247_base",')),
    ("RECALL_DEPENDENCY_LOSS", lambda d: replace(d / "__manifest__.py", '        "fleetone_recall",\n', "")),
    ("WORKSHOP_DEPENDENCY_LOSS", lambda d: replace(d / "__manifest__.py", '        "fleetone_workshop",\n', "")),
    ("AI_DEPENDENCY_LOSS", lambda d: replace(d / "__manifest__.py", '        "fleetone_ai_predictive",\n', "")),
    ("TUTORIAL_OWNER_RESURRECTION", lambda d: (d / "models/bad.py").write_text('from odoo import models\nclass X(models.Model):\n    _name="fleetone_maintenance_recall.fleetone_maintenance_recall"\n')),
    ("CANONICAL_RECALL_OWNER_REDEFINITION", lambda d: replace(d / "models/recall_campaign_inherit.py", '_inherit = "fleetone.recall.campaign"', '_name = "fleetone.recall.campaign"')),
    ("HISTORICAL_ACL_LOSS", lambda d: replace(d / "security/ir.model.access.csv", "access_fleetone_maintenance_recall_fleetone_maintenance_recall", "access_removed_historical_alias")),
    ("HISTORICAL_ACL_WRONG_MODEL", lambda d: replace(d / "security/ir.model.access.csv", "fleetone_recall.model_fleetone_recall_campaign", "model_fleetone_maintenance_recall_checkpoint")),
    ("PUBLIC_ROUTE", lambda d: (d / "controllers/controllers.py").write_text('from odoo import http\nclass X(http.Controller):\n @http.route("/bad",auth="public")\n def bad(self): return "x"\n')),
    ("CHECKPOINT_MODEL_LOSS", lambda d: replace(d / "models/maintenance_recall_checkpoint.py", '_name = "fleetone.maintenance.recall.checkpoint"', '_name = "fleetone.maintenance.recall.checkpoint.removed"')),
    ("WIZARD_MODEL_LOSS", lambda d: replace(d / "wizards/maintenance_recall_review_wizard.py", '_name = "fleetone.maintenance.recall.review.wizard"', '_name = "fleetone.maintenance.recall.review.wizard.removed"')),
    ("UNKNOWN_OWNED_VIEW_FIELD", lambda d: replace(d / "views/maintenance_recall_checkpoint_views.xml", '<field name="campaign_id"/>', '<field name="missing_field"/>')),
    ("UNKNOWN_CAMPAIGN_VIEW_FIELD", lambda d: replace(d / "views/recall_campaign_inherit_views.xml", '<field name="maintenance_priority"/>', '<field name="maintenance_missing"/>')),
    ("ODOO19_TREE_TAG", lambda d: (replace(d / "views/maintenance_recall_checkpoint_views.xml", '<list string="Maintenance Recall Checkpoints"', '<tree string="Maintenance Recall Checkpoints"'), replace(d / "views/maintenance_recall_checkpoint_views.xml", '</list>', '</tree>'))),
    ("ODOO19_SEARCH_GROUP_ATTR", lambda d: replace(d / "views/maintenance_recall_checkpoint_views.xml", '<group>', '<group string="Legacy">')),
    ("DUPLICATE_XML_ID", lambda d: replace(d / "views/maintenance_recall_checkpoint_views.xml", 'id="view_maintenance_recall_checkpoint_list"', 'id="view_maintenance_recall_checkpoint_search"')),
    ("SAFE_EVAL", lambda d: (d / "models/bad.py").write_text('from odoo.tools.safe_eval import safe_eval\ndef bad(v): return safe_eval(v)\n')),
    ("PICKLE_EXECUTION", lambda d: (d / "models/bad.py").write_text('import pickle\ndef bad(v): return pickle.loads(v)\n')),
    ("CANONICAL_SYNC_LOSS", lambda d: replace(d / "wizards/maintenance_recall_review_wizard.py", "campaign.action_sync_progress()", "# canonical sync removed")),
    ("CHECKPOINT_INTERNAL_TOKEN_LOSS", lambda d: replace(d / "models/maintenance_recall_checkpoint.py", "if not is_internal(self.env):", "if False:")),
    ("REVIEW_PROVENANCE_GUARD_LOSS", lambda d: replace(d / "models/recall_campaign_inherit.py", "Maintenance review provenance is written only by the governed review workflow.", "unguarded provenance")),
    ("DRILLDOWN_SUDO", lambda d: replace(d / "models/recall_campaign_inherit.py", 'repair_ids = self.env["fleetone.repair.order"].search', 'repair_ids = self.env["fleetone.repair.order"].sudo().search')),
]

print("FLEETONE_MAINTENANCE_RECALL_NEGATIVE_GUARDRAIL_VALIDATION")
for case_name, mutation in cases:
    run_case(case_name, mutation)
print("NEGATIVE_FAILURE_CLASSES:", len(cases))
print("NEGATIVE_GUARDRAIL_VALIDATION: PASS")
