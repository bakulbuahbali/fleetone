fleetone_mobile/
├── __init__.py
├── __manifest__.py
├── README.md
├── LICENSE
├── SECURITY.md
│
├── controllers/
│   ├── __init__.py
│   ├── mobile_api_auth.py           # Endpoint login/refresh, device bind/unbind, token revoke (JWT/CSRF safe)
│   ├── mobile_api_core.py           # REST/JSON-RPC untuk data inti: vehicle, driver, assignment, trip, checklist, RO
│   ├── mobile_api_tracking.py       # Endpoint kirim lokasi real-time, heartbeat, geofence hooks
│   ├── mobile_api_media.py          # Upload foto (BBM, odometer, insiden), streaming thumbnail
│   ├── mobile_api_offline.py        # Delta-sync (since), batch upsert, conflict resolution hints
│   ├── pwa.py                       # Service Worker, web manifest, routes PWA, caching strategies
│   └── portal_mobile.py             # Portal pages ringan (QR check-in, share tracking link, driver self-service)
│
├── models/
│   ├── __init__.py
│   ├── mobile_device.py             # Model perangkat (UUID, OS, push_token, status, policy, last_seen)
│   ├── mobile_session.py            # Session/token mgmt per device/user, rate-limit & revoke log
│   ├── mobile_sync_queue.py         # Antrian sync (outbox/inbox), replay & idempotency keys
│   ├── mobile_push.py               # Abstraksi push (FCM/APNs/web-push), payload templating
│   ├── mobile_attachment.py         # Metadata media dari mobile (tipe, link ke trip/RO, checksum)
│   ├── res_users_inherit.py         # Field untuk user mobile (pin, must_reset_pin, default_vehicle/driver)
│   ├── fleet_vehicle_inherit.py     # Hook mobile policies, current_odometer mobile-updated flag
│   ├── fleet_driver_inherit.py      # Link ke device & mobile status, photo_id
│   ├── fleet_trip_inherit.py        # Field & state dari mobile (start/end geo, proofs, signatures)
│   ├── fleet_assignment_inherit.py  # Check-in/out mobile, QR binding
│   ├── fleet_fuel_inherit.py        # Mobile fuel log: photo, geo, price slip
│   └── res_config_settings.py       # Konfigurasi: enable PWA, JWT secret, FCM key, geofence options
│
├── data/
│   ├── ir_cron.xml                  # Cron: purge sessions, retry push, sync reconciliation
│   ├── ir_param.xml                 # Default system params (token TTL, max payload, etc.)
│   ├── mail_template.xml            # Template email/sms untuk pairing device & alert anomali
│   ├── mobile_security_groups.xml   # Grup akses: Mobile User, Mobile Supervisor, Mobile Admin
│   ├── mobile_sequences.xml         # Sequence untuk attachment/sync batch
│   └── mobile_demo_data.xml         # (opsional) data demo perangkat & contoh pairing
│
├── security/
│   ├── ir.model.access.csv          # Hak akses model mobile_*
│   └── mobile_record_rules.xml      # Record rules: user hanya lihat data terkait dirinya/armadanya
│
├── views/
│   ├── menuitems.xml                # Menu backend: Mobile > Devices, Sessions, Push Logs, Sync Queue
│   ├── mobile_device_views.xml      # Kanban/list/form device (pair/unpair, push test, revoke)
│   ├── mobile_session_views.xml     # List/form sesi & audit
│   ├── mobile_sync_queue_views.xml  # Monitoring antrian, retry, dead-letter
│   ├── mobile_push_views.xml        # Log push & template configs
│   ├── res_config_settings_views.xml# Konfigurasi aplikasi mobile
│   ├── fleet_inherit_views.xml      # Smart buttons & badges “Updated via Mobile”
│   └── portal_templates.xml         # QWeb portal snippet (scan QR, tracking link)
│
├── report/
│   ├── __init__.py
│   ├── mobile_activity_report.py    # Python report (opsional) ringkasan aktivitas mobile
│   └── mobile_activity_report.xml   # Template QWeb PDF/HTML
│
├── wizards/
│   ├── __init__.py
│   ├── wizard_device_pairing.py     # Pair/unpair device via backend (QR/code)
│   └── wizard_push_test.py          # Kirim push uji ke device terpilih
│
├── static/
│   ├── description/
│   │   ├── index.html               # Halaman deskripsi modul (screenshot PWA, flow pairing)
│   │   └── icon.png
│   ├── src/
│   │   ├── js/
│   │   │   ├── sw.js               # Service Worker (cache-first untuk shell, network-first untuk data)
│   │   │   └── pwa_boot.js         # Registrasi SW, update prompt, add-to-home-screen
│   │   ├── css/
│   │   │   └── pwa.css
│   │   └── img/
│   │       ├── icons-192.png
│   │       ├── icons-512.png
│   │       └── placeholder.jpg
│   └── manifest/
│       └── webmanifest.json        # Web App Manifest (name, icons, start_url, display, theme_color)
│
├── tests/
│   ├── __init__.py
│   ├── test_mobile_api.py           # Test endpoint auth, sync, media
│   ├── test_push_flow.py            # Test push enqueue & delivery callbacks
│   └── test_record_rules.py         # Keamanan data per user/driver
│
├── demo/
│   └── demo_records.xml            # (opsional) Demo trip, assignment, device mapping
│
├── tools/
│   ├── __init__.py
│   ├── jwt.py                       # Util JWT/refresh, clock skew handling
│   └── geo.py                       # Util geofence, distance, speed anomaly detection
│
└── doc/
    ├── ARCHITECTURE.md              # Arsitektur PWA + API + Sync
    ├── API_REFERENCE.md             # Spesifikasi endpoint & payload
    └── MOBILE_POLICIES.md           # Kebijakan keamanan, MDM ringan, rate limit