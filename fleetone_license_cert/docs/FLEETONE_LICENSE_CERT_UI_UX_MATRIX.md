# FleetOne License & Certification — UI/UX Matrix

| Model / extension | List | Search | Form | Enterprise actions |
|---|---:|---:|---:|---|
| `fleetone.license.type` | YES | YES | YES | Smart button to Driver Licenses; compliance defaults. |
| `fleetone.certification.type` | YES | YES | YES | Smart button to certification records; default outcome/provider policy. |
| `fleetone.driver.license` | YES | YES | YES | Lifecycle statusbar; Activate/Suspend/Renew/Expire/Cancel; attachments; receive document; review activity; Driver/Employee smart buttons. |
| `fleetone.driver.certification` | YES | YES | YES | Lifecycle statusbar; Pass/Pending/Fail; Renew; document/activity actions; Driver/Employee/Attachment smart buttons. |
| `fleetone.driver.medical` | YES | YES | YES | Result statusbar; Fit/Restricted/Unfit/Pending; Driver/Primary Evidence smart buttons. |
| `fleetone.driver.training` | YES | YES | YES | Draft/Completed/Cancelled statusbar; completion/reset/cancel; evidence; Driver smart button. |
| `fleetone.driver` | inherited | inherited + compliance filters | inherited | Four compliance smart buttons, overview, body quick actions, four One2many evidence sections with row Open buttons. |
| `hr.employee` | native | native | inherited | License/Certification/Medical/Training smart navigation and compliance tab. |
| `res.partner` | native | native | inherited | Role administration and related License/Certification smart navigation. |
| `res.config.settings` | n/a | n/a | inherited | Reminder, attachment-before-activation and activity scheduling settings. |
| Renewal wizard | n/a | n/a | modal | New reference, validity dates, mandatory audit reason, Confirm Renewal. |

