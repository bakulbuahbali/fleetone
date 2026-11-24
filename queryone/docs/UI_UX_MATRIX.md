# QueryOne UI/UX Matrix

| Model | List | Form | Search | Statusbar | Header Actions | Smart Buttons | One2many Row Action | Notes |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `queryone.query` | Yes | Yes | Yes | Yes | Validate, Approve, Preview, Execute, Reopen, Disable | Executions, Scenario Steps | Parameters inline | Primary workspace |
| `queryone.query.category` | Yes | Yes | Yes | N/A | N/A | N/A | N/A | Configuration master |
| `queryone.query.tag` | Yes | Yes | Yes | N/A | N/A | N/A | N/A | Configuration master |
| `queryone.query.parameter` | Inline | Inline | N/A | N/A | N/A | N/A | N/A | Owned by query; no standalone menu |
| `queryone.query.execution` | Yes | Yes readonly | Yes | Yes | Open Definition, Result, Scenario Run | N/A | N/A | Immutable audit |
| `queryone.query.result` | Yes | Yes readonly | Yes | N/A | N/A | N/A | N/A | Bounded preview storage |
| `queryone.scenario` | Yes | Yes | Yes | Yes | Validate, Activate, Run, Reset, Reopen, Disable | Runs, Provenance | Open Query on step | Scenario control plane |
| `queryone.scenario.step` | Yes/internal action | Inline | Yes | N/A | N/A | N/A | Open Query | No root menu |
| `queryone.scenario.run` | Yes | Yes readonly | Yes | Yes | Open Scenario, Executions | Execution count | N/A | Runtime evidence |
| `queryone.demo.record` | Yes | Yes readonly | Yes | Yes | Open Business Record | N/A | N/A | Provenance evidence |
| `queryone.execution.policy` | Yes | Yes | Yes | N/A | N/A | N/A | N/A | Admin only |
| `res.config.settings` QueryOne app | N/A | Yes | N/A | N/A | Standard Save/Discard | N/A | N/A | Admin only |
| QueryOne transient wizards | N/A | Yes | N/A | N/A | Execute/Run/Reset | N/A | Restore Default on parameter lines | Explicit confirmation UX |

## UI Rules

- Audit/provenance forms are readonly by design.
- High-risk actions use confirmation dialogs rather than hidden automation.
- List row buttons are limited to high-value actions.
- Search views are mandatory for every exposed persistent list action.
- UI security is supplemental; server-side gates remain authoritative.

## 19.0.1.0.5 wizard repair

Execute parameter list keeps the canonical parameter ID hidden but force-saved. Confirmation keeps the Execute wizard reference hidden and force-saved. Existing typed inputs, Restore Default, Preview and Continue are preserved. Server metadata and ownership checks remain authoritative. Browser UAT pending.
