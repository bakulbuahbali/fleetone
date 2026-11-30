# 19.0.1.4.1 — 25 November 2026

Perbaikan upgrade dari snapshot V2/V3: pre-migration menonaktifkan sementara hanya dua inherited view milik addon ini, snapshot XML dimuat pertama untuk mengganti arch lama yang memakai field driver tambahan, dan XML mengaktifkan kembali view snapshot/header. Post-migration memverifikasi view kembali aktif dan tidak lagi mereferensikan field yang dihapus. Tidak mengembalikan field Driver ketiga atau mengubah transaksi.

# 19.0.1.4.0 — 25 November 2026

Satu Assigned Driver pada form utama: `fleetone_driver_id`. Field snapshot driver tambahan dihapus. Selector current-driver lama di tab disembunyikan; `driver_id` tetap hidden sebagai Contact bridge bawaan Odoo. Seluruh informasi driver pada snapshot berasal dari Assigned Driver yang sama. Driver pada Trip hanya dipakai untuk pemeriksaan konflik, tidak mengganti driver yang ditampilkan. Driver mismatch memperlihatkan peringatan. Future Driver dan histori transaksi tetap milik workflow existing. Header foto V3 dan panel 9 + 9 dipertahankan.

# 19.0.1.3.0 — 25 November 2026

Header form utama mengikuti layout yang disepakati: informasi biru Vehicle 360 tetap di atas; foto kendaraan besar proporsional di kiri; Model, License Plate dan Tags di tengah; logo manufacturer di kanan. Panel Driver 9 / Vehicle 9 tetap di bawah. Memindahkan node field/title existing, menambahkan CSS scoped tanpa model atau query baru. Seluruh compute snapshot V2 tetap identik.

# 19.0.1.2.0 — 25 November 2026

Integrasi 9 informasi Driver + 9 informasi Vehicle pada addon Vehicle 360 Access existing. Tidak membuat addon baru. Input form utama lama dipindahkan sebagai node asli ke Vehicle & Driver Settings. Seluruh navigation method dan view Vehicle 360 existing dipertahankan. Field compute non-stored, tanpa sudo/write pada pembacaan; baca sumber secara batch, latest meter/gate memakai grouped query. Field snapshot tidak dipasang pada list/kanban.

Dependency Driver dan License/Certification dideklarasikan eksplisit; keduanya sudah ada dalam dependency closure versi 19.0.1.1.1, sehingga closure addon tidak bertambah.


# 19.0.1.1.0 — 29 Oktober 2026

FO-001: list foto tidak lagi editable tanpa gambar wajib; akses view lain tetap.

Validasi paket terbaru ada pada validation/STATIC_VALIDATION.json di root ZIP. Runtime Odoo belum dijalankan di lingkungan penyusunan.


