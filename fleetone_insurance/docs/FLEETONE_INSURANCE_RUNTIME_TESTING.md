# FleetOne Insurance — Runtime Acceptance

After replacing the complete addon folder, restart Odoo, update Apps List and install/activate `fleetone_insurance` on the user's actual Odoo 19 environment. Require clean registry/schema/security/data/view load, then execute the prepared tagged tests.

Operator smoke must cover: create Draft Policy; add Coverage + Unit; Activate; verify Unit Primary Policy and Vehicle summary; suspend/resume; create/apply Endorsement; create renewal draft; register Claim from Policy/Unit and from Repair; submit→survey→approve→paid→close; rejected path; Claim Cost rows; Document and Purchase navigation; Contract/Tracker smart buttons; expiry activity cron; Policy and Claim QWeb reports; Auditor read-only behavior; cross-company rejection; immutable audit event mutation denial.

Finally perform at least one upgrade/idempotency run after successful fresh install. If runtime fails, repair only the earliest source-proven Insurance-owned root-cause family, preserve all Hard Gates, and obey the two-cycle Codex limit. Do not patch predecessors or Odoo core without direct evidence.

