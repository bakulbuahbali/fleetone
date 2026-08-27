# FleetOne Integration — Mapping Guide

Mappings are intentionally simple and manually maintainable. A Mapping has one direction,
one fixed adapter and ordered lines. Each line maps an external JSON key to one allow-listed
FleetOne adapter key. Available transforms are: no transform, trim, uppercase, lowercase,
float, integer, boolean and ISO datetime.

No dotted/nested expressions, arbitrary model names, text domains or Python snippets are
accepted. If an external provider needs a new business semantic, add a named adapter/key in
source code, review the owner contract, add tests and rerun Hard Gates rather than hiding
business logic inside configuration.
