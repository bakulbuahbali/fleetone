


# FleetOne Fuel — Baseline Reconciliation

The current active original Fuel addon is a scaffold: generic commented controller/demo/views/model plus a detailed production-plan document. The manifest summary already identifies draft/posted Fuel Tickets, MPG/GPH validation, tank balance and vehicle cost posting as the intended domain.

The completed predecessor `fleetone_fluid` explicitly moved Tank Code, Pump Code, Fuel Pump Interface, Update Tank WAC and MPG/GPH fuel anomaly behavior to named owner #15. This build reclaims those contracts without reverse dependencies.

The historical FleetWise Fluid Tables combine fuel and other liquids. FleetOne's published development order deliberately separates #14 non-fuel Fluid from #15 Fuel. Consequently Fuel does not duplicate `fleetone.fluid.type`, `fleetone.fluid.ticket` or Fluid recovery; it implements fuel-specific masters/tickets and reuses shared predecessor owners.

Odoo Stock replaces a parallel tank quantity table: Fuel Tank maps to a stockable FleetOne Part and an enabled internal stock location. Update Tank becomes a real incoming Stock receipt, and ticket issue/reversal becomes real Stock movement. FleetOne Inventory remains the policy/WAC/ledger owner.
