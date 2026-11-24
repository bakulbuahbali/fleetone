
# FleetOne Reporting — Runtime Testing Contract

Static/source validation is necessary but insufficient. A release is not move-ready until a real Odoo 19 CE environment proves all of the following on disposable and target databases:

1. dependency resolution and registry construction;
2. fresh install of `fleetone_reporting` with all predecessors installed;
3. upgrade/idempotency from the currently deployed Reporting source;
4. all prepared addon tests;
5. all Search/List/Form/Pivot/Graph and inherited-view compilation;
6. fixed adapter execution for representative owner records;
7. repeated Tracker History push without double-counting;
8. multi-company record rules and ordinary-user/Analyst/Manager negative authorization paths;
9. QWeb PDF rendering and CSV download;
10. KPI cron and scheduled-report cron behavior;
11. source drill-down proves predecessor ACL/record rules still apply;
12. post-upgrade smoke confirms models, fields, XML IDs, menu/actions, module state, and no source mutation.

Until that evidence exists, the correct status is `SOURCE_READY_FOR_ODOO_RUNTIME_TEST`, not runtime PASS.


