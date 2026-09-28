# FleetOne License — Windows Odoo Runtime Acceptance

Static source validation is intentionally separate from runtime.

Minimum runtime acceptance after copying this addon to the FleetOne addons path:

1. restart the correct Odoo 19 Windows service;
2. Update Apps List;
3. install `fleetone_license` on a database where addons #1–#8 are installed;
4. create a Unit Vehicle License and a Permit;
5. verify Unit and Type become immutable after save;
6. activate, suspend, return, renew and cancel through permitted actions;
7. verify Officer versus Manager backend authorization;
8. verify Vehicle smart buttons and One2many Open buttons;
9. verify License Type is the same model/rows already supplied by addon #8;
10. verify Employee Evidence is read-only and opens canonical #8 records;
11. verify multi-company isolation;
12. run cron entry methods and check duplicate-safe activities;
13. execute prepared tests with the Odoo test runner;
14. perform upgrade test on a disposable database.

Do not label the addon runtime-complete until those checks produce real
evidence.

