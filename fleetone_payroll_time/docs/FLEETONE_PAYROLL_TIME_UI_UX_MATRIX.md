# FleetOne Payroll Time — UI/UX Matrix

| Model | Search | List | Form | Analytics / Calendar | Enterprise actions |
|---|---|---|---|---|---|
| Payroll Period | Yes | Totals/status/owner | Statusbar + smart/body buttons + sign-off | Kanban + Calendar | Import, Refresh Productivity, Validate, Back to Draft, Close, PDF |
| Payroll Time Line | Yes | Hours/cost sums + provenance | Payroll hours/cost + operational context | Pivot + Graph | Open Driver/Unit/RO/Trip/Assignment |
| Driver Time Tracker | Yes | Hours sum + workflow badges | Statusbar + duration modes + reason | Calendar + Pivot + Graph | Confirm, Approve, Cancel, Reset, Driver/Period |
| Payroll Reason | Yes | Code/type/company | Manager-maintained | — | Archive-safe maintenance |
| Productivity Snapshot | Yes | Payroll/RO/non-repair/unaccounted/productivity | Read-only evidence review | Pivot + Graph | Payroll entries, RO Labor, Time Tracker, Trips, Driver |
| Payroll Audit Event | Yes | Timestamp/type/user/message | Read-only | — | Open Period |
| Import Wizard | N/A | N/A | Modal | N/A | CSV/XLSX import |
| Close Wizard | N/A | N/A | Modal | N/A | Required sign-off and close |
| Productivity Wizard | N/A | N/A | Modal | N/A | Refresh/open/print scoped analysis |

One2many rows on Payroll Period expose contextual action buttons instead of forcing users to leave the form and manually search related records. Buttons remain subject to backend authorization.

