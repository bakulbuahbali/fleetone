
# Legacy / Backup Migration Notes

Files whose basename begins with `0` are backup material and are excluded from the corrected active addon. They must not be copied into the runtime source tree as active Python/XML/manifest files.

The previous `__manifest__.py` and folder-structure scaffold described a vehicle-transfer workflow. Authoritative FleetOne ordering and FleetWise Inventory documentation instead assign addon #16 to Transfer Inventory Transaction. No database migration for a previous persistent `fleetone_transfer.fleetone_transfer` model is provided because the active model file contained only commented tutorial code and therefore created no model/table.

If an external customization created records under a nonstandard transfer model, treat that as a separate migration project; do not silently coerce vehicle movement data into inventory transfers.

