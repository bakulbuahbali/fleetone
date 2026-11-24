# Structural Inventory dan UI/UX Matrix

## File dan tanggung jawab

| File/folder | Tanggung jawab |
|---|---|
| models/binding.py | Field konfigurasi, invariant company/user, interval dan write protection |
| models/binding_contract.py | Literal selector, typed filter, field/model/ACL contract |
| models/binding_actions.py | Validate, Activate, Pause, Preview dan navigation |
| models/runner.py | Rule handoff, bounded scan, cron dan per-record error isolation |
| models/episode_engine.py | Deduplikasi, source cycle, stage, reopen dan reconciliation |
| models/catalogue.py | Instalasi katalog immutable dari data JSON |
| models/audit.py | Episode, run dan detail append-only |
| models/alertone_extension.py | Provenance, guarded reassignment dan recipient/source ACL checks |
| models/source_links.py | Smart button Vehicle/Trip tanpa mengubah proses sumber |
| services/policy.py | Date/SLA/predicate/fingerprint yang dapat diuji tanpa Odoo |
| adapters/requirements.py | Source field contracts untuk adapter khusus |
| adapters/evaluator.py | Evaluasi bisnis read-only dan owner status reuse |
| wizards/setup.py | Prepare/reuse konfigurasi company tanpa mengaktifkan notifikasi |
| data/reminder_catalogue.json | Seluruh 125 definisi dan scope yang dapat direview |

## Model/extension

| Model | Jenis | Source files |
|---|---|
| fleetone.alertone.setup | Own model | wizards/setup.py |
| fleetone.alertone.binding | Own model | models/binding.py |
| alertone.alert.rule | Inheritance extension | models/alertone_extension.py |
| alertone.alert | Inheritance extension | models/alertone_extension.py |
| fleetone.alertone.binding | Inheritance extension | models/runner.py |
| fleetone.alertone.catalogue | Own model | models/catalogue.py |
| fleetone.alertone.binding | Inheritance extension | models/binding_actions.py |
| fleetone.alertone.evidence.mixin | Own model | models/audit.py |
| fleetone.alertone.run | Own model | models/audit.py |
| fleetone.alertone.run.line | Own model | models/audit.py |
| fleetone.alertone.episode | Own model | models/audit.py |
| fleetone.alertone.binding | Inheritance extension | models/episode_engine.py |
| fleet.vehicle | Inheritance extension | models/source_links.py |
| fleetone.trip | Inheritance extension | models/source_links.py |
| fleetone.alertone.binding | Inheritance extension | models/binding_contract.py |

## UI/UX matrix per model

| Model | Form | List | Search | Header/statusbar | Smart/body/row actions |
|---|---|---|---|---|---|
| Catalogue | Read-only, gap ribbon, trigger/completion, source contract | Code/category/priority/model/count | Category/model/P1/gap | Prepare Company Binding | Binding count; Prepare per row |
| Binding | Sections, notebook, validation message, guarded readonly | State/owner/company/next/last success/errors | Company/category/state/errors | Draft/Validated/Active/Paused; Validate/Preview/Activate/Run/Pause | Alerts/Runs smart buttons; Open AlertOne Rule; row Validate/Preview/Run |
| Episode | Source, cycle/stage, alert history | Company/binding/level/state/current alert | Company/binding/open/critical | Open/Clear; source/current alert | Source/Alert per row |
| Run | Counters, evaluator, timestamps and detail One2many | Mode/result/counts/errors | Binding/company/state/preview | Running/Done/Partial/Error | Open Binding; Open Source in detail One2many |
| Run Line | Read-only evidence | Result/level/source/detail | Error/result/source | Open Source | Open Source in run child list |
| Setup (Transient) | Company, evaluator, recipient, catalogue selection | Catalogue selection uses One2many-style list | Search declared for consistency | Prepare/Reuse and Cancel wizard footer | No persisted business lifecycle or audit deletion capability |
| Abstract evidence mixin | No standalone UI | Not a user-facing table | Not applicable to abstract model | Backend invariant | Capability guard shared by audit models |
| AlertOne Alert extension | Traceability group on existing form | Existing native list | Existing native search | Native lifecycle preserved | Native source/history/delivery actions preserved |
| AlertOne Rule extension | Binding link through alert/rule navigation | Existing native list | Existing native search | Source/routing guarded for managed rules | Native escalation/Snooze policies retained |
| Vehicle / Trip extensions | Existing forms | Existing lists | Existing searches | Existing workflow preserved | AlertOne smart button, visible-user counts only |

## Security inventory

- Viewer: read-only catalogue/config/audit plus native AlertOne User.
- Manager: guarded configuration/actions, implies native AlertOne Manager.
- Global company rules: binding/episode/run/run-line.
- Catalogue and audit create/write require opaque server capability; unlink is denied.
- Evaluator reads source under its own user and one explicit company; no generic business sudo reads for decisions.
- Sudo is limited to bridge-owned evidence/AlertOne projection and existence/company checks during reconciliation.
- Recipients are internal users with source access; identity is checked again at delivery.
- Historical AlertOne visibility remains under native ownership/team scope; notifications are audit records, not retroactively erased when source permissions change.

## Database identifier inventory

Model tables use short names beginning fleetone_alertone_. Every Many2many relation has an explicit short relation/table and column names. Unique constraints cover catalogue code, company/catalogue binding and binding/source episode. No SQL identifier is built from a business name, plate, email or external free text.
