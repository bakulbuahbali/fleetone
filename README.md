# FleetOne – Urutan Pengembangan Addon (Odoo 19 CE)

Dokumen ini mendefinisikan **urutan pengembangan 40 addon FleetOne** secara kronologis,
berdasarkan **dependensi teknis dan logika bisnis** antar modul.

Urutan ini dirancang agar:
- Instalasi addon berjalan **tanpa konflik dependensi**
- Fondasi data kuat sebelum modul operasional dibangun
- Modul analitik, integrasi, dan AI berada di lapisan akhir
- Cocok untuk **project enterprise berskala besar**

---

## 1. Fondasi Inti (Core Foundation)

1. **fleetone_base**  
   Fondasi seluruh sistem FleetOne.  
   Berisi master reference, mixin, sequence, company context, dan common utilities.

2. **fleetone_security**  
   Manajemen user, grup keamanan, hak akses, rule, dan audit dasar.

3. **fleetone_vendor**  
   Master vendor, customer, terms, dan tax reference.

4. **fleetone_cost**  
   Klasifikasi biaya dan cost code untuk seluruh modul operasional.

---

## 2. Master Armada & SDM

5. **fleetone_vehicle**  
   Master kendaraan / unit armada, spesifikasi, status, dan lifecycle dasar.

6. **fleetone_component**  
   Komponen utama kendaraan (engine, transmission, axle, dll).

**\/ DIPINDAHKAN urutannya \/**
9. **fleetone_license**  
   Lisensi dan perizinan kendaraan (STNK, fuel permit, pajak jalan).

**\/ DIPINDAHKAN urutannya \/**
10. **fleetone_documents**  
    Dokumen digital kendaraan dan driver (PDF, kontrak, polis).

7. **fleetone_driver**  
   Master pengemudi / pegawai operasional armada.

8. **fleetone_license_cert**  
   Lisensi dan sertifikasi pengemudi (SIM, medical check, drug test).

---

## 3. Tracking & Metering

11. **fleetone_tracker**  
    Tracking lokasi unit dan histori perpindahan.

12. **fleetone_meter**  
    Odometer, hour-meter, penggantian meter, dan histori meter.

---

## 4. Inventory & Logistik

13. **fleetone_inventory**  
    Inventori sparepart multi lokasi dan multi gudang.

14. **fleetone_fluid**  
    Catatan konsumsi cairan (oli, coolant, hydraulic) dan validasi model.

15. **fleetone_fuel**  
    Manajemen BBM, tank, pompa, MPG/GPH, dan anomali konsumsi.

16. **fleetone_transfer**  
    Transfer inventory antar lokasi.

17. **fleetone_supplies**  
    Pengeluaran barang langsung ke pegawai (non repair).

18. **fleetone_purchase**  
    Pembelian sparepart dan supplies dari vendor.

19. **fleetone_tire**  
    Manajemen ban: inventory, posisi ban, flat, dan retread.

---

## 5. Maintenance & Workshop

20. **fleetone_pm**  
    Preventive Maintenance: PM Group, Schedule, Due PM.

21. **fleetone_tickler**  
    Temuan inspeksi dan pekerjaan non-urgent.

22. **fleetone_repair**  
    Repair Order internal & eksternal, parts, labor, vendor cost.

23. **fleetone_workshop**  
    Manajemen bengkel internal, teknisi, kapasitas kerja.

24. **fleetone_maintenance_history**  
    Histori lengkap perawatan kendaraan.

25. **fleetone_recall**  
    Kampanye recall massal dan pembuatan RO/Tickler otomatis.

---

## 6. Operasional Lapangan

26. **fleetone_assignment**  
    Penugasan kendaraan dan driver.

27. **fleetone_trip**  
    Perjalanan, rute, waktu tempuh, dan biaya perjalanan.

---

## 7. SDM & Asset Pendukung

28. **fleetone_payroll_time**  
    Waktu kerja, payroll reference, dan produktivitas.

29. **fleetone_violation**  
    Pelanggaran lalu lintas dan sanksi driver.

30. **fleetone_tool_inventory**  
    Inventaris alat kerja dengan serial number.

31. **fleetone_tool**  
    Assignment tool & toolkit ke driver atau vehicle.

---

## 8. Governance & Compliance

32. **fleetone_contract**  
    Kontrak operasional, sewa kendaraan, dan SLA.

33. **fleetone_insurance**  
    Polis asuransi dan klaim kendaraan.

34. **fleetone_compliance**  
    Kepatuhan regulasi (license, insurance, PM, repair).

---

## 9. Monitoring, Analitik & Integrasi

35. **fleetone_alerts**  
    Reminder & notifikasi otomatis (PM, license, anomaly).

36. **fleetone_reporting**  
    Laporan enterprise lintas modul.

37. **fleetone_dashboard**  
    Dashboard KPI dan visualisasi performa armada.

38. **fleetone_integration**  
    API & webhooks (GPS, IoT, ERP, eksternal system).

39. **fleetone_mobile**  
    Akses mobile untuk driver, teknisi, dan supervisor.

40. **fleetone_ai_predictive**  
    Analitik prediktif: estimasi kerusakan & rekomendasi maintenance.

---

## Catatan Penting

- Urutan ini **WAJIB** diikuti untuk development dan install addon
- Setiap addon hanya boleh depend ke addon **di atasnya**
- Modul AI dan Mobile adalah **lapisan terakhir**
- Cocok untuk **FleetOne sebagai Enterprise Fleet Management System**

---

© FleetOne Project – Enterprise Fleet Management on Odoo
