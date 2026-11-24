# FleetOne Dashboard — Source Reconciliation

The latest supplied active Dashboard source is a mixed scaffold: an Odoo tutorial manifest,
commented controller/demo/templates, the real Tracker Unit Dashboard payload, and the real
Tracker Rate Dashboard Bridge. Digit-prefixed files are excluded by user instruction and
are not preservation evidence.

The final build therefore keeps the real bridge APIs exactly, fixes the invalid active
module import, implements the business scope promised by the Dashboard summary/design
structure, and rejects only non-functional tutorial artifacts. Reporting #36's downstream
contract explicitly assigns custom cards/OWL visualization to Dashboard #37; the final
addon consumes Reporting rather than recreating its fact engine.

