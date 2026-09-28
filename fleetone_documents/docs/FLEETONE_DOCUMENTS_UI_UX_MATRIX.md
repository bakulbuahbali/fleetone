# FleetOne Documents — UI/UX Matrix Per Model

| Model / extension | Form | List | Search | Enterprise operations |
|---|---:|---:|---:|---|
| `fleetone.document` | Yes | Yes | Yes | real statusbar; activate/expire/archive/cancel/reactivate; Upload, Link, Reassign, Refresh; smart Unit/Driver/Employee/version/file navigation; chatter |
| `fleetone.document.line` | Yes | Yes | Yes | Open File, Set Current, Activate/Archive; file metadata |
| `fleetone.document.type` | Yes | Yes | Yes | archive/activate, Documents smart button |
| `fleetone.document.tag` | Yes | Yes | Yes | archive/activate, Documents smart button |
| `fleetone.driver.document` compatibility | read-only | Yes | Yes | Open Canonical Document |
| `fleetone.driver.document.type` compatibility | read-only | Yes | Yes | Open Canonical Type |
| `fleet.vehicle` | inherited | inherited | inherited | Documents/Issues smart buttons, Documents tab, New Document, One2many row Open File |
| `fleetone.driver` | inherited | existing | existing | Documents/Issues smart buttons, Documents tab |
| `hr.employee` | inherited | existing | existing | Documents/Issues smart buttons, Documents tab |
| `fleetone.component.registry` | inherited | existing | existing | Documents/Issues smart buttons, Documents tab |
| `res.partner` | inherited | standard | standard | Documents/Issues smart buttons |
| Driver License/Certification/Medical/Training | inherited | existing | existing | Digital Documents smart button/body action; Medical typed bridge + evidence list |
| Unit License/Vehicle License/Permit | inherited | existing | existing | Digital Docs smart button + Add Digital Evidence |
| `stock.picking` | inherited | standard | standard | Documents/Issues smart buttons and tab |
| `res.config.settings` | inherited | n/a | n/a | document policy settings |

Abstract mixins and technical helpers are not given decorative menus.

