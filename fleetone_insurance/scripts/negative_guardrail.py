#!/usr/bin/env python3
"""Mutation tests proving critical Insurance guardrails fail closed."""
from __future__ import annotations
import shutil, subprocess, tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def run(root):
    p=subprocess.run(["python3",str(root/"scripts"/"validate_manifest.py")],cwd=root,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    tail=p.stdout.strip().splitlines()[-1] if p.stdout.strip() else ""
    return p.returncode,tail

def mutate(name,fn):
    with tempfile.TemporaryDirectory(prefix="fleetone_ins_guard_") as td:
        r=Path(td)/"fleetone_insurance"; shutil.copytree(ROOT,r); fn(r); code,tail=run(r)
        if code==0: raise SystemExit(f"FAIL: mutation {name} was not rejected")
        print(f"{name}: PASS — validator return={code}; {tail}")

def main():
    cases=[
      ("DIGIT_BACKUP",lambda r:(r/"0_backup.py").write_text("# backup\n")),
      ("LEGACY_SQL_CONSTRAINT",lambda r:(r/"models"/"common.py").write_text((r/"models"/"common.py").read_text()+"\n_sql_constraints=[]\n")),
      ("UNSAFE_ORM_MULTIPLE_BASE",lambda r:(r/"models"/"common.py").write_text((r/"models"/"common.py").read_text()+"\nfrom odoo import models\nclass Bad(models.Model, object):\n _name='fleetone.insurance.bad'\n")),
      ("LEGACY_TREE_VIEW",lambda r:(r/"views"/"insurance_policy_views.xml").write_text((r/"views"/"insurance_policy_views.xml").read_text().replace("<list string=", "<tree string=",1))),
      ("ODOO19_SEARCH_GROUP",lambda r:(r/"views"/"insurance_policy_views.xml").write_text((r/"views"/"insurance_policy_views.xml").read_text().replace("<group>",'<group string="Bad">',1))),
      ("LATER_ADDON_DEPENDENCY",lambda r:(r/"__manifest__.py").write_text((r/"__manifest__.py").read_text().replace('        "fleetone_contract",\n','        "fleetone_contract",\n        "fleetone_compliance",\n',1))),
      ("CORE247_DEPENDENCY",lambda r:(r/"__manifest__.py").write_text((r/"__manifest__.py").read_text().replace('        "fleetone_contract",\n','        "fleetone_contract",\n        "core247_base",\n',1))),
      ("TRACKER_BRIDGE_METHOD_LOSS",lambda r:(r/"models"/"tracker_unit_inherit.py").write_text((r/"models"/"tracker_unit_inherit.py").read_text().replace("def _prepare_insurance_bridge_payload(","def _prepare_insurance_bridge_payload_REMOVED(",1))),
      ("TRACKER_PAYLOAD_KEY_LOSS",lambda r:(r/"models"/"tracker_unit_inherit.py").write_text((r/"models"/"tracker_unit_inherit.py").read_text().replace('"current_partner_id":','"current_partner_REMOVED":',1))),
      ("HISTORICAL_ACL_LOSS",lambda r:(r/"security"/"ir.model.access.csv").write_text((r/"security"/"ir.model.access.csv").read_text().replace("access_fleetone_insurance_fleetone_insurance","access_fleetone_insurance_REMOVED",1))),
      ("INLINE_CHILD_FIELD",lambda r:(r/"views"/"insurance_claim_views.xml").write_text((r/"views"/"insurance_claim_views.xml").read_text().replace('<field name="paid_amount"/><button name="action_open_vendor"','<field name="nonexistent_child_field"/><button name="action_open_vendor"',1))),
      ("POSTGRES_M2M_IDENTIFIER",lambda r:(r/"models"/"common.py").write_text((r/"models"/"common.py").read_text()+"\nfrom odoo import fields,models\nclass Long(models.Model):\n _name='fleetone.insurance.long'\n x_ids=fields.Many2many('res.partner','xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx','x','p')\n")),
    ]
    for name,fn in cases: mutate(name,fn)
    print(f"NEGATIVE_FAILURE_CLASSES: {len(cases)}")
    print("NEGATIVE_GUARDRAIL_VALIDATION: PASS")
if __name__=="__main__": main()

