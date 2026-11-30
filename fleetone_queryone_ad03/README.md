# FleetOne QueryOne AD-03 + AD-04 — Full Corrected V2

Source: fleetone(2).zip, contained fleetone.md dated 24 November 2026. Both addon trees extracted from this source, not older ZIPs. Version 19.0.2.0.0. No core FleetOne or QueryOne changes.

## Upgrade (existing installation, Windows)
1. Backup database eam19a and existing two addon folders. Ensure this is an isolated demo database; select the same company as the previous runs.
2. Stop the Odoo service serving port 8070 (do not stop PostgreSQL). Extract both addon folders to D:\projects\fleetone, replacing matching files. Do not uninstall either module.
3. Start Odoo service. Home > Apps (remove Apps filter if needed) > search technical name fleetone_queryone_ad03 > Upgrade. Then fleetone_queryone_ad04 > Upgrade. Confirm installed version 19.0.2.0.0. No Update Apps List required for an already installed module unless it is not listed.
4. Keep QueryOne environment Demo (Development/Test also supported; Staging/Production rejected).

## AD-03 first
Home > QueryOne > Workspace > Queries > FO-AD03-VEHICLE-8-V1. Reopen Draft > Validate > Approve > Preview. Confirm wizard, review actual plate and action for each existing unit. Preview does not write business data. Missing units show planned data; existing units show current data, not planned defaults.
Home > QueryOne > Demo & Scenarios > Scenarios > FO-AD03-SCENARIO-V1. Reopen Draft > Validate > Activate > Run Scenario. Check acknowledgement and type RUN exactly. Expect Success. Review execution result; 8 rows should be present. Created/updated counts can be zero when already complete. Existing lifecycle differences are reported, not automatically changed. Archived/retired/SOLD, inconsistent active stage or blocking condition, type conflicts and proposed plate conflicts stop safely.

## AD-04 next
Home > QueryOne > Workspace > Queries > FO-AD04-VEHICLE-DETAIL-V1. Reopen Draft > Validate > Approve > Preview. Verify actual plate, Hino 500, Register, In Service, meter action.
Home > QueryOne > Demo & Scenarios > Scenarios > FO-AD04-SCENARIO-V1. Reopen Draft > Validate > Activate > Run Scenario > acknowledgement > RUN. Expect Success and posted evidence. If posted valid synchronized reading already exists, preserve it (even when different from 125640). No fake jump, no rewriting historical reading. Existing PM group retained; missing AD04 PM defaults to A. No photo or driver automatically generated. Existing unit must remain Hino 500 for these sample specs; if not, reconcile via UI.
Home > FleetOne Master > Fleet Units > Vehicles > search Unit ID FO-TRK-001 > open form. Capture FO_AD_04_Vehicle_Form.png. For AD03 capture the list with the 8 Unit IDs.

## Important compatibility decisions
- Existing query/scenario codes, XML IDs, handler codes and provenance keys retained intentionally; suffix V1 is a legacy identifier, not installed addon version. Existing noupdate XML metadata may still display old descriptions; they do not determine handler behavior. Reapprove as above. Prior audit records retained.
- Identity = Unit ID + company; no plate equality requirement. Existing nonempty plates, model, references, lifecycle and histories are retained. Empty master relations and blank plate may be filled. Default newly created road plates B 7101 KXA through B 7107 KXA are synthetic examples, not verified unassigned registrations; equipment identifier EQP-008. Existing DEMO labels not removed automatically. Do not use actual customer information in ads.
- Proposed plates checked only for units to create or blank plates to fill; normalized conflicts block rather than silently renumber. No SQL mutation or bypass of governance; new units transition through original wizard. No automatic reset or deletion. Existing differences reported, not necessarily exact 6/1/1 if previously customized. AD04 requires active Register/In Service and compatible meter.
- Old meter reference DEMO-OD-FO-TRK-001 recognized; new reference OD-FO-TRK-001. No duplicate reading just to rename reference.
- Offline tests only: no access to local running Odoo/PostgreSQL. If failed, Home > QueryOne > Demo & Scenarios > Scenario Runs > latest relevant run > Executions > open row > scroll > Error tab; send exact error and technical trace. Do not uninstall or reset.
