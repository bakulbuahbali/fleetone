
#!/usr/bin/env python3
from pathlib import Path
import shutil, subprocess, tempfile

ROOT=Path(__file__).resolve().parents[1]
VALIDATOR=ROOT/'scripts/validate_manifest.py'

def replace(path, old, new):
    text=path.read_text(encoding='utf-8')
    if old not in text:
        raise RuntimeError(f'mutation token missing: {path.name}: {old}')
    path.write_text(text.replace(old,new,1),encoding='utf-8')

def run_case(name, mutator):
    with tempfile.TemporaryDirectory(prefix='fleetone_tickler_negative_') as td:
        dst=Path(td)/'fleetone_tickler'
        shutil.copytree(ROOT,dst,ignore=shutil.ignore_patterns('__pycache__','*.pyc','*.pyo'))
        mutator(dst)
        cp=subprocess.run(['python3',str(dst/'scripts/validate_manifest.py')],capture_output=True,text=True)
        if cp.returncode == 0:
            print(f'{name}: FAIL — mutation escaped validator')
            return False
        first=next((line for line in (cp.stdout+cp.stderr).splitlines() if 'FAIL' in line or 'missing' in line or 'Tickler Event' in line),'validator rejected mutation')
        print(f'{name}: PASS — {first}')
        return True

cases=[
 ('EVENT_MANAGER_UNLINK_ACL_LOSS',lambda d: replace(d/'security/ir.model.access.csv','access_tickler_event_manager,Tickler Event manager controlled-delete,model_fleetone_tickler_event,fleetone_tickler.group_fleetone_tickler_manager,1,0,0,1','access_tickler_event_manager,Tickler Event manager controlled-delete,model_fleetone_tickler_event,fleetone_tickler.group_fleetone_tickler_manager,1,0,0,0')),
 ('EVENT_UNLINK_ESCALATION_TO_USER',lambda d: replace(d/'security/ir.model.access.csv','access_tickler_event_user,Tickler Event controlled-create,model_fleetone_tickler_event,fleetone_tickler.group_fleetone_tickler_user,1,0,1,0','access_tickler_event_user,Tickler Event controlled-create,model_fleetone_tickler_event,fleetone_tickler.group_fleetone_tickler_user,1,0,1,1')),
 ('EVENT_CAPABILITY_GUARD_LOSS',lambda d: replace(d/'models/tickler_event.py','def unlink(self):\n        if self.env.context.get("fleetone_tickler_internal_token") is not _TICKLER_INTERNAL_TOKEN:','def unlink(self):\n        if False:')),
 ('PARENT_CONTROLLED_EVENT_DELETE_LOSS',lambda d: replace(d/'models/tickler.py','self.mapped("event_ids").with_context(fleetone_tickler_internal_token=_TICKLER_INTERNAL_TOKEN).unlink()','self.mapped("event_ids")')),
]
passed=sum(run_case(name,fn) for name,fn in cases)
print(f'NEGATIVE_FAILURE_CLASSES: {len(cases)}')
print('NEGATIVE_GUARDRAIL_VALIDATION: PASS' if passed==len(cases) else 'NEGATIVE_GUARDRAIL_VALIDATION: FAIL')
raise SystemExit(0 if passed==len(cases) else 1)

