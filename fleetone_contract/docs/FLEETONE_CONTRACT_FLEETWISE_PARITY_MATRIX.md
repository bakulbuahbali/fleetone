
# FleetOne Contract — FleetWise V6 Parity

FleetWise V6 uses a Contract Code Table and associates Contract Code with Unit
Master. FleetOne adapts that behavior relationally: `fleetone.contract` owns a
stable `contract_code`; `fleetone.contract.vehicle` owns time-bounded coverage;
and `fleet.vehicle` exposes its current Primary Contract/Contract Code.

The build extends that source intent with the #32 FleetOne design scope:
operational agreements, rental/lease, SLA, commercial terms, renewal/expiry and
cross-module usage evidence. Tracker “Should Have Earned” evidence remains
owned by Tracker and is linked rather than reimplemented.

