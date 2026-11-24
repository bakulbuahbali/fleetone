# Matriks Cakupan Presentasi

50 kondisi memiliki resep insert. Empat kondisi sumber belum tersedia. Kondisi lain tetap fitur katalog bridge, tetapi paket ini belum memasukkan transaksi presentasinya.

`RECIPE_INCLUDED` = kode disertakan, bukan klaim telah dijalankan di Odoo Anda. `NO_INSERT_RECIPE` = belum diberi data oleh paket; bukan bukti fitur tidak ada.

| Kode | Kondisi | Model sumber | Status |
|---|---|---|---|
| FO-RMD-001 | Perpanjangan SIM | `fleetone.driver.license` | RECIPE_INCLUDED |
| FO-RMD-002 | Sertifikasi pengemudi/operator | `fleetone.driver.certification` | RECIPE_INCLUDED |
| FO-RMD-003 | Pemeriksaan kesehatan driver | `fleetone.driver.medical` | NO_INSERT_RECIPE |
| FO-RMD-004 | Pelatihan driver yang perlu diulang | `fleetone.driver.training` | NO_INSERT_RECIPE |
| FO-RMD-005 | Perpanjangan STNK | `fleetone.unit.license` | RECIPE_INCLUDED |
| FO-RMD-006 | Pajak kendaraan tahunan | `fleetone.unit.license` | RECIPE_INCLUDED |
| FO-RMD-007 | Uji berkala KIR | `fleetone.unit.license` | RECIPE_INCLUDED |
| FO-RMD-008 | Izin operasi/rute/izin khusus | `fleetone.unit.license` | RECIPE_INCLUDED |
| FO-RMD-009 | Lisensi karyawan selain driver | `fleetone.employee.license` | NO_INSERT_RECIPE |
| FO-RMD-010 | Review dokumen operasional | `fleetone.document` | NO_INSERT_RECIPE |
| FO-RMD-011 | Masa berlaku dokumen umum | `fleetone.document` | NO_INSERT_RECIPE |
| FO-RMD-012 | Dokumen wajib atau lampiran belum lengkap | `fleetone.document` | NO_INSERT_RECIPE |
| FO-RMD-013 | Ganti oli mesin | `fleetone.fluid.requirement` | RECIPE_INCLUDED |
| FO-RMD-014 | Ganti oli gardan/differential | `fleetone.fluid.requirement` | RECIPE_INCLUDED |
| FO-RMD-015 | Ganti oli transmisi manual/otomatis | `fleetone.fluid.requirement` | RECIPE_INCLUDED |
| FO-RMD-016 | Ganti pelumas final drive/transfer case | `fleetone.fluid.requirement` | RECIPE_INCLUDED |
| FO-RMD-017 | Servis oli hydraulic | `fleetone.fluid.requirement` | RECIPE_INCLUDED |
| FO-RMD-018 | Ganti minyak rem | `fleetone.fluid.requirement` | RECIPE_INCLUDED |
| FO-RMD-019 | Ganti coolant | `fleetone.fluid.requirement` | RECIPE_INCLUDED |
| FO-RMD-020 | Servis power steering fluid | `fleetone.fluid.requirement` | RECIPE_INCLUDED |
| FO-RMD-021 | Greasing/pelumasan titik servis | `fleetone.fluid.requirement` | RECIPE_INCLUDED |
| FO-RMD-022 | Kuantitas oli/cairan tidak wajar | `fleetone.fluid.ticket` | NO_INSERT_RECIPE |
| FO-RMD-023 | Ticket fluid belum divalidasi/di-post | `fleetone.fluid.ticket` | RECIPE_INCLUDED |
| FO-RMD-024 | Kebutuhan fluid belum punya baseline valid | `fleetone.fluid.requirement` | RECIPE_INCLUDED |
| FO-RMD-025 | Konsumsi BBM di luar rentang | `fleetone.fuel.ticket` | NO_INSERT_RECIPE |
| FO-RMD-026 | Fuel ticket belum di-post | `fleetone.fuel.ticket` | NO_INSERT_RECIPE |
| FO-RMD-027 | Penerimaan BBM belum diposting | `fleetone.fuel.tank.receipt` | NO_INSERT_RECIPE |
| FO-RMD-028 | Import transaksi BBM gagal | `fleetone.fuel.import.line` | NO_INSERT_RECIPE |
| FO-RMD-029 | Servis berkala umum | `fleetone.vehicle.pm.schedule` | RECIPE_INCLUDED |
| FO-RMD-030 | Penggantian oil filter | `fleetone.vehicle.pm.schedule` | RECIPE_INCLUDED |
| FO-RMD-031 | Penggantian fuel filter | `fleetone.vehicle.pm.schedule` | RECIPE_INCLUDED |
| FO-RMD-032 | Penggantian air filter | `fleetone.vehicle.pm.schedule` | RECIPE_INCLUDED |
| FO-RMD-033 | Timing belt/belt penggerak | `fleetone.vehicle.pm.schedule` | RECIPE_INCLUDED |
| FO-RMD-034 | Servis rem dan inspeksi kampas | `fleetone.vehicle.pm.schedule` | RECIPE_INCLUDED |
| FO-RMD-035 | Rotasi ban/spooring/balancing | `fleetone.vehicle.pm.schedule` | RECIPE_INCLUDED |
| FO-RMD-036 | PM perlu konfirmasi histori/meter | `fleetone.vehicle.pm.schedule` | RECIPE_INCLUDED |
| FO-RMD-037 | PM due tetapi belum mempunyai tindak lanjut | `fleetone.vehicle.pm.schedule` | RECIPE_INCLUDED |
| FO-RMD-038 | PM komponen individual | `fleetone.component.policy` | NO_INSERT_RECIPE |
| FO-RMD-039 | Garansi komponen akan habis | `fleetone.component.registry` | NO_INSERT_RECIPE |
| FO-RMD-040 | Komponen dalam perbaikan terlalu lama | `fleetone.component.service` | NO_INSERT_RECIPE |
| FO-RMD-041 | Warranty issue pada pekerjaan komponen | `fleetone.component.service` | NO_INSERT_RECIPE |
| FO-RMD-042 | Pemakaian komponen perlu review | `fleetone.component.registry` | NO_INSERT_RECIPE |
| FO-RMD-043 | Komponen belum siap ditelusuri | `fleetone.component.registry` | NO_INSERT_RECIPE |
| FO-RMD-044 | Garansi kendaraan standar/extended | `fleet.vehicle` | NO_INSERT_RECIPE |
| FO-RMD-045 | Tread depth mendekati batas minimum | `fleetone.tire` | RECIPE_INCLUDED |
| FO-RMD-046 | Ban mencapai umur pakai/jarak estimasi | `fleetone.tire` | NO_INSERT_RECIPE |
| FO-RMD-047 | Inspeksi ban terlambat | `fleetone.tire` | NO_INSERT_RECIPE |
| FO-RMD-048 | Temuan tekanan/kerusakan ban | `fleetone.tire.inspection` | NO_INSERT_RECIPE |
| FO-RMD-049 | Ban berada di vendor terlalu lama | `fleetone.tire` | NO_INSERT_RECIPE |
| FO-RMD-050 | Jumlah retread mencapai batas | `fleetone.tire` | NO_INSERT_RECIPE |
| FO-RMD-051 | Warranty ban mendekati habis | `fleetone.tire` | RECIPE_INCLUDED |
| FO-RMD-052 | Usia kalender ban perlu inspeksi | `fleetone.tire` | RECIPE_INCLUDED |
| FO-RMD-053 | RO terjadwal belum mulai | `fleetone.repair.order` | RECIPE_INCLUDED |
| FO-RMD-054 | RO melewati estimasi selesai | `fleetone.repair.order` | RECIPE_INCLUDED |
| FO-RMD-055 | RO menunggu parts/vendor terlalu lama | `fleetone.repair.order` | NO_INSERT_RECIPE |
| FO-RMD-056 | Janji selesai workshop terlewati | `fleetone.workshop.order` | NO_INSERT_RECIPE |
| FO-RMD-057 | QA workshop belum lulus | `fleetone.workshop.order` | NO_INSERT_RECIPE |
| FO-RMD-058 | Tickler/temuan inspeksi harus ditindaklanjuti | `fleetone.vehicle.tickler` | RECIPE_INCLUDED |
| FO-RMD-059 | Recall per unit belum selesai | `fleetone.recall.unit.line` | NO_INSERT_RECIPE |
| FO-RMD-060 | Review kampanye recall | `fleetone.recall.campaign` | NO_INSERT_RECIPE |
| FO-RMD-061 | Trip belum berangkat sesuai rencana | `fleetone.trip` | RECIPE_INCLUDED |
| FO-RMD-062 | Trip belum kembali/check-in | `fleetone.trip` | NO_INSERT_RECIPE |
| FO-RMD-063 | Check-out belum dilanjutkan In Transit | `fleetone.trip` | NO_INSERT_RECIPE |
| FO-RMD-064 | Sudah check-in tetapi belum Completed | `fleetone.trip` | NO_INSERT_RECIPE |
| FO-RMD-065 | Tiba/berangkat stop terlambat | `fleetone.trip.stop` | NO_INSERT_RECIPE |
| FO-RMD-066 | Bukti delivery/manifest belum lengkap | `fleetone.trip` | NO_INSERT_RECIPE |
| FO-RMD-067 | Inspeksi pre/post-trip belum lengkap | `fleetone.trip` | NO_INSERT_RECIPE |
| FO-RMD-068 | Biaya perjalanan menunggu persetujuan | `fleetone.trip.expense` | NO_INSERT_RECIPE |
| FO-RMD-069 | Assignment melewati SLA | `fleetone.assignment` | NO_INSERT_RECIPE |
| FO-RMD-070 | Driver/unit tidak layak untuk rencana Trip | `fleetone.trip` | NO_INSERT_RECIPE |
| FO-RMD-071 | Perpanjangan polis asuransi | `fleetone.insurance.policy` | RECIPE_INCLUDED |
| FO-RMD-072 | Coverage khusus berakhir lebih awal | `fleetone.insurance.policy.coverage` | RECIPE_INCLUDED |
| FO-RMD-073 | Pembayaran premi asuransi | `fleetone.insurance.premium` | RECIPE_INCLUDED |
| FO-RMD-074 | Klaim asuransi tidak bergerak | `fleetone.insurance.claim` | NO_INSERT_RECIPE |
| FO-RMD-075 | Perpanjangan kontrak operasional/sewa | `fleetone.contract` | RECIPE_INCLUDED |
| FO-RMD-076 | Perpanjangan kontrak vendor | `fleetone.vendor.contract` | RECIPE_INCLUDED |
| FO-RMD-077 | Kontrak Fleet bawaan Odoo kedaluwarsa | `fleet.vehicle.log.contract` | NO_INSERT_RECIPE |
| FO-RMD-078 | Denda pelanggaran belum dibayar | `fleetone.driver.violation` | NO_INSERT_RECIPE |
| FO-RMD-079 | Batas pengajuan banding pelanggaran | `fleetone.driver.violation` | NO_INSERT_RECIPE |
| FO-RMD-080 | Stok parts/filter/oli di bawah minimum | `fleetone.inventory.master` | NO_INSERT_RECIPE |
| FO-RMD-081 | Stok tangki BBM rendah/kritis | `fleetone.fuel.tank` | NO_INSERT_RECIPE |
| FO-RMD-082 | Pengadaan menunggu persetujuan terlalu lama | `purchase.order` | NO_INSERT_RECIPE |
| FO-RMD-083 | Parts/oli/ban pesanan belum diterima | `purchase.order.line` | NO_INSERT_RECIPE |
| FO-RMD-084 | Transfer gudang belum selesai | `fleetone.inventory.transfer` | NO_INSERT_RECIPE |
| FO-RMD-085 | Barang supplies belum dituntaskan | `fleetone.supplies.tx` | NO_INSERT_RECIPE |
| FO-RMD-086 | Harga/biaya pembelian perlu review | `fleetone.inventory.master` | NO_INSERT_RECIPE |
| FO-RMD-087 | Kalibrasi alat jatuh tempo | `fleetone.tool.inventory` | RECIPE_INCLUDED |
| FO-RMD-088 | Maintenance alat jatuh tempo | `fleetone.tool.inventory` | RECIPE_INCLUDED |
| FO-RMD-089 | Inspeksi alat berikutnya | `fleetone.tool.inventory` | NO_INSERT_RECIPE |
| FO-RMD-090 | Alat pinjaman belum dikembalikan | `fleetone.tool.assignment.line` | NO_INSERT_RECIPE |
| FO-RMD-091 | Masa berlaku tool kit | `fleetone.tool.kit` | NO_INSERT_RECIPE |
| FO-RMD-092 | Garansi alat akan habis | `fleetone.tool.inventory` | RECIPE_INCLUDED |
| FO-RMD-093 | Task compliance jatuh tempo | `fleetone.compliance.task` | RECIPE_INCLUDED |
| FO-RMD-094 | Temuan audit/CAPA lewat deadline | `fleetone.compliance.violation` | NO_INSERT_RECIPE |
| FO-RMD-095 | Jadwal audit belum dijalankan | `fleetone.compliance.audit` | RECIPE_INCLUDED |
| FO-RMD-096 | Sertifikat kepatuhan berakhir | `fleetone.compliance.certification` | NO_INSERT_RECIPE |
| FO-RMD-097 | Insiden belum ditangani/ditutup | `fleetone.compliance.incident` | NO_INSERT_RECIPE |
| FO-RMD-098 | Periode payroll menunggu validasi/penutupan | `fleetone.payroll.period` | RECIPE_INCLUDED |
| FO-RMD-099 | Jam kerja/time line belum lengkap | `fleetone.payroll.period` | NO_INSERT_RECIPE |
| FO-RMD-100 | Meter kendaraan lama tidak diperbarui | `fleetone.vehicle.meter` | NO_INSERT_RECIPE |
| FO-RMD-101 | Pembacaan meter anomali | `fleetone.vehicle.meter.line` | NO_INSERT_RECIPE |
| FO-RMD-102 | GPS/tracker offline | `fleetone.vehicle.tracker.device` | NO_INSERT_RECIPE |
| FO-RMD-103 | Garansi perangkat tracker berakhir | `fleetone.vehicle.tracker.device` | RECIPE_INCLUDED |
| FO-RMD-104 | Integrasi gagal/retry menumpuk | `fleetone.integration.event` | NO_INSERT_RECIPE |
| FO-RMD-105 | Sinkronisasi mobile tertunda | `fleetone.mobile.sync` | NO_INSERT_RECIPE |
| FO-RMD-106 | Laporan terjadwal gagal/terlambat | `fleetone.reporting.schedule` | NO_INSERT_RECIPE |
| FO-RMD-107 | Rule reminder gagal atau tidak berjalan | `fleetone.alert.rule` | NO_INSERT_RECIPE |
| FO-RMD-108 | Anomali billing/meter tracker history | `fleetone.tracker.history` | NO_INSERT_RECIPE |
| FO-RMD-109 | AlertOne/bridge/delivery tidak sehat | `alertone.alert.rule` | NO_INSERT_RECIPE |
| FO-RMD-110 | Cicilan loan/pembiayaan kendaraan | `BELUM_ADA` | SOURCE_GAP |
| FO-RMD-111 | Tagihan vendor/lease yang belum dibayar | `account.move` | NO_INSERT_RECIPE |
| FO-RMD-112 | Piutang pelanggan mendekati jatuh tempo | `account.move` | NO_INSERT_RECIPE |
| FO-RMD-113 | Tanggal pembayaran gaji | `BELUM_ADA` | SOURCE_GAP |
| FO-RMD-114 | Expiry batch oli/coolant/parts | `stock.lot` | NO_INSERT_RECIPE |
| FO-RMD-115 | Tenggat klaim warranty/RMA vendor | `BELUM_ADA` | SOURCE_GAP |
| FO-RMD-116 | Pajak/kewajiban fiskal perusahaan | `BELUM_ADA` | SOURCE_GAP |
| FO-RMD-117 | Kewajiban inspeksi belum dilakukan | `fleetone.inspection.task` | RECIPE_INCLUDED |
| FO-RMD-118 | Temuan inspeksi kritis / Safety Hold | `fleetone.vehicle.tickler` | RECIPE_INCLUDED |
| FO-RMD-119 | Hasil perbaikan menunggu verifikasi inspeksi | `fleetone.vehicle.tickler` | NO_INSERT_RECIPE |
| FO-RMD-120 | Penundaan temuan inspeksi mencapai batas review | `fleetone.vehicle.tickler` | RECIPE_INCLUDED |
| FO-RMD-121 | Draft inspeksi belum diposting | `fleetone.trip.inspection` | RECIPE_INCLUDED |
| FO-RMD-122 | Item inspeksi gagal tanpa tindak lanjut | `fleetone.trip.inspection` | NO_INSERT_RECIPE |
| FO-RMD-123 | Generator kewajiban inspeksi tertinggal | `fleetone.inspection.plan` | RECIPE_INCLUDED |
| FO-RMD-124 | Delivery AlertOne FleetOne gagal | `alertone.delivery` | NO_INSERT_RECIPE |
| FO-RMD-125 | Evaluator bridge gagal / tidak berhasil berjalan | `fleetone.alertone.binding` | NO_INSERT_RECIPE |
