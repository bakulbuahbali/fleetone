
# FleetOne Tire Management — Odoo 19 Community

`fleetone_tire` is FleetOne addon #19. It implements FleetWise-style serialized Tire lifecycle management on top of the completed FleetOne Unit, Meter, Inventory, Fuel, Vendor and Purchase contracts without creating a second vehicle, product, purchase or stock engine.

## Functional ownership

FleetWise Version 6 defines a unique Tire ID (up to 15 characters), Tire Definition, Tire Manufacturer, Tire Location/position, mounted mileage, purchase statistics, anticipated versus actual mileage, tread-depth life analysis, Tire Flat cost history and Tire Retread cost history. This addon owns those contracts.

Odoo Stock remains the physical bulk quantity authority for purchased Tire parts. `fleetone.tire` is a serialized lifecycle registry. Creating, mounting, rotating, transferring or scrapping a Tire record never directly writes `stock.quant`. Serialized Tire records may be created from quantities already received on a FleetOne Purchase Order line; that action records procurement evidence but does not receive the goods again. When FleetOne Purchase receipt evidence is available, Tire acquisition cost uses the actual posted receipt unit cost in company currency rather than blindly copying the PO price.

## Tire lifecycle

A Tire starts in **Inventory / Spare**, may be **Mounted** on a FleetOne Unit and mounted Tire Location, and may end as **Scrapped**. Movement is executed only through controlled Mount / Dismount / Rotate / Transfer / Scrap workflows. Movement history is immutable.

Only one Tire can occupy a Unit + mounted Tire Location at a time. A stored mounted-slot key plus deferred database uniqueness protects that rule against concurrent writes, while rotation can atomically exchange two occupied positions. Non-mounted locations support inventory, spare, repair/retread and other controlled contexts.

## Mileage and tread evidence

Only mounted Tire Locations collect distance. FleetOne Meter is the mileage authority. The addon checkpoints `fleetone.vehicle.meter.current_effective_value`, preserving lifetime continuity across physical meter replacement. Posted Fuel Tickets already create authoritative Meter evidence, therefore their posted readings automatically contribute Tire distance through the Meter hook.

Standard Duplicate creates a clean Inventory/Spare Tire and deliberately strips mount, mileage, purchase, history and scrap evidence so lifecycle records cannot be cloned accidentally.

Tire life combines anticipated distance and tread evidence. Statistics include actual distance, remaining distance estimate, tread use, remaining-life estimate, purchase/flat/retread lifecycle cost and cost per distance unit.

## Enterprise operations

The Tire form provides real workflow actions, a statusbar, lifecycle smart buttons, procurement/unit/stock navigation, body buttons, embedded history with One2many row actions, printable lifecycle card and barcode label. Unit forms expose mounted Tires and a bulk Tire inspection workflow. Purchase lines can create serialized Tires only from received Tire-part quantities. Vendors, Parts and Fuel Tickets expose relevant Tire navigation. Posted Flat and Retread events also append service evidence to the predecessor Vendor History contract. Tire Lifecycle Analysis is available as dedicated Pivot/Graph reporting inside this addon.

## Security

Dedicated Tire Viewer, User, Auditor and Manager roles are enforced with ACLs, record rules and backend method checks. UI visibility is not a security boundary. Tire code masters are Manager-owned; posted flat/retread/inspection evidence and Tire movement history are immutable.

## Validation status

This package has source/static validation and prepared Odoo tests. It has **not** been installed or executed by ChatGPT on the user's Windows Odoo runtime. `SOURCE_READY_FOR_WINDOWS_INSTALL_TEST: YES` does not mean runtime PASS.

