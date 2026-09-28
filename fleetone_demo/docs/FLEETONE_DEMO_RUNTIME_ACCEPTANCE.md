

# Runtime Acceptance Procedure

Required acceptance remains NOT_RUN until executed on Odoo 19 CE: fresh install; source compatibility; Generate Quick; Validate Quick; Reset Preview; clean Reset; deterministic Rebuild Quick (including repeated soak); Generate/Validate Sales; Generate/Validate Full; hero/state/readiness checks; 33-report readiness; 15-KPI readiness; Executive/Operations Dashboard refresh; side-effect firewall; ownership integrity; supplemental Recall readiness if installed; AI owner-service flow where required; fresh-db end-to-end; upgrade; prepared Odoo tests.

Static PASS is not runtime PASS.
## Current runtime position — 19.0.1.0.21
User runtime has proven **Source Compatibility PASS → Generate Quick PASS → Validate Quick PASS** on the v20 payload. The v20 Validate result is `Validation Status=PASS`, Dataset `State=Ready`, `Readiness Status=Ready`, `FAIL=0`.

Before Reset execution, the remaining path was source-audited as one lifecycle. v20 contained a latent post-Reset/Rebuild handoff contradiction: Reset legitimately terminalized the same 55 owned registry slots, while Rebuild still required 55 active slots. v21 fixes this before native execution.

Next native sequence after upgrading only `fleetone_demo` to v21 is **Reset Preview Quick → Reset Quick → verify clean reset → Rebuild Quick → Ready/PASS**. Rebuild after the explicit Reset accepts only the exact clean terminal 55-slot baseline, verifies it without a second destructive pass, regenerates deterministic logical keys, requires every binding revision to advance exactly +1, and validates Ready/PASS. Reset Preview, Reset, and Rebuild v21 remain **NOT_RUN** until user execution.




## Current runtime position — 19.0.1.0.25
User runtime has proven v24 installation/upgrade and the Quick path through **Source Compatibility PASS → Generate Quick PASS → Validate Quick PASS / Ready**. The first v24 Reset Preview continuation failed before deletion with `Warehouse multi-company` while reading **NLD Main Parts & Operations Warehouse** in PT Nusantara Logistics Demo. Therefore Reset Preview v24 = FAIL; Reset and Rebuild were not executed.

v25 closes the complete destructive-path company/RPC family before another native run. After upgrading only `fleetone_demo`, use the same existing Ready/PASS Quick Dataset: **Reset Preview → Continue → Reset → verify clean reset → Rebuild → Ready/PASS**. Expected active-preview baseline is 47 created + 7 side effects + 20 references with retained=0 and blocked=0. v25 Reset Preview/Reset/Rebuild remain **NOT_RUN** until user execution.



## Current runtime position — 19.0.1.0.26
User has successfully upgraded `fleetone_tickler` 19.0.2.0.3. The existing Quick Dataset had already proven Source Compatibility → Generate Quick → Validate Quick / Ready before the v25 Reset confirmation exposed the Tickler Event delete ACL defect. v26 closes the complete protected-child delete/access family before another destructive attempt. Next native sequence after upgrading only `fleetone_demo` is: Source Compatibility → fresh Reset Preview → Continue → Confirm Reset → verify clean reset → Rebuild Quick → Ready/PASS. These v26 destructive runtime gates remain NOT_RUN until user execution.



## 19.0.1.0.32 Reset Preview action-vocabulary closure

Purchase Order remains `OWNER_ACTION_THEN_RESETTABLE` and still executes public owner `button_cancel()` before exact unlink. Preview now represents that lifecycle explicitly as `owner_cancel_then_unlink`. The Preview Selection, producer emissions, fingerprint materialization, and reset-execution vocabulary are cross-checked; an unregistered action fails closed before transient preview-line creation. No production sequence, predecessor ACL/rule, or business payload contract is changed.


