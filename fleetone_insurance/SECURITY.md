# FleetOne Insurance Security

UI visibility is convenience, never authorization. ACLs, record rules and Python workflow guards are authoritative.

- **Insurance Viewer**: read policies, claims, coverage, premiums, endorsements and evidence.
- **Insurance User**: create/edit governed Draft operational records and use claim/endorsement wizards.
- **Claims Adjuster**: survey, assess and approve/reject claim evidence within backend guards.
- **Insurance Auditor**: read operational and immutable evidence without mutation authority.
- **Insurance Manager**: policy lifecycle, endorsement approval/apply, settlement evidence and configuration.
- **Insurance Administrator**: Manager plus FleetOne administrative scope.

Policy/Claim lifecycle fields and immutable audit events cannot be forged through ordinary RPC/import. Internal evidence uses a module-private non-serializable object token. Record rules limit persistent Insurance records to allowed companies. Cross-model summary synchronization is narrow and never used to bypass authorization or rewrite predecessor ownership.

