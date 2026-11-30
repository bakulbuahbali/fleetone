# FleetOne — Vehicle & Driver Operational Snapshot

Versi paket: V5 — terintegrasi addon existing — 25 November 2026  
Addon existing: `fleetone_vehicle_360_access` — `19.0.1.4.1`  
Target: Odoo 19 Community Edition, source `fleetone(2).zip` dan spesifikasi V1 25 November 2026.

## Perbaikan error upgrade pada V5

Paket V5 memperbaiki error `Field "fleetone_ops_driver_id" does not exist` saat upgrade, ketika view snapshot lama di database belum tergantikan sementara model baru sudah tidak mendefinisikan field tersebut.

Perbaikan menggunakan migration resmi addon: sementara menonaktifkan hanya dua view snapshot/header milik addon ini, memuat snapshot XML terbaru paling awal, mengaktifkan kembali kedua view melalui XML, lalu memverifikasi hasil sebelum upgrade selesai. Field Driver ketiga tidak dikembalikan. Tidak ada transaksi kendaraan/driver/trip/assignment yang diubah oleh migration.

### Langkah untuk error yang dilaporkan

1. Backup database + filestore dan folder addon existing.
2. **Stop service Odoo FleetOne** yang menjalankan `localhost:8070`.
3. Ganti folder `D:\projects\fleetone\fleetone_vehicle_360_access` dengan folder lengkap dari ZIP V5. **Folder `migrations/19.0.1.4.1` wajib ikut disalin**, jangan hanya menyalin models/views.
4. Start service Odoo FleetOne.
5. Apps → cari **FleetOne Vehicle 360 Access** → **Upgrade**.
6. Setelah sukses, Ctrl+F5 dan buka kembali Vehicle.

Jika percobaan V4 sebelumnya gagal, gunakan langkah yang sama: upgrade yang gagal normalnya tidak menyelesaikan perubahan versi addon, sehingga migration V5 akan menangani view versi yang masih tersimpan. Tidak perlu uninstall Vehicle 360 Access, membuat field tambahan manual, menghapus view lewat SQL Console, atau menimpa addon lain.

Hasil tetap: satu Assigned Driver `fleetone_driver_id`, native Contact bridge tersembunyi, panel Driver/Vehicle 9 + 9, foto kendaraan kiri besar, identitas tengah, logo manufacturer kanan, dan banner biru Vehicle 360 di atas.

## Hasil perubahan

Buka **Home Menu → FleetOne Master → Fleet Units → Vehicles → salah satu kendaraan**.

Bagian utama di atas notebook sekarang mempunyai dua kolom native Odoo:

| Driver Information — kiri, 9 baris | Vehicle Information — kanan, 9 baris |
|---|---|
| Assigned Driver | Vehicle Status |
| Driver Status | Last Odometer |
| Mobile / Work Phone | Gate Check-Out / Check-In |
| Driving License Class | Current Trip |
| Driving License Expiry | Current Location |
| Medical Fitness | Next Preventive Maintenance |
| Training & Certification | Open Defects / Repairs |
| Duty Hours Today | Document & Insurance Status |
| Safety Alerts | Fuel Efficiency |

Ringkasan readonly dan dihitung dari data sumber pada saat dibaca ulang. V5 menyatukan Assigned Driver pada satu field existing dan satu sumber perhitungan; header foto serta panel 9 + 9 dipertahankan. Native Odoo group mengatur dua kolom di desktop dan penyesuaian layar kecil. Foto, model, nomor polisi, identitas Unit, tombol, smart buttons, chatter, dan governance tetap digunakan.

## Susunan header final sesuai permintaan

Urutan tampilannya:

1. **Informasi biru Vehicle 360** existing tetap di atas, termasuk tombol Buka Vehicle 360.
2. Header kendaraan: **foto unit besar di kiri**, **Model, License Plate dan Tags di tengah**, **logo manufacturer di kanan**.
3. Panel **Driver Information 9 baris** dan **Vehicle Information 9 baris** di bawah header.
4. Notebook/tab detail existing di bawah panel.

Area foto unit sampai 320 × 240 px dengan `object-fit: contain`: foto kendaraan utuh, tidak dipotong atau diregangkan. Logo manufacturer sampai 112 × 112 px di kanan. Ukuran mengecil mengikuti ruang layar. Pada layar sempit, foto tetap di kiri dan logo di kanan pada baris pertama; identitas pindah ke baris berikutnya agar tetap terbaca.

Header menggunakan node dan field asli: `fleetone_image_1920` untuk foto unit, `image_128` untuk logo manufacturer, serta `model_id`, `license_plate`, `tag_ids` untuk identitas. Tidak menambahkan Unit ID pada bagian identitas tengah. Unit ID tetap tersedia pada struktur existing.

**Jika V2, V3 atau V4 integrated sudah dipasang:** backup folder addon, hentikan service, ganti folder `fleetone_vehicle_360_access` dengan versi V5, jalankan service, lalu **Upgrade FleetOne Vehicle 360 Access** dan Ctrl+F5. Tidak perlu uninstall addon existing atau mengisi ulang konfigurasi snapshot. Pastikan assets backend diperbarui agar CSS header baru terbaca. Jika browser masih memakai layout lama, coba sesi privat setelah upgrade berhasil.

## Ke mana field lama dipindahkan?

Field lama dipindahkan sebagai **node asli** melalui XML `position="move"`, sehingga widget, hak akses, domain dan readonly modifier existing ikut berpindah. Nama field dan data master tidak diganti.

| Isi utama sebelumnya | Lokasi sesudah pemasangan |
|---|---|
| Future driver, next assignment date, company; tambahan HR Fleet pada grup tersebut | Tab **Vehicle & Driver Settings**, grup Driver Planning & Company; selector current-driver duplikat disembunyikan |
| Category, order date, acquisition date, write-off date, VIN/chassis, odometer + unit + report button, manager, location, make vehicle available | Tab **Vehicle & Driver Settings**, grup Vehicle |
| Vehicle Properties | Tab **Vehicle & Driver Settings**, setelah grup lama |
| Current Driver FleetOne dan navigasi profile | Assigned Driver di panel atas menjadi satu-satunya selector current driver; tab **Driver** menyisakan detail/profile tanpa selector duplikat |
| FleetOne identity/responsibility, specifications, lifecycle, tax, warranty/insurance, tabs addon lain | Tab existing masing-masing tetap tersedia |

Perubahan digabung ke addon UI existing `fleetone_vehicle_360_access`. Paket berisi folder addon tersebut secara lengkap untuk menggantikan versi sebelumnya; tidak ada folder addon `fleetone_operational_snapshot` baru. View ringkasan priority 10000 dan view header priority 10010 berada setelah Driver guard 9000 / Vehicle 360 9999, sebelum SOLD governance 11000.

## Isi paket

- `fleetone_vehicle_360_access/`: addon existing lengkap, termasuk model Python, XML form, manifest, dan pengujian integrasi Odoo.
- `validation/test_rules.py`: unit test aturan bisnis tanpa server Odoo.
- `validation/test_provider.py`: unit test compute dengan data in-memory; bukan pengganti runtime Odoo.
- `validation/combined_form_minimum.xml` dan `combined_form_all_source.xml`: hasil validasi inheritance XML, bukan XML yang perlu diimpor manual.
- `validation/VALIDATION_REPORT.md`: hasil pemeriksaan dan batas pengujian.
- `views/vehicle_header_views.xml` dan `static/src/css/vehicle_header.css` di dalam addon: posisi serta ukuran header; asset dimuat melalui manifest.
- `FIELD_MAPPING_ID.md`: mapping 18 informasi ke field dan sumber yang aktif.
- `DRIVER_CONTRACT_ID.md`: satu Assigned Driver dan peran bridge/driver transaksi.

## Koreksi Driver V5 — satu current-driver pada form

| Field / konteks | Status V5 |
|---|---|
| `fleet.vehicle.fleetone_driver_id` | Satu-satunya Assigned Driver yang terlihat. Role manajemen dapat mengubahnya sesuai guard existing; pengguna lain readonly. |
| `fleetone_ops_driver_id` | Dihapus dari definisi model dan view paket. Tidak lagi dihitung atau dipakai sebagai sumber lain. |
| `fleet.vehicle.driver_id` | Tetap merupakan bridge Contact native Odoo (`res.partner`), tersembunyi pada form utama; bukan selector atau fallback driver kedua. |
| `fleetone.trip.driver_id` | Tetap merupakan driver transaksi Trip; tidak ditulis ulang. Pada snapshot dipakai untuk mendeteksi ketidaksesuaian terhadap Assigned Driver. |
| Future Driver | Tetap pengaturan rencana penugasan future pada workflow existing, bukan sumber current-driver snapshot. |

Selector current-driver lama di tab Driver dan Vehicle & Driver Settings disembunyikan, sehingga operator hanya melihat satu selector pada panel Driver Information di atas. Tidak ada pemilihan otomatis driver Trip yang mengubah arti data di delapan baris ringkasan lainnya.

**Upgrade dari V2/V3/V4:** cukup replace folder addon existing, restart service, Upgrade `fleetone_vehicle_360_access`, lalu Ctrl+F5. Tidak perlu uninstall addon existing. Field snapshot driver lama bersifat non-stored; V5 tidak memindahkan atau menulis data Driver/Contact/Trip. Detail kontrak ada pada `DRIVER_CONTRACT_ID.md`.

## Struktur addon dan performa

Fitur ini sekarang berada pada addon **FleetOne Vehicle 360 Access** yang sudah ada dalam source Anda. Seluruh method navigasi, relation-list view, section-form view dan Vehicle 360 hub existing dipertahankan. File ringkasan ditambahkan sebagai bagian internal addon tersebut, bukan modul installable baru.

Dua dependency langsung `fleetone_driver` dan `fleetone_license_cert` dideklarasikan karena field ringkasan memakainya. Keduanya sudah merupakan dependency transitif versi lama; pemeriksaan membuktikan dependency closure sebelum/sesudah tetap sama (41 nama termasuk dependency native). Tidak ada addon sumber tambahan yang ditarik oleh perubahan ini.

Jumlah addon bukan satu-satunya penentu kecepatan. Delapan belas ringkasan tetap memerlukan pembacaan transaksi saat form dibuka. Implementasi melakukan pembacaan per sumber secara batch; latest meter/odometer/gate diambil melalui grouping. Ringkasan non-stored tidak ditambahkan ke list/kanban. Tidak ada cron baru dan tidak ada klaim peningkatan performa tanpa benchmark database nyata. Compute predecessor, terutama PM, masih dapat menambah query miliknya sendiri.

## Pemasangan — paket V1 belum dipasang

1. Siapkan backup database dan filestore yang berpasangan. Gunakan database development untuk pemasangan dan UAT pertama.
2. Hentikan service Odoo FleetOne yang benar. Jika ada beberapa instalasi Odoo, gunakan service/config yang menjalankan database FleetOne.
3. Backup folder existing `fleetone_vehicle_360_access` sebelum penggantian.
4. Ekstrak paket V5 dan salin folder **`fleetone_vehicle_360_access`** lengkap ke parent addons FleetOne Anda, misalnya `D:\projects\fleetone\fleetone_vehicle_360_access`. Ganti folder versi sebelumnya. Jangan membuat folder bertingkat ganda.
5. Pastikan `D:\projects\fleetone` termasuk dalam `addons_path` konfigurasi service FleetOne.
6. Jalankan/restart service Odoo FleetOne.
7. Login administrator. Buka **Apps**, hapus filter **Apps** bawaan bila perlu, lalu cari `fleetone_vehicle_360_access` / **FleetOne Vehicle 360 Access**.
8. Klik **Upgrade** pada addon existing tersebut. Jika belum terlihat setelah pembaruan source, aktifkan Developer Mode lalu **Apps → Update Apps List → Update**.
9. Jika addon Vehicle 360 Access ternyata belum terpasang di database ini, install addon existing tersebut. Status instalasi database tidak dapat diketahui hanya dari ZIP source. Paket tetap tidak menciptakan nama addon baru.
10. Refresh penuh dengan **Ctrl+F5**. Buka **Home Menu → FleetOne Master → Fleet Units → Vehicles → salah satu unit**.
11. Periksa dua kolom baru dan tab pengaturan. Atur requirement SIM/sertifikasi sesuai bagian berikut.

**Gunakan paket V5 ini sebagai pengganti paket V1. Jangan install `fleetone_operational_snapshot` dari paket V1.**

## Jika addon V1 `fleetone_operational_snapshot` sudah terpasang

Urutan ini dikerjakan **sebelum menyalin kode V5** agar kepemilikan field/view tidak bertumpuk:

1. Dengan kode V1 masih tersedia, backup database + filestore serta folder addon existing.
2. Catat/ekspor dua pengaturan snapshot per unit jika sudah diisi: Driving License Type for Snapshot dan Required Training / Certification for Snapshot. Nilai konfigurasi milik addon V1 dapat terhapus ketika uninstall. Data transaksi driver/vehicle/trip/meter tetap milik addon sumber.
3. Di **Apps**, cari technical name `fleetone_operational_snapshot`, lalu **Uninstall** addon V1 tersebut. Pastikan yang dipilih hanya addon snapshot V1, bukan Vehicle, Driver, License/Certification atau Vehicle 360 Access.
4. Setelah uninstall berhasil, hentikan service Odoo. Pindahkan folder V1 di luar `addons_path` jika ingin menyimpannya sebagai arsip.
5. Salin folder `fleetone_vehicle_360_access` dari V5, restart service, lalu **Upgrade FleetOne Vehicle 360 Access** sesuai langkah di atas.
6. Isi kembali dua konfigurasi requirement yang telah dicatat, lalu Ctrl+F5 dan UAT.

Paket menyertakan preflight pada saat data XML di-load. Jika addon V1 masih installed atau sedang diproses, upgrade dihentikan dengan pesan yang meminta penyelesaian urutan di atas. Preflight hanya memeriksa status modul; tidak melakukan uninstall atau penghapusan otomatis.

## Dua pengaturan awal yang diperlukan

Agar ringkasan dapat menilai kesesuaian SIM dan sertifikasi per kendaraan, buka:

**Vehicle → Vehicle & Driver Settings → Snapshot Requirements (display only)**.

Dengan role **FleetOne Manager**:

1. Isi **Driving License Type for Snapshot** sesuai kelas SIM yang diperlukan unit, misalnya tipe yang Anda gunakan untuk SIM B II Umum. Pilih master yang benar, jangan menyamakan kelas berdasarkan nama model kendaraan semata.
2. Isi **Required Training / Certification for Snapshot** dengan tipe wajib yang relevan untuk unit/tugasnya. Setiap tipe memerlukan sertifikat aktif atau training selesai yang masih berlaku dengan tipe yang sama.
3. Simpan. Reload form untuk membaca ulang snapshot.

Kedua pengaturan tersebut hanya menentukan evaluasi panel. Validasi dispatch/assignment existing tetap menjadi pemilik aturan operasional. Tidak ada transisi/status workflow baru yang diaktifkan oleh addon ini.

Jika requirement belum diisi, panel menampilkan **Unknown — required class/types not set**. Ini disengaja: keberadaan satu SIM atau satu training tidak membuktikan seluruh persyaratan kendaraan sudah terpenuhi. Field pemilihan dapat memerlukan role License/Certification existing untuk membaca daftar master. Addon tidak menambah hak baca data privat.

## Makna ringkasan dan penyesuaian terhadap source terbaru

- **Assigned Driver:** hanya `fleet.vehicle.fleetone_driver_id` yang menjadi current driver pada UI dan sumber ringkasan driver. Phone, SIM, medical, training/certification, duty dan violations seluruhnya dibaca untuk ID driver yang sama. Driver dari Trip tidak pernah menjadi pengganti/fallback snapshot. Jika berbeda, Driver Status dan Current Trip menampilkan Conflict. Perubahan driver dilakukan oleh role manajemen melalui selector atas dan inverse/guard existing; pembacaan ringkasan tidak membuat assignment atau menulis ulang bridge/histori.
- **Driver Status:** Active master tidak otomatis Available/On Duty. On Duty hanya dari trip berjalan dengan actual start dan belum berakhir. Tanpa bukti duty aktif, status tetap Unknown.
- **Phone:** menggunakan `res.partner.phone` pada Contact resmi yang terhubung. Nomor darurat, alamat privat dan diagnosis medis tidak ditampilkan. Label menjadi Mobile / Work Phone karena source terbaru tidak menjamin field mobile terpisah.
- **SIM:** kelas dan tanggal habis berlaku dari record yang sama dan tipe yang sesuai. Renewal aktif didahulukan atas histori lama; izin yang belum effective tidak dianggap valid. Expiry wajib yang kosong ditandai tidak lengkap.
- **Medical Fitness:** hanya evaluasi `fit_for_duty`/`dot_physical`, bukan sekadar vision/drug screening. Hasil unfit/restricted tidak berubah menjadi fit karena ada tanggal valid.
- **Duty Hours Today:** interval trip aktual dan Time Tracker range yang disetujui, di-clip ke hari lokal company dan di-union agar overlap tidak dihitung dua kali. Vacation/sick dikecualikan. Payroll total tidak ditambahkan karena berisiko menghitung ulang waktu yang sama. Ditandai **recorded (partial)**; entry hours-only tidak dipaksa menjadi interval. Ini bukan penilaian istirahat/keselamatan lengkap.
- **Timezone:** hari operasional mengikuti timezone pada Contact perusahaan (`company_id.partner_id.tz`). Isi **Asia/Makassar** jika perusahaan menggunakan WITA. Bila kosong, fallback UTC ditampilkan secara eksplisit pada Duty Hours.
- **Vehicle Status:** Sold/Retired/Out of Service/Draft lebih kuat daripada trip. Critical finding dan RO unit-down ditampilkan. Active lifecycle tanpa pemeriksaan dispatch menyeluruh ditulis In Service, bukan klaim Available.
- **Odometer:** primary active meter dan latest posted reading menurut waktu, bukan MAX angka. Nilai nol yang mempunyai reading sah tetap terlihat. Physical reading dan lifetime setelah replacement dibedakan. Tanpa Meter Master yang dapat dipakai, native Odoo odometer menjadi fallback berlabel Odoo. Hour meter pada equipment memakai satuan h.
- **Gate:** memakai checkpoint actual out/in dengan timestamp dan odometer. Event dari trip cancelled tidak dipakai. Driver assignment start/stop tidak dianggap gate event.
- **Current Location:** GPS bertimestamp ditulis **Last known GPS**; placement transfer ditulis **Placement**; lokasi administratif ditulis **Base**. Tidak mengklaim live GPS dari transfer.
- **PM:** memakai threshold dan due-status engine PM existing. Prioritas tampilan: overdue, due, due-soon, not-due; dalam status yang sama kalender terdekat lebih dulu. Satuan mengikuti `service_distance_uom`; physical meter miles/km dikonversi untuk remaining. Tidak menjumlahkan km dan hari. Jumlah schedule lain tetap disebutkan dan detail lengkap tersedia di PM existing.
- **Repairs/defects:** repair order dan finding ditampilkan sebagai dua jumlah terpisah, bukan dijumlah menjadi total kasus. Finding yang sudah punya RO dapat muncul pada kedua kategori. Critical unresolved finding tetap terlihat; draft RO dan closed/cancelled RO tidak dihitung open.
- **Documents & Insurance:** dokumen memakai canonical `fleetone.unit.license`, sehingga facade kompatibilitas tidak dihitung dua kali. Status record dan expiry tampil, tetapi cakupan dokumen wajib per wilayah/tugas tidak diasumsikan lengkap: **required scope unverified**. Polis dan coverage unit sama-sama harus aktif dan mencakup tanggal hari ini. Missing dibedakan dari expired/valid coverage.
- **Fuel Efficiency:** source tidak mempunyai flag full-tank/full-to-full. Karena itu angka ditandai **30d ticket estimate**, bukan konsumsi full-to-full terverifikasi. Rasio berbobot total jarak / total volume memakai posted comparable tickets dengan validation valid, meter/fuel/UoM sama; kilometer/miles dan litre diverifikasi. Penggantian meter, campuran satuan atau data tidak cukup menghasilkan penjelasan, bukan 0 km/L palsu.
- **Hak akses:** data berasal dari scope yang boleh dibaca user. Hitungan ditandai **visible**. Tidak ada sudo atau pembukaan role otomatis dari addon ini. Restricted berbeda dari angka nol. Source opsional yang tidak ada atau kontraknya berubah ditampilkan Unknown.
- **Refresh:** reload form sesudah perubahan transaksi; panel tidak mengklaim pembaruan real-time antar-tab. Field non-stored tidak ditambahkan ke list/kanban, sehingga daftar tidak otomatis menghitung 18 fakta setiap baris.

## UAT setelah pemasangan

| Langkah | Hasil yang diperiksa |
|---|---|
| Buka unit normal di desktop | Driver kiri 9 baris, Vehicle kanan 9 baris, sebelum notebook |
| Buka tab Vehicle & Driver Settings | Seluruh input lama masih dapat digunakan sesuai hak akses |
| Buka form di layar kecil | Group stack dan nilai/label terbaca; cek layout aktual browser Anda |
| Unit tanpa driver/transaksi | Not Assigned / No Data / No Schedule / Unknown, tanpa valid palsu |
| Trip menggunakan driver berbeda | Driver trip ditampilkan dengan Conflict |
| Tambah posted meter/gate sesuai workflow | Reload menampilkan sumber terbaru, termasuk tanggal dan satuan |
| SIM expired / wrong class / required expiry kosong | Panel menyatakan expired/missing/unknown yang sesuai |
| Medical unfit atau screening-only | Tidak berubah menjadi Fit tanpa assessment fitness yang sesuai |
| Duty overlap/midnight | Interval dihitung sekali di hari lokal perusahaan |
| PM overdue atau replacement meter | Threshold, unit dan remaining diperiksa terhadap form PM |
| Repair closed / critical finding unresolved | RO closed keluar dari open; critical finding tetap ada sampai verified |
| Coverage insurance expired/missing | Status expired/missing sesuai record |
| Fuel parsial/campuran/meter berubah | Tetap estimate atau No Data/review; tidak diklaim full-to-full |
| Role terbatas / company lain | Restricted/visible scope; tidak membuka data tersembunyi |
| Unit SOLD | Form/list/kanban terbaca; perubahan master tetap diblokir existing governance |
| CRUD unit normal dan future-driver planning | Tetap berjalan di tab pengaturan sesuai policy existing |
| 60–200+ unit | Periksa waktu buka form nyata; jumlah query/waktu belum diukur pada DB Anda |

## Pengujian otomatis

Pemeriksaan source/XML, combined inheritance V5 serta struktur CSS header sudah dijalankan. 35 unit test aturan bisnis/adapter V4 dipertahankan tanpa perubahan kode model; 5 simulasi upgrade V5 lulus; hasil dan batas pengujian ada pada `validation/VALIDATION_REPORT.md`.

Untuk menjalankan 35 unit test standalone dari folder paket:

```bash
python3 -m unittest discover -s validation -p 'test_*.py' -v
```

Lingkungan pengujian memerlukan Python dengan `pytz`. Pemasangan Odoo sudah menyediakan dependency ini.

Pengujian registry/install/upgrade/live UI memerlukan instalasi Odoo 19 dan database development milik Anda. **Belum dijalankan dalam lingkungan pembuat paket ini.** Tiga Odoo TransactionCase disertakan dan dapat dijalankan melalui test runner Odoo dengan `--test-enable --test-tags /fleetone_vehicle_360_access --stop-after-init` saat install/update addon pada database development. Gunakan interpreter, odoo-bin dan odoo.conf dari service FleetOne Anda; hentikan service yang memakai konfigurasi/port tersebut selama CLI berjalan.

## Mengembalikan tampilan

Untuk mengembalikan susunan lama sambil mempertahankan konfigurasi addon, administrator dapat menonaktifkan inherited view **fleet.vehicle.form.operational.snapshot** melalui Settings → Technical → User Interface → Views. Refresh browser setelahnya. Jangan menonaktifkan view governance/Driver guard. Mengaktifkan kembali view snapshot mengembalikan dua kolom baru.

Untuk kembali ke versi lama secara penuh, gunakan backup folder dan database yang berpasangan. Jangan uninstall Vehicle 360 Access hanya untuk menyembunyikan snapshot, karena addon existing ini juga memiliki navigasi Vehicle 360. Untuk mengembalikan susunan form saja, nonaktifkan hanya view snapshot seperti langkah di atas. Pembacaan panel tidak membuat, mengubah atau menghapus transaksi sumber.
