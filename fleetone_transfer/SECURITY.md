
# FleetOne Transfer Security

FleetOne Transfer reuses the established FleetOne Inventory role chain rather than creating duplicate roles.

- Inventory Viewer: read-only transfer visibility.
- Inventory User: create/edit Draft documents and lines, check availability, mark Ready, and post/synchronize through controlled methods; no unlink.
- Inventory Auditor: read-only evidence.
- Inventory Manager: User capabilities plus controlled cancellation/reset and deletion of Draft/Cancelled records.

Company record rules restrict both transfer headers and lines to `company_ids`. UI invisibility is never the security boundary: backend methods require Inventory User/Manager roles, workflow state writes come from the inherited protected Inventory document mixin, posting-evidence fields reject direct RPC/import writes, Odoo Stock link fields reject uncontrolled writes, and posted Inventory Transaction rows remain immutable in `fleetone_inventory`.

The historical ACL external ID `access_fleetone_transfer_fleetone_transfer` is preserved but hardened from the unsafe old `base.group_user` full CRUD grant to the established FleetOne Inventory User role with no direct delete.

