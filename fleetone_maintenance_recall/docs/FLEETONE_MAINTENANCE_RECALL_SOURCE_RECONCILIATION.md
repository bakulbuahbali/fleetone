# Source Reconciliation

The active latest `fleetone_maintenance_recall` source is tutorial scaffold, while `fleetone_recall` is now the mature canonical owner implementing the actual FleetWise Recall Campaign contract. Recreating the old scaffold as another campaign engine would violate model ownership. The corrected design therefore keeps the supplemental addon name for compatibility, preserves its historical ACL external ID safely, and gives it a non-conflicting enterprise purpose: maintenance execution review/checkpoint governance over canonical Recall evidence.
