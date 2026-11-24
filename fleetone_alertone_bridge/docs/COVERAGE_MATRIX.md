# Enterprise Completeness / Coverage Matrix

Baseline approved: 116 kebutuhan pada FleetOne_AlertOne_Daftar_Reminder_dan_Rencana_Integrasi_v1.md. Tambahan: 7 Digital Inspections + 2 kesehatan integrasi. Total 125 entri.

**121 definisi adapter konkret; 4 source gap diblokir.** Implemented tidak berarti binding otomatis aktif atau sudah lolos runtime. Semua binding memerlukan sumber/field/ACL nyata serta konfigurasi dan UAT.

| Code | Kebutuhan | Source | Adapter | Status kontrak | Scope tambahan | PIC |
|---|---|---|---|---|---|---|
| FO-RMD-001 | Perpanjangan SIM | fleetone.driver.license | date | Implemented; validate configuration / UAT | Optional selector; company required | HR/Driver Admin |
| FO-RMD-002 | Sertifikasi pengemudi/operator | fleetone.driver.certification | date | Implemented; validate configuration / UAT | Optional selector; company required | HR/Compliance |
| FO-RMD-003 | Pemeriksaan kesehatan driver | fleetone.driver.medical | medical | Implemented; validate configuration / UAT | Optional selector; company required | HR/Driver Admin |
| FO-RMD-004 | Pelatihan driver yang perlu diulang | fleetone.driver.training | date | Implemented; validate configuration / UAT | Optional selector; company required | HR/Training |
| FO-RMD-005 | Perpanjangan STNK | fleetone.unit.license | date | Implemented; validate configuration / UAT | Service Point / type / Repair Code required | Fleet Admin |
| FO-RMD-006 | Pajak kendaraan tahunan | fleetone.unit.license | date | Implemented; validate configuration / UAT | Service Point / type / Repair Code required | Fleet Admin/Finance |
| FO-RMD-007 | Uji berkala KIR | fleetone.unit.license | date | Implemented; validate configuration / UAT | Service Point / type / Repair Code required | Fleet Admin/Compliance |
| FO-RMD-008 | Izin operasi/rute/izin khusus | fleetone.unit.license | date | Implemented; validate configuration / UAT | Service Point / type / Repair Code required | Fleet Admin/Dispatch |
| FO-RMD-009 | Lisensi karyawan selain driver | fleetone.employee.license | date | Implemented; validate configuration / UAT | Optional selector; company required | HR/Compliance |
| FO-RMD-010 | Review dokumen operasional | fleetone.document | date | Implemented; validate configuration / UAT | Optional selector; company required | Document Controller |
| FO-RMD-011 | Masa berlaku dokumen umum | fleetone.document | date | Implemented; validate configuration / UAT | Optional selector; company required | Document Controller |
| FO-RMD-012 | Dokumen wajib atau lampiran belum lengkap | fleetone.document | condition | Implemented; validate configuration / UAT | Optional selector; company required | Document Controller |
| FO-RMD-013 | Ganti oli mesin | fleetone.fluid.requirement | status | Implemented; validate configuration / UAT | Service Point / type / Repair Code required | Maintenance Planner |
| FO-RMD-014 | Ganti oli gardan/differential | fleetone.fluid.requirement | status | Implemented; validate configuration / UAT | Service Point / type / Repair Code required | Maintenance Planner |
| FO-RMD-015 | Ganti oli transmisi manual/otomatis | fleetone.fluid.requirement | status | Implemented; validate configuration / UAT | Service Point / type / Repair Code required | Maintenance Planner |
| FO-RMD-016 | Ganti pelumas final drive/transfer case | fleetone.fluid.requirement | status | Implemented; validate configuration / UAT | Service Point / type / Repair Code required | Maintenance Planner |
| FO-RMD-017 | Servis oli hydraulic | fleetone.fluid.requirement | status | Implemented; validate configuration / UAT | Service Point / type / Repair Code required | Maintenance Planner |
| FO-RMD-018 | Ganti minyak rem | fleetone.fluid.requirement | status | Implemented; validate configuration / UAT | Service Point / type / Repair Code required | Maintenance Planner |
| FO-RMD-019 | Ganti coolant | fleetone.fluid.requirement | status | Implemented; validate configuration / UAT | Service Point / type / Repair Code required | Maintenance Planner |
| FO-RMD-020 | Servis power steering fluid | fleetone.fluid.requirement | status | Implemented; validate configuration / UAT | Service Point / type / Repair Code required | Maintenance Planner |
| FO-RMD-021 | Greasing/pelumasan titik servis | fleetone.fluid.requirement | status | Implemented; validate configuration / UAT | Service Point / type / Repair Code required | Workshop |
| FO-RMD-022 | Kuantitas oli/cairan tidak wajar | fleetone.fluid.ticket | condition | Implemented; validate configuration / UAT | Optional selector; company required | Workshop Supervisor |
| FO-RMD-023 | Ticket fluid belum divalidasi/di-post | fleetone.fluid.ticket | stale | Implemented; validate configuration / UAT | Optional selector; company required | Workshop/Admin |
| FO-RMD-024 | Kebutuhan fluid belum punya baseline valid | fleetone.fluid.requirement | condition | Implemented; validate configuration / UAT | Optional selector; company required | Maintenance Planner |
| FO-RMD-025 | Konsumsi BBM di luar rentang | fleetone.fuel.ticket | condition | Implemented; validate configuration / UAT | Optional selector; company required | Fuel Admin/Fleet Supervisor |
| FO-RMD-026 | Fuel ticket belum di-post | fleetone.fuel.ticket | stale | Implemented; validate configuration / UAT | Optional selector; company required | Fuel Admin |
| FO-RMD-027 | Penerimaan BBM belum diposting | fleetone.fuel.tank.receipt | stale | Implemented; validate configuration / UAT | Optional selector; company required | Warehouse/Fuel Admin |
| FO-RMD-028 | Import transaksi BBM gagal | fleetone.fuel.import.line | condition | Implemented; validate configuration / UAT | Optional selector; company required | Fuel Admin/IT |
| FO-RMD-029 | Servis berkala umum | fleetone.vehicle.pm.schedule | status | Implemented; validate configuration / UAT | Optional selector; company required | Maintenance Planner |
| FO-RMD-030 | Penggantian oil filter | fleetone.vehicle.pm.schedule | status | Implemented; validate configuration / UAT | Service Point / type / Repair Code required | Maintenance Planner |
| FO-RMD-031 | Penggantian fuel filter | fleetone.vehicle.pm.schedule | status | Implemented; validate configuration / UAT | Service Point / type / Repair Code required | Maintenance Planner |
| FO-RMD-032 | Penggantian air filter | fleetone.vehicle.pm.schedule | status | Implemented; validate configuration / UAT | Service Point / type / Repair Code required | Maintenance Planner |
| FO-RMD-033 | Timing belt/belt penggerak | fleetone.vehicle.pm.schedule | status | Implemented; validate configuration / UAT | Service Point / type / Repair Code required | Maintenance Planner |
| FO-RMD-034 | Servis rem dan inspeksi kampas | fleetone.vehicle.pm.schedule | status | Implemented; validate configuration / UAT | Service Point / type / Repair Code required | Workshop |
| FO-RMD-035 | Rotasi ban/spooring/balancing | fleetone.vehicle.pm.schedule | status | Implemented; validate configuration / UAT | Service Point / type / Repair Code required | Tire Technician |
| FO-RMD-036 | PM perlu konfirmasi histori/meter | fleetone.vehicle.pm.schedule | condition | Implemented; validate configuration / UAT | Optional selector; company required | Maintenance Planner |
| FO-RMD-037 | PM due tetapi belum mempunyai tindak lanjut | fleetone.vehicle.pm.schedule | condition | Implemented; validate configuration / UAT | Optional selector; company required | Maintenance Supervisor |
| FO-RMD-038 | PM komponen individual | fleetone.component.policy | status | Implemented; validate configuration / UAT | Optional selector; company required | Component Planner |
| FO-RMD-039 | Garansi komponen akan habis | fleetone.component.registry | component_warranty | Implemented; validate configuration / UAT | Optional selector; company required | Warranty Admin |
| FO-RMD-040 | Komponen dalam perbaikan terlalu lama | fleetone.component.service | stale | Implemented; validate configuration / UAT | Optional selector; company required | Component Planner |
| FO-RMD-041 | Warranty issue pada pekerjaan komponen | fleetone.component.service | condition | Implemented; validate configuration / UAT | Optional selector; company required | Warranty Admin |
| FO-RMD-042 | Pemakaian komponen perlu review | fleetone.component.registry | condition | Implemented; validate configuration / UAT | Optional selector; company required | Component Planner |
| FO-RMD-043 | Komponen belum siap ditelusuri | fleetone.component.registry | condition | Implemented; validate configuration / UAT | Optional selector; company required | Asset Admin |
| FO-RMD-044 | Garansi kendaraan standar/extended | fleet.vehicle | vehicle_warranty | Implemented; verify native registry | Optional selector; company required | Warranty Admin |
| FO-RMD-045 | Tread depth mendekati batas minimum | fleetone.tire | tread | Implemented; validate configuration / UAT | Optional selector; company required | Tire Supervisor |
| FO-RMD-046 | Ban mencapai umur pakai/jarak estimasi | fleetone.tire | tire_distance | Implemented; validate configuration / UAT | Optional selector; company required | Tire Planner |
| FO-RMD-047 | Inspeksi ban terlambat | fleetone.tire | stale | Implemented; validate configuration / UAT | Optional selector; company required | Tire Technician |
| FO-RMD-048 | Temuan tekanan/kerusakan ban | fleetone.tire.inspection | condition | Implemented; validate configuration / UAT | Optional selector; company required | Tire Supervisor |
| FO-RMD-049 | Ban berada di vendor terlalu lama | fleetone.tire | stale | Implemented; validate configuration / UAT | Optional selector; company required | Tire Planner |
| FO-RMD-050 | Jumlah retread mencapai batas | fleetone.tire | condition | Implemented; validate configuration / UAT | Optional selector; company required | Tire Supervisor |
| FO-RMD-051 | Warranty ban mendekati habis | fleetone.tire | date | Implemented; validate configuration / UAT | Optional selector; company required | Warranty Admin |
| FO-RMD-052 | Usia kalender ban perlu inspeksi | fleetone.tire | tire_calendar | Implemented; validate configuration / UAT | Optional selector; company required | Tire Supervisor |
| FO-RMD-053 | RO terjadwal belum mulai | fleetone.repair.order | stale | Implemented; validate configuration / UAT | Optional selector; company required | Workshop Coordinator |
| FO-RMD-054 | RO melewati estimasi selesai | fleetone.repair.order | date | Implemented; validate configuration / UAT | Optional selector; company required | Workshop Supervisor |
| FO-RMD-055 | RO menunggu parts/vendor terlalu lama | fleetone.repair.order | stale | Implemented; validate configuration / UAT | Optional selector; company required | Workshop/Purchasing |
| FO-RMD-056 | Janji selesai workshop terlewati | fleetone.workshop.order | date | Implemented; validate configuration / UAT | Optional selector; company required | Workshop Coordinator |
| FO-RMD-057 | QA workshop belum lulus | fleetone.workshop.order | condition | Implemented; validate configuration / UAT | Optional selector; company required | Workshop Supervisor |
| FO-RMD-058 | Tickler/temuan inspeksi harus ditindaklanjuti | fleetone.vehicle.tickler | date | Implemented; validate configuration / UAT | Optional selector; company required | Owner Temuan |
| FO-RMD-059 | Recall per unit belum selesai | fleetone.recall.unit.line | date | Implemented; validate configuration / UAT | Optional selector; company required | Maintenance Supervisor |
| FO-RMD-060 | Review kampanye recall | fleetone.recall.campaign | date | Implemented; validate configuration / UAT | Optional selector; company required | Recall Coordinator |
| FO-RMD-061 | Trip belum berangkat sesuai rencana | fleetone.trip | stale | Implemented; validate configuration / UAT | Optional selector; company required | Dispatcher |
| FO-RMD-062 | Trip belum kembali/check-in | fleetone.trip | stale | Implemented; validate configuration / UAT | Optional selector; company required | Dispatcher/Security |
| FO-RMD-063 | Check-out belum dilanjutkan In Transit | fleetone.trip | stale | Implemented; validate configuration / UAT | Optional selector; company required | Security/Dispatcher |
| FO-RMD-064 | Sudah check-in tetapi belum Completed | fleetone.trip | stale | Implemented; validate configuration / UAT | Optional selector; company required | Trip Manager |
| FO-RMD-065 | Tiba/berangkat stop terlambat | fleetone.trip.stop | trip_stop | Implemented; validate configuration / UAT | Optional selector; company required | Dispatcher |
| FO-RMD-066 | Bukti delivery/manifest belum lengkap | fleetone.trip | condition | Implemented; validate configuration / UAT | Optional selector; company required | Dispatcher/Admin |
| FO-RMD-067 | Inspeksi pre/post-trip belum lengkap | fleetone.trip | trip_inspection | Implemented; validate configuration / UAT | Optional selector; company required | Security/Workshop |
| FO-RMD-068 | Biaya perjalanan menunggu persetujuan | fleetone.trip.expense | stale | Implemented; validate configuration / UAT | Optional selector; company required | Trip Manager/Finance |
| FO-RMD-069 | Assignment melewati SLA | fleetone.assignment | date | Implemented; validate configuration / UAT | Optional selector; company required | Assignment Manager |
| FO-RMD-070 | Driver/unit tidak layak untuk rencana Trip | fleetone.trip | trip_readiness | Implemented; validate configuration / UAT | Optional selector; company required | Dispatcher/Compliance |
| FO-RMD-071 | Perpanjangan polis asuransi | fleetone.insurance.policy | date | Implemented; validate configuration / UAT | Optional selector; company required | Insurance Admin |
| FO-RMD-072 | Coverage khusus berakhir lebih awal | fleetone.insurance.policy.coverage | date | Implemented; validate configuration / UAT | Optional selector; company required | Insurance Admin |
| FO-RMD-073 | Pembayaran premi asuransi | fleetone.insurance.premium | date | Implemented; validate configuration / UAT | Optional selector; company required | Finance AP |
| FO-RMD-074 | Klaim asuransi tidak bergerak | fleetone.insurance.claim | stale | Implemented; validate configuration / UAT | Optional selector; company required | Insurance Admin |
| FO-RMD-075 | Perpanjangan kontrak operasional/sewa | fleetone.contract | date | Implemented; validate configuration / UAT | Optional selector; company required | Contract Admin |
| FO-RMD-076 | Perpanjangan kontrak vendor | fleetone.vendor.contract | date | Implemented; validate configuration / UAT | Optional selector; company required | Purchasing/Contract Admin |
| FO-RMD-077 | Kontrak Fleet bawaan Odoo kedaluwarsa | fleet.vehicle.log.contract | date | Implemented; verify native registry | Optional selector; company required | Fleet Manager |
| FO-RMD-078 | Denda pelanggaran belum dibayar | fleetone.driver.violation | date | Implemented; validate configuration / UAT | Optional selector; company required | Driver Admin/Finance |
| FO-RMD-079 | Batas pengajuan banding pelanggaran | fleetone.driver.violation | date | Implemented; validate configuration / UAT | Optional selector; company required | Driver Admin/Legal |
| FO-RMD-080 | Stok parts/filter/oli di bawah minimum | fleetone.inventory.master | condition | Implemented; validate configuration / UAT | Optional selector; company required | Warehouse/Purchasing |
| FO-RMD-081 | Stok tangki BBM rendah/kritis | fleetone.fuel.tank | status | Implemented; validate configuration / UAT | Optional selector; company required | Fuel Admin/Purchasing |
| FO-RMD-082 | Pengadaan menunggu persetujuan terlalu lama | purchase.order | stale | Implemented; verify native registry | Optional selector; company required | Purchasing Manager |
| FO-RMD-083 | Parts/oli/ban pesanan belum diterima | purchase.order.line | purchase_receipt | Implemented; verify native registry | Optional selector; company required | Purchasing/Warehouse |
| FO-RMD-084 | Transfer gudang belum selesai | fleetone.inventory.transfer | stale | Implemented; validate configuration / UAT | Optional selector; company required | Warehouse |
| FO-RMD-085 | Barang supplies belum dituntaskan | fleetone.supplies.tx | stale | Implemented; validate configuration / UAT | Optional selector; company required | Warehouse/Admin |
| FO-RMD-086 | Harga/biaya pembelian perlu review | fleetone.inventory.master | price_variance | Implemented; validate configuration / UAT | Optional selector; company required | Purchasing/Finance |
| FO-RMD-087 | Kalibrasi alat jatuh tempo | fleetone.tool.inventory | date | Implemented; validate configuration / UAT | Optional selector; company required | Tool Custodian/QA |
| FO-RMD-088 | Maintenance alat jatuh tempo | fleetone.tool.inventory | date | Implemented; validate configuration / UAT | Optional selector; company required | Tool Custodian |
| FO-RMD-089 | Inspeksi alat berikutnya | fleetone.tool.inventory | date | Implemented; validate configuration / UAT | Optional selector; company required | Tool Custodian |
| FO-RMD-090 | Alat pinjaman belum dikembalikan | fleetone.tool.assignment.line | date | Implemented; validate configuration / UAT | Optional selector; company required | Tool Custodian/Peminjam |
| FO-RMD-091 | Masa berlaku tool kit | fleetone.tool.kit | kit_readiness | Implemented; validate configuration / UAT | Optional selector; company required | Tool Custodian |
| FO-RMD-092 | Garansi alat akan habis | fleetone.tool.inventory | date | Implemented; validate configuration / UAT | Optional selector; company required | Tool Custodian/Warranty Admin |
| FO-RMD-093 | Task compliance jatuh tempo | fleetone.compliance.task | date | Implemented; validate configuration / UAT | Optional selector; company required | Assigned Compliance Officer |
| FO-RMD-094 | Temuan audit/CAPA lewat deadline | fleetone.compliance.violation | date | Implemented; validate configuration / UAT | Optional selector; company required | Owner Temuan/Compliance |
| FO-RMD-095 | Jadwal audit belum dijalankan | fleetone.compliance.audit | date | Implemented; validate configuration / UAT | Optional selector; company required | Lead Auditor |
| FO-RMD-096 | Sertifikat kepatuhan berakhir | fleetone.compliance.certification | date | Implemented; validate configuration / UAT | Optional selector; company required | Compliance |
| FO-RMD-097 | Insiden belum ditangani/ditutup | fleetone.compliance.incident | stale | Implemented; validate configuration / UAT | Optional selector; company required | Safety/Compliance |
| FO-RMD-098 | Periode payroll menunggu validasi/penutupan | fleetone.payroll.period | date | Implemented; validate configuration / UAT | Optional selector; company required | Payroll Admin |
| FO-RMD-099 | Jam kerja/time line belum lengkap | fleetone.payroll.period | condition | Implemented; validate configuration / UAT | Optional selector; company required | Payroll/Workshop |
| FO-RMD-100 | Meter kendaraan lama tidak diperbarui | fleetone.vehicle.meter | stale | Implemented; validate configuration / UAT | Optional selector; company required | Fleet Admin/Dispatcher |
| FO-RMD-101 | Pembacaan meter anomali | fleetone.vehicle.meter.line | condition | Implemented; validate configuration / UAT | Optional selector; company required | Fleet Admin |
| FO-RMD-102 | GPS/tracker offline | fleetone.vehicle.tracker.device | stale | Implemented; validate configuration / UAT | Optional selector; company required | Dispatcher/IT |
| FO-RMD-103 | Garansi perangkat tracker berakhir | fleetone.vehicle.tracker.device | date | Implemented; validate configuration / UAT | Optional selector; company required | IT/Warranty Admin |
| FO-RMD-104 | Integrasi gagal/retry menumpuk | fleetone.integration.event | condition | Implemented; validate configuration / UAT | Optional selector; company required | IT Integration |
| FO-RMD-105 | Sinkronisasi mobile tertunda | fleetone.mobile.sync | stale | Implemented; validate configuration / UAT | Optional selector; company required | IT/Mobile Admin |
| FO-RMD-106 | Laporan terjadwal gagal/terlambat | fleetone.reporting.schedule | stale | Implemented; validate configuration / UAT | Optional selector; company required | Reporting Admin |
| FO-RMD-107 | Rule reminder gagal atau tidak berjalan | fleetone.alert.rule | legacy_health | Implemented; validate configuration / UAT | Optional selector; company required | IT/Alert Supervisor |
| FO-RMD-108 | Anomali billing/meter tracker history | fleetone.tracker.history | status | Implemented; validate configuration / UAT | Optional selector; company required | Fleet Admin/Contract Admin |
| FO-RMD-109 | AlertOne/bridge/delivery tidak sehat | alertone.alert.rule | system_health | Implemented; validate configuration / UAT | Optional selector; company required | IT/Alert Supervisor |
| FO-RMD-110 | Cicilan loan/pembiayaan kendaraan | BELUM_ADA | source_gap | BLOCKED — owner source absent | Optional selector; company required | Finance/Treasury |
| FO-RMD-111 | Tagihan vendor/lease yang belum dibayar | account.move | date | Implemented; verify native registry | Optional selector; company required | Finance AP |
| FO-RMD-112 | Piutang pelanggan mendekati jatuh tempo | account.move | date | Implemented; verify native registry | Optional selector; company required | Finance AR |
| FO-RMD-113 | Tanggal pembayaran gaji | BELUM_ADA | source_gap | BLOCKED — owner source absent | Optional selector; company required | Payroll/Finance |
| FO-RMD-114 | Expiry batch oli/coolant/parts | stock.lot | date | Implemented; verify native registry | Optional selector; company required | Warehouse |
| FO-RMD-115 | Tenggat klaim warranty/RMA vendor | BELUM_ADA | source_gap | BLOCKED — owner source absent | Optional selector; company required | Warranty Admin/Purchasing |
| FO-RMD-116 | Pajak/kewajiban fiskal perusahaan | BELUM_ADA | source_gap | BLOCKED — owner source absent | Optional selector; company required | Finance Tax |
| FO-RMD-117 | Kewajiban inspeksi belum dilakukan | fleetone.inspection.task | date | Implemented; validate configuration / UAT | Optional selector; company required | Fleet / Inspection Supervisor |
| FO-RMD-118 | Temuan inspeksi kritis / Safety Hold | fleetone.vehicle.tickler | condition | Implemented; validate configuration / UAT | Optional selector; company required | Fleet / Inspection Supervisor |
| FO-RMD-119 | Hasil perbaikan menunggu verifikasi inspeksi | fleetone.vehicle.tickler | stale | Implemented; validate configuration / UAT | Optional selector; company required | Fleet / Inspection Supervisor |
| FO-RMD-120 | Penundaan temuan inspeksi mencapai batas review | fleetone.vehicle.tickler | date | Implemented; validate configuration / UAT | Optional selector; company required | Fleet / Inspection Supervisor |
| FO-RMD-121 | Draft inspeksi belum diposting | fleetone.trip.inspection | stale | Implemented; validate configuration / UAT | Optional selector; company required | Fleet / Inspection Supervisor |
| FO-RMD-122 | Item inspeksi gagal tanpa tindak lanjut | fleetone.trip.inspection | inspection_followup | Implemented; validate configuration / UAT | Optional selector; company required | Fleet / Inspection Supervisor |
| FO-RMD-123 | Generator kewajiban inspeksi tertinggal | fleetone.inspection.plan | stale | Implemented; validate configuration / UAT | Optional selector; company required | Fleet / Inspection Supervisor |
| FO-RMD-124 | Delivery AlertOne FleetOne gagal | alertone.delivery | delivery_health | Implemented; validate configuration / UAT | Optional selector; company required | IT / Alert Supervisor |
| FO-RMD-125 | Evaluator bridge gagal / tidak berhasil berjalan | fleetone.alertone.binding | stale | Implemented; validate configuration / UAT | Optional selector; company required | IT / Alert Supervisor |

## Batas yang tidak disembunyikan

- 110/113/115/116 tidak dapat diaktifkan tanpa model owner dan pemetaan yang direview pada pengembangan berikutnya.
- 111/112 memerlukan Accounting; 114 memerlukan field expiry lot. Native fields lain diverifikasi oleh Validate pada registry.
- Satuan PM/Fluid berasal dari owner. Margin numeric warranty/ban tidak mengganti interval maintenance.
- Selektor kategori dan review overlap pengingat lama adalah prasyarat aktivasi.
- Timestamp write_date pada beberapa SLA adalah proksi perubahan terakhir, bukan waktu murni masuk stage.
- 109/124/125 bersama-sama memberi indikator kesehatan; tidak menggantikan monitoring server/SMTP eksternal.
- Tidak ada janji semua kondisi aktif otomatis setelah Install; deployment acceptance menunggu UAT.
