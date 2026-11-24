from . import foundation, legal, fluid, maintenance, inspections, commercial, operations, tires

PROFILES = {
    'foundation': ('01 — Unit, Pengemudi dan Meter', foundation.build),
    'legal': ('02 — SIM, Sertifikasi, STNK, Pajak, KIR dan Izin', legal.build),
    'fluid': ('03 — Sembilan Titik Fluid dan Baseline', fluid.build),
    'maintenance': ('04 — PM Umum dan Enam Pekerjaan Berkala', maintenance.build),
    'inspections': ('05 — Inspeksi Digital dan Safety Hold', inspections.build),
    'commercial': ('06 — Polis, Coverage, Premi dan Kontrak Vendor', commercial.build),
    'tires': ('08 — Ban Fisik, Tapak, Garansi dan Usia', tires.build),
    'operations': ('07 — Workshop, Trip, Alat, Compliance dan Payroll', operations.build),
}
