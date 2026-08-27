# FleetOne Tool Inventory — Security Matrix

| Role | Tool master | Operational evidence | Immutable evidence | Categories | Lifecycle authority |
|---|---|---|---|---|---|
| Viewer | Read | Read | Read | Read | None |
| User | Create/edit governed data | Create/edit Draft inspections/calibrations/counts; post movement through method | Read | Read | Available/Maintenance and bounded operator actions |
| Auditor | Read | Read | Read | Read | None |
| Manager | Managed CRUD | Manage governed records | Read only | Manage | Lost/Recover/Retire/Reset; confirm counts |
| Administrator | Manager + FleetOne Admin | same | same | same | same |

Company record rules constrain all persistent operational/evidence models. Shared Tool Categories are readable when `company_id=False`. Backend methods remain authoritative even when a button is visible.
