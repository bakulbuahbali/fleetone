# QueryOne — Master Specification
## Enterprise SQL Query, Data Utility & Demo Data Engine for Odoo 19 Community Edition

**Document Type:** Master Specification / Enterprise Architecture / Functional & Technical Design  
**Product Name:** QueryOne  
**Technical Addon Name:** `queryone`  
**Target Platform:** Odoo 19 Community Edition  
**Primary Database:** PostgreSQL  
**Document Version:** 1.0  
**Status:** Baseline Design for Development  
**Date:** 31 October 2026  
**Language:** Bahasa Indonesia  

---

# 1. Tujuan Dokumen

Dokumen ini menjadi **Master Specification** untuk pengembangan QueryOne di Odoo 19 Community Edition.

Tujuannya adalah memastikan bahwa sebelum coding dimulai, tim development sudah mempunyai desain yang jelas mengenai:

- positioning QueryOne;
- boundary antara QueryOne dan business application;
- enterprise architecture;
- addon structure;
- model dan relasi data;
- SQL execution engine;
- ORM execution engine;
- demo-data engine;
- scenario orchestration;
- security;
- audit trail;
- transaction handling;
- rollback dan reset strategy;
- user interface;
- workflow;
- reusable integration dengan addon lain;
- testing;
- deployment;
- performance;
- operational governance;
- roadmap pengembangan.

Dokumen ini harus diperlakukan sebagai **source of truth arsitektur QueryOne**. Perubahan desain besar sebaiknya terlebih dahulu diperbarui pada dokumen ini sebelum diimplementasikan ke kode.

---

# 2. Ringkasan Eksekutif

QueryOne adalah addon technical utility untuk Odoo 19 CE yang menyediakan platform terpusat untuk:

1. menyimpan query;
2. memvalidasi query;
3. menjalankan query SQL secara terkendali;
4. menjalankan operasi data menggunakan ORM;
5. melihat hasil SELECT;
6. mencatat execution history;
7. membuat demo data;
8. menjalankan demo scenario;
9. mereset demo data yang dibuat QueryOne;
10. menyediakan reusable data utility bagi FleetOne, ClinicOne, OneHR, EAM, ManufactureOne, dan aplikasi Odoo lainnya.

QueryOne **bukan business application**.

QueryOne tidak boleh mengetahui business process FleetOne, ClinicOne, OneHR, ManufactureOne, dan aplikasi lainnya.

Sebaliknya, addon bridge/demo khusus aplikasi dapat bergantung pada QueryOne.

Contoh:

```text
queryone
    ↑
fleetone_demo
    ↑
FleetOne business addons
```

atau:

```text
queryone
    ↑
clinicone_demo
    ↑
ClinicOne business addons
```

Dengan arsitektur ini, QueryOne tetap generic, reusable, dan dapat dipelihara secara independen.

---

# 3. Product Positioning

## 3.1 Nama Produk

**QueryOne**

## 3.2 Tagline Teknis

> Technical Data Utility, Query Execution & Demo Data Engine for Odoo.

## 3.3 Posisi dalam Ekosistem

QueryOne berada pada lapisan technical platform:

```text
┌──────────────────────────────────────────────┐
│ BUSINESS APPLICATIONS                       │
│ FleetOne | ClinicOne | OneHR | EAM | etc.  │
└──────────────────────┬───────────────────────┘
                       │
┌──────────────────────▼───────────────────────┐
│ APPLICATION-SPECIFIC DEMO / BRIDGE ADDONS   │
│ fleetone_demo | clinicone_demo | etc.       │
└──────────────────────┬───────────────────────┘
                       │
┌──────────────────────▼───────────────────────┐
│ QUERYONE                                     │
│ Query / ORM / Scenario / Audit Engine       │
└──────────────────────┬───────────────────────┘
                       │
┌──────────────────────▼───────────────────────┐
│ ODOO 19 CE ORM + PostgreSQL                 │
└──────────────────────────────────────────────┘
```

---

# 4. Prinsip Arsitektur

QueryOne harus mengikuti prinsip berikut.

## 4.1 Separation of Concerns

QueryOne menangani technical data operations.

Business logic tetap berada pada addon bisnis masing-masing.

Contoh yang **tidak boleh** ada di core QueryOne:

- logika FleetOne oil change;
- logika ClinicOne billing;
- payroll OneHR;
- work order ManufactureOne;
- asset maintenance EAM.

## 4.2 Reusable Core

Core QueryOne hanya bergantung pada komponen Odoo yang benar-benar diperlukan.

Baseline dependency:

```python
"depends": ["base"]
```

Dependency tambahan hanya ditambahkan bila memang dibutuhkan oleh fitur core.

## 4.3 Security by Default

Default harus **deny**, bukan allow.

Prinsip:

- user biasa tidak memperoleh akses;
- SELECT tidak otomatis berarti aman;
- write SQL dinonaktifkan secara default;
- DDL dinonaktifkan;
- multi-statement SQL dinonaktifkan;
- execution harus diaudit;
- query berisiko tinggi membutuhkan hak khusus;
- production write dapat dikunci global.

## 4.4 ORM First for Business Records

Untuk pembuatan data bisnis, prioritas:

```text
ORM > Raw SQL
```

Raw SQL digunakan apabila:

- query reporting kompleks;
- bulk technical operation;
- maintenance;
- migration;
- repair data;
- operasi yang memang memerlukan SQL;
- performance requirement yang terukur.

## 4.5 Explicit Execution

Tidak boleh ada query destructive yang berjalan hanya karena form dibuka.

Semua write execution harus dipicu melalui action yang eksplisit.

## 4.6 Auditability

Setiap execution harus dapat ditelusuri:

- siapa;
- kapan;
- query apa;
- mode apa;
- database apa;
- affected row berapa;
- berhasil/gagal;
- execution time;
- scenario asal;
- parameter yang digunakan;
- error yang terjadi.

## 4.7 Idempotency

Demo scenario sebisa mungkin dapat dijalankan ulang secara aman.

Jika operasi tidak idempotent, QueryOne harus mempunyai duplicate-prevention atau cleanup strategy.

## 4.8 Upgrade Safe

Tidak boleh memodifikasi core Odoo secara langsung.

Semua custom harus berada pada addon QueryOne dan bridge addon.

---

# 5. Scope

## 5.1 In Scope

### Query Management

- saved query;
- folder/category;
- tags;
- description;
- query version;
- ownership;
- active/inactive;
- favorite;
- duplicate query.

### Execution

- SQL SELECT;
- SQL INSERT;
- SQL UPDATE;
- SQL DELETE;
- SQL CTE;
- ORM Create;
- ORM Write;
- ORM Unlink;
- ORM Method Call terbatas;
- validation;
- preview;
- execute;
- result;
- affected rows;
- execution timing.

### Demo Data

- demo dataset;
- demo scenario;
- scenario steps;
- dependency order;
- rerun policy;
- cleanup/reset;
- execution log.

### Administration

- security groups;
- execution policies;
- production lock;
- timeout;
- row limits;
- result retention;
- audit history.

### Developer Utility

- database metadata explorer;
- model/table mapping helper;
- query templates;
- execution diagnostics.

---

# 6. Out of Scope Core QueryOne

Fitur berikut **tidak menjadi tanggung jawab core QueryOne**:

- visual BI builder penuh;
- replacement PostgreSQL administration tool;
- database backup engine;
- database restore engine;
- schema migration framework pengganti Odoo upgrade scripts;
- arbitrary shell execution;
- arbitrary Python code execution;
- remote database credential manager;
- ETL platform penuh;
- business-specific demo content;
- automatic bypass terhadap Odoo security.

Fitur semacam ini jika dibutuhkan harus dibuat sebagai addon lain dan melalui review keamanan terpisah.

---

# 7. Addon Architecture

## 7.1 Core Addon

Nama:

```text
queryone
```

Tanggung jawab:

- query definitions;
- validation;
- execution engine;
- ORM execution;
- result handling;
- scenario engine;
- audit;
- security;
- configuration;
- generic UI.

## 7.2 Optional Application Demo Addons

Contoh:

```text
fleetone_demo
clinicone_demo
onehr_demo
eam_demo
manufactureone_demo
```

Contoh dependency:

```python
"depends": [
    "queryone",
    "fleetone_vehicle",
    "fleetone_driver",
    "fleetone_trip",
]
```

## 7.3 Dependency Direction

Benar:

```text
fleetone_demo  → queryone
```

Salah:

```text
queryone → fleetone
```

QueryOne tidak boleh mempunyai hard dependency ke business suite tertentu.

---

# 8. Proposed Addon Structure

```text
queryone/
│
├── __init__.py
├── __manifest__.py
│
├── models/
│   ├── __init__.py
│   ├── query.py
│   ├── query_parameter.py
│   ├── query_execution.py
│   ├── query_result.py
│   ├── query_category.py
│   ├── scenario.py
│   ├── scenario_step.py
│   ├── scenario_run.py
│   ├── demo_record.py
│   ├── execution_policy.py
│   └── res_config_settings.py
│
├── services/
│   ├── __init__.py
│   ├── validator.py
│   ├── sql_executor.py
│   ├── orm_executor.py
│   ├── policy_service.py
│   ├── scenario_runner.py
│   ├── demo_registry.py
│   └── result_serializer.py
│
├── wizard/
│   ├── __init__.py
│   ├── execute_query_wizard.py
│   ├── confirm_write_wizard.py
│   ├── scenario_run_wizard.py
│   └── scenario_reset_wizard.py
│
├── views/
│   ├── query_views.xml
│   ├── query_execution_views.xml
│   ├── query_category_views.xml
│   ├── scenario_views.xml
│   ├── scenario_step_views.xml
│   ├── scenario_run_views.xml
│   ├── demo_record_views.xml
│   ├── res_config_settings_views.xml
│   └── queryone_menus.xml
│
├── security/
│   ├── queryone_security.xml
│   └── ir.model.access.csv
│
├── data/
│   ├── query_sequence.xml
│   ├── execution_sequence.xml
│   ├── scenario_sequence.xml
│   ├── scenario_run_sequence.xml
│   ├── default_policy.xml
│   └── default_categories.xml
│
├── static/
│   ├── description/
│   │   ├── icon.png
│   │   └── index.html
│   └── src/
│       ├── js/
│       ├── xml/
│       └── scss/
│
├── tests/
│   ├── __init__.py
│   ├── test_query_security.py
│   ├── test_query_validation.py
│   ├── test_sql_execution.py
│   ├── test_orm_execution.py
│   ├── test_scenario.py
│   └── test_reset.py
│
└── README.md
```

---

# 9. Manifest Baseline

Contoh baseline:

```python
{
    "name": "QueryOne",
    "version": "19.0.1.0.0",
    "summary": "SQL Query, Data Utility and Demo Data Engine",
    "category": "Technical",
    "author": "PT Dua Empat Tujuh Open Source",
    "license": "LGPL-3",
    "depends": ["base"],
    "data": [
        "security/queryone_security.xml",
        "security/ir.model.access.csv",
        "data/query_sequence.xml",
        "data/execution_sequence.xml",
        "data/scenario_sequence.xml",
        "data/scenario_run_sequence.xml",
        "data/default_policy.xml",
        "views/query_category_views.xml",
        "views/query_views.xml",
        "views/query_execution_views.xml",
        "views/scenario_views.xml",
        "views/scenario_run_views.xml",
        "views/demo_record_views.xml",
        "views/res_config_settings_views.xml",
        "views/queryone_menus.xml",
    ],
    "application": True,
    "installable": True,
}
```

Catatan:

Walaupun bersifat technical platform, `application=True` dapat digunakan jika QueryOne diinginkan tampil sebagai aplikasi mandiri pada Apps dan mempunyai root menu sendiri.

---

# 10. Model Domain

Model utama:

```text
queryone.query
queryone.query.parameter
queryone.query.execution
queryone.query.result
queryone.query.category
queryone.scenario
queryone.scenario.step
queryone.scenario.run
queryone.demo.record
queryone.execution.policy
```

---

# 11. Model `queryone.query`

## 11.1 Tujuan

Menyimpan definisi query/action yang dapat divalidasi dan dijalankan.

## 11.2 Field Specification

| Field | Type | Required | Keterangan |
|---|---|---:|---|
| `name` | Char | Yes | Nama query |
| `code` | Char | Yes | Unique technical code |
| `sequence` | Integer | No | Sorting |
| `active` | Boolean | Yes | Active flag |
| `description` | Text | No | Penjelasan tujuan |
| `category_id` | Many2one | No | Category |
| `tag_ids` | Many2many | No | Tags |
| `execution_mode` | Selection | Yes | `sql` / `orm` / `handler` |
| `operation_type` | Selection | Yes | select/insert/update/delete/create/write/unlink/method/handler |
| `sql_text` | Text | Conditional | SQL |
| `orm_model` | Char | Conditional | Technical Odoo model |
| `orm_method` | Char | No | Method untuk controlled method-call |
| `orm_values_json` | Json/Text | No | Values payload |
| `domain_json` | Json/Text | No | ORM domain |
| `handler_code` | Char | No | Registered handler |
| `state` | Selection | Yes | draft/validated/approved/disabled |
| `risk_level` | Selection | Yes | low/medium/high/critical |
| `is_demo_query` | Boolean | No | Digunakan demo |
| `allow_production` | Boolean | No | Explicit production permission |
| `require_confirmation` | Boolean | Yes | Confirmation requirement |
| `max_rows` | Integer | No | Query-specific row cap |
| `timeout_ms` | Integer | No | Query-specific execution timeout |
| `owner_id` | Many2one res.users | Yes | Owner |
| `company_id` | Many2one res.company | No | Optional scope |
| `version` | Integer | Yes | Definition version |
| `checksum` | Char | No | Integrity tracking |
| `last_executed_at` | Datetime | No | Latest execution |
| `last_execution_id` | Many2one | No | Latest execution |
| `note` | Html/Text | No | Technical note |

## 11.3 Conditional Visibility

`sql_text` hanya tampil bila:

```text
execution_mode = sql
```

ORM fields hanya tampil bila:

```text
execution_mode = orm
```

Handler field hanya tampil bila:

```text
execution_mode = handler
```

---

# 12. Model `queryone.query.parameter`

Digunakan untuk mendefinisikan runtime parameter secara eksplisit.

Field:

| Field | Type | Keterangan |
|---|---|---|
| `query_id` | Many2one | Parent query |
| `name` | Char | Parameter technical name |
| `label` | Char | Label |
| `data_type` | Selection | string/integer/float/date/datetime/boolean/many2one |
| `required` | Boolean | Required |
| `default_value` | Char/Text | Default |
| `model_name` | Char | Untuk many2one |
| `help` | Char | Helper |
| `sequence` | Integer | Order |
| `sensitive` | Boolean | Mask value in logs |

Prinsip penting:

Query parameter tidak boleh dibangun melalui Python string concatenation.

Untuk SQL, parameter harus dikirim ke database driver sebagai bind parameter.

Contoh konsep:

```python
sql = """
    SELECT id, name
      FROM res_partner
     WHERE active = %s
       AND company_id = %s
"""

params = (True, company_id)

self.env.cr.execute(sql, params)
```

Jangan:

```python
sql = f"SELECT * FROM res_partner WHERE company_id = {company_id}"
```

---

# 13. Model `queryone.query.execution`

## 13.1 Tujuan

Immutable-style audit record untuk setiap execution attempt.

## 13.2 Field Specification

| Field | Type | Keterangan |
|---|---|---|
| `name` | Char | Execution number |
| `query_id` | Many2one | Source query |
| `query_version` | Integer | Version saat dieksekusi |
| `scenario_id` | Many2one | Optional scenario |
| `scenario_step_id` | Many2one | Optional step |
| `scenario_run_id` | Many2one | Optional run |
| `user_id` | Many2one | Executor |
| `company_id` | Many2one | Active company |
| `database_name` | Char | Active DB name |
| `execution_mode` | Selection | sql/orm/handler |
| `operation_type` | Selection | operation |
| `state` | Selection | queued/running/success/failed/blocked/cancelled |
| `started_at` | Datetime | Start |
| `finished_at` | Datetime | End |
| `duration_ms` | Integer | Duration |
| `affected_rows` | Integer | Rows affected |
| `result_row_count` | Integer | SELECT result count |
| `parameter_snapshot` | Json/Text | Parameter at execution |
| `query_snapshot` | Text | Query snapshot |
| `error_type` | Char | Error class |
| `error_message` | Text | User-friendly error |
| `technical_trace` | Text | Admin-only trace |
| `risk_level` | Selection | Risk snapshot |
| `is_production` | Boolean | Environment marker |
| `request_origin` | Selection | manual/scenario/api/system |
| `result_id` | Many2one | Optional result object |

### Audit Principle

Execution log tidak boleh bergantung hanya pada current query text.

`query_snapshot` wajib menyimpan text/version saat execution dilakukan sehingga perubahan query setelahnya tidak menghilangkan audit evidence.

---

# 14. Model `queryone.query.result`

Tujuan:

Menyimpan metadata atau serialized result dari SELECT bila retention diaktifkan.

Field:

```text
execution_id
column_metadata_json
row_count
preview_json
result_storage_mode
expires_at
```

Storage policy:

- default hanya preview;
- jangan menyimpan hasil jutaan rows di database;
- maksimum preview configurable;
- export file jika diperlukan;
- retention dapat dihapus oleh cron.

---

# 15. Model `queryone.query.category`

Contoh category:

```text
Reporting
Demo Data
Data Repair
Migration
Maintenance
Diagnostics
Integration
```

Field:

```text
name
code
parent_id
sequence
active
description
```

---

# 16. Model `queryone.scenario`

## 16.1 Tujuan

Menyusun beberapa query/action menjadi satu workflow demo atau technical data workflow.

Contoh:

```text
FleetOne Demo — 10 Truck Basic Operation
```

Steps:

```text
01 Company
02 Vendors
03 Vehicles
04 Drivers
05 Components
06 Maintenance Plans
07 Trips
08 Fuel
09 Repair
10 History
```

## 16.2 Field

| Field | Type | Keterangan |
|---|---|---|
| `name` | Char | Scenario |
| `code` | Char | Unique code |
| `description` | Text | Tujuan |
| `state` | Selection | draft/validated/active/disabled |
| `scenario_type` | Selection | demo/setup/repair/migration |
| `step_ids` | One2many | Steps |
| `allow_reset` | Boolean | Reset support |
| `rerun_policy` | Selection | block/skip/update/recreate |
| `company_id` | Many2one | Optional |
| `last_run_id` | Many2one | Latest run |
| `risk_level` | Selection | Overall risk |

---

# 17. Model `queryone.scenario.step`

Field:

```text
scenario_id
sequence
name
query_id
active
required
stop_on_error
condition_type
condition_expression
rollback_strategy
note
```

Example:

```text
10 Create Company
20 Create Driver Master
30 Create Vehicle Master
40 Create PM Schedule
50 Create Open Trips
```

Execution mengikuti `sequence`.

---

# 18. Model `queryone.scenario.run`

Field:

```text
name
scenario_id
user_id
company_id
database_name
state
started_at
finished_at
duration_ms
execution_ids
created_record_count
updated_record_count
reset_at
reset_by
error_message
```

State:

```text
draft
running
success
partial
failed
reset
cancelled
```

---

# 19. Model `queryone.demo.record`

## 19.1 Tujuan

Menandai record ORM yang dibuat QueryOne sehingga reset dapat dilakukan secara terkontrol.

Field:

| Field | Keterangan |
|---|---|
| `scenario_id` | Scenario |
| `scenario_run_id` | Run |
| `step_id` | Step |
| `model_name` | Odoo model |
| `res_id` | Record ID |
| `external_key` | Stable demo key |
| `created_at` | Timestamp |
| `created_by` | User |
| `reset_state` | active/deleted/missing/skipped |
| `note` | Optional |

Dengan registry ini, reset tidak perlu menebak record berdasarkan nama.

---

# 20. Execution Modes

QueryOne memiliki tiga execution mode.

## 20.1 SQL Mode

```text
execution_mode = sql
```

Supported operation awal:

```text
SELECT
INSERT
UPDATE
DELETE
WITH / CTE
```

## 20.2 ORM Mode

```text
execution_mode = orm
```

Supported operation:

```text
CREATE
WRITE
UNLINK
CONTROLLED METHOD CALL
```

## 20.3 Registered Handler Mode

```text
execution_mode = handler
```

Digunakan oleh addon bridge untuk logic bisnis yang kompleks tanpa mengizinkan arbitrary Python.

---

# 21. SQL Execution Engine

## 21.1 Current Database

QueryOne menggunakan cursor Odoo:

```python
self.env.cr
```

Cursor tersebut terikat pada transaksi database Odoo yang sedang aktif.

QueryOne tidak meminta user mengisi database name untuk setiap query.

## 21.2 Single Statement Policy

Default:

```text
1 execution = 1 SQL statement
```

Multi-statement query:

```text
DISABLED
```

Tujuan:

- audit lebih jelas;
- validation lebih sederhana;
- mengurangi destructive chaining;
- transaction handling lebih predictable.

## 21.3 Allowed SQL Categories

### Level Low

```sql
SELECT
WITH ... SELECT
EXPLAIN
```

### Level Medium

```sql
INSERT
UPDATE
```

### Level High

```sql
DELETE
```

### Disabled by Default / Critical

```sql
DROP
TRUNCATE
ALTER
CREATE
GRANT
REVOKE
VACUUM
REINDEX
CLUSTER
COPY
CALL
DO
CREATE EXTENSION
```

Jika suatu hari dibutuhkan, kategori tersebut harus melalui separate privileged feature, bukan dilepas bebas pada QueryOne v1.

---

# 22. SQL Validation Pipeline

Sebelum execution:

```text
Input
  ↓
Normalize
  ↓
Basic syntax classification
  ↓
Single statement validation
  ↓
Forbidden statement validation
  ↓
Operation/type consistency
  ↓
Environment policy check
  ↓
User permission check
  ↓
Risk classification
  ↓
Confirmation requirement
  ↓
Execution
```

## 22.1 Validation Rules

Contoh:

Jika `operation_type = select`, SQL tidak boleh diklasifikasikan sebagai:

```text
INSERT
UPDATE
DELETE
```

Jika `operation_type = update`, statement harus diklasifikasi sebagai UPDATE.

QueryOne tidak boleh percaya hanya kepada pilihan user pada field operation type.

---

# 23. SQL Parsing Strategy

Regex sederhana boleh digunakan untuk preliminary validation tetapi **tidak boleh dianggap sebagai SQL security parser yang sempurna**.

Baseline v1:

1. normalisasi statement;
2. klasifikasi statement;
3. reject multi-statement;
4. enforce operation allowlist;
5. block statement class berbahaya;
6. enforce permission/policy.

Future:

- PostgreSQL-aware SQL parser;
- AST-based classification.

---

# 24. SQL Parameterization

Parameter value harus terpisah dari SQL text.

Contoh:

```sql
SELECT id, name
FROM res_partner
WHERE company_id = %s
AND active = %s
```

Runtime:

```python
params = (company_id, True)
env.cr.execute(sql_text, params)
```

Parameter tidak boleh digunakan untuk mengganti identifiers secara sembarangan seperti table name atau column name.

Dynamic identifier harus berasal dari trusted metadata dan divalidasi ketat.

---

# 25. ORM Execution Engine

ORM mode adalah mode yang disarankan untuk membuat data demo bisnis.

## 25.1 ORM CREATE

Input konseptual:

```json
{
  "model": "fleet.driver",
  "values": {
    "name": "Budi Santoso",
    "license_no": "SIM-B-DEMO-001"
  }
}
```

Execution:

```python
record = self.env[model_name].create(values)
```

Keuntungan:

- `create()` override berjalan;
- Python constraint berjalan;
- computed/inverse mechanism tetap konsisten;
- sequence business dapat digunakan;
- mail/thread logic dapat berjalan jika ada;
- access security tetap dapat dikontrol.

## 25.2 ORM WRITE

```python
records = self.env[model_name].search(domain)
records.write(values)
```

## 25.3 ORM UNLINK

High risk.

Wajib:

- elevated permission;
- explicit confirmation;
- result preview;
- limit scope;
- audit.

## 25.4 Controlled Method Call

Tidak boleh menerima arbitrary Python expression.

Allowed method harus didaftarkan eksplisit.

Contoh:

```text
model: fleet.trip
method: action_confirm
```

Sebelum dieksekusi:

- method harus di allowlist;
- recordset harus ditentukan aman;
- user harus mempunyai permission.

---

# 26. Registered Handler Architecture

Untuk business scenario kompleks, bridge addon dapat mendaftarkan handler.

Contoh:

```text
Handler Code:
fleetone.create_demo_driver

Model:
fleetone.demo.builder

Method:
queryone_create_demo_driver
```

Hanya handler yang registered dapat dipanggil.

Keuntungan:

- no arbitrary method invocation;
- clear API;
- easy testing;
- business logic tetap berada di addon bisnis;
- QueryOne core tetap generic.

---

# 27. Demo Data Architecture

Demo data dibagi menjadi:

## 27.1 Master Data

Contoh:

```text
Company
Partner
Vendor
Driver
Vehicle
Component
Product
Location
```

## 27.2 Configuration Data

```text
Maintenance Type
Trip Type
Rate
Rule
Schedule
Alert Rule
```

## 27.3 Transaction Data

```text
Trip
Fuel
Maintenance
Repair
Payroll
Invoice reference
```

## 27.4 Historical Data

```text
Completed Trip
Historical Meter
Maintenance History
Fuel History
```

---

# 28. Demo Scenario Design Standard

Setiap application demo addon disarankan mempunyai scenario.

Contoh FleetOne:

```text
FLEET-DEMO-001
FleetOne Basic Demo — 10 Vehicles
```

Step:

```text
001 Create demo partners
002 Create demo vendors
003 Create demo drivers
004 Create demo vehicles
005 Create demo components
006 Create PM schedules
007 Create open trips
008 Create completed trips
009 Create fuel records
010 Create maintenance history
```

---

# 29. Demo Stable Key

Jangan mengandalkan database ID sebagai identitas demo.

Gunakan stable key, misalnya:

```text
DEMO_DRIVER_001
DEMO_VEHICLE_001
DEMO_TRIP_001
```

Stable key dapat disimpan:

- pada registry `queryone.demo.record`;
- pada external ID bila sesuai;
- pada field khusus bridge addon jika diperlukan.

Tujuannya:

- rerun detection;
- update existing demo;
- reset;
- dependency resolution.

---

# 30. Rerun Policy

Scenario menyediakan pilihan:

## 30.1 Block

Jika scenario sudah pernah sukses, execution kedua ditolak.

## 30.2 Skip Existing

Record dengan stable key yang sudah ada dilewati.

## 30.3 Update Existing

Existing record diperbarui.

## 30.4 Recreate

Record lama di-reset, lalu dibuat ulang.

Default untuk demo enterprise:

```text
skip_existing
```

atau:

```text
update_existing
```

tergantung scenario.

---

# 31. Reset Demo Data

Reset harus menjadi fitur first-class, bukan SQL DELETE manual.

Flow:

```text
Select Scenario
  ↓
Show records created
  ↓
Dependency review
  ↓
Confirmation
  ↓
Delete child records first
  ↓
Delete parent demo records
  ↓
Update registry
  ↓
Audit reset
```

Reset hanya boleh menghapus record yang dapat dibuktikan dibuat oleh scenario tersebut.

**Jangan** menghapus hanya karena nama mengandung "DEMO".

---

# 32. Transaction Strategy

## 32.1 Odoo Transaction Context

QueryOne berjalan di dalam transaction lifecycle Odoo.

Jangan menggunakan manual database commit sembarangan.

## 32.2 Savepoint

Per execution atau scenario step dapat menggunakan savepoint agar error pada satu unit kerja dapat ditangani dengan lebih aman.

Konsep:

```python
with self.env.cr.savepoint():
    ...
```

## 32.3 Scenario Atomicity

Configurable:

### Atomic Scenario

Jika satu mandatory step gagal:

```text
rollback seluruh scenario run
```

### Step Atomic

Step yang sudah sukses tetap ada, step gagal di-rollback.

Default demo scenario enterprise disarankan:

```text
atomic per scenario
```

untuk initial dataset kecil-menengah.

Untuk volume besar:

```text
atomic per step
```

dengan resume capability.

---

# 33. Important Transaction Restriction

QueryOne core tidak boleh menyediakan tombol umum seperti:

```text
COMMIT NOW
```

atau:

```text
ROLLBACK DATABASE
```

untuk user.

Transaction ownership tetap mengikuti Odoo request lifecycle.

---

# 34. Execution Timeout

Untuk mencegah query menggantung:

Global setting:

```text
default_statement_timeout_ms
default_lock_timeout_ms
```

Query dapat mempunyai override yang lebih rendah sesuai policy.

Contoh PostgreSQL transaction-local concept:

```sql
SET LOCAL statement_timeout = '10000ms';
SET LOCAL lock_timeout = '3000ms';
```

Implementation harus direview agar sesuai dengan transaction lifecycle Odoo.

---

# 35. SELECT Result Limit

Default:

```text
Preview rows: 200
Maximum interactive rows: 5,000
```

Nilai configurable.

Query SELECT tanpa LIMIT tidak boleh menyebabkan seluruh result set besar dimuat ke browser.

Execution layer harus mempunyai fetch cap/pagination strategy.

---

# 36. Result Display

Result grid menampilkan:

- column names;
- rows;
- data type bila tersedia;
- total fetched;
- truncated status;
- duration;
- export action.

Contoh:

```text
Query: Active Partners
Duration: 84 ms
Rows fetched: 200
Result truncated: Yes
```

---

# 37. Export

Milestone 2:

```text
CSV
XLSX
```

Export harus mengikuti maximum export row policy.

Sensitive field policy tetap berlaku.

---

# 38. Environment Protection

QueryOne harus mempunyai environment guard.

Settings:

```text
Environment Type:
- Development
- Test
- Demo
- Staging
- Production
```

Production default:

```text
Raw SQL Write = OFF
ORM Unlink = OFF
Scenario Reset = OFF
DDL = OFF
```

## 38.1 Production Unlock

Jika benar-benar diperlukan:

- hanya QueryOne Administrator;
- setting global;
- optional time-limited unlock;
- audit siapa yang unlock;
- warning banner.

---

# 39. Database Protection Flag

System parameter contoh:

```text
queryone.environment = production
queryone.allow_sql_write = false
queryone.allow_orm_unlink = false
queryone.allow_ddl = false
queryone.max_preview_rows = 200
queryone.statement_timeout_ms = 10000
queryone.lock_timeout_ms = 3000
```

---

# 40. Security Groups

Proposed groups:

## 40.1 QueryOne Viewer

Hak:

- melihat approved shared queries;
- melihat own allowed execution history;
- tidak boleh edit SQL;
- tidak boleh execute write.

## 40.2 QueryOne Query User

Hak:

- execute approved SELECT;
- menjalankan safe ORM read utilities;
- tidak boleh approve;
- tidak boleh write SQL.

## 40.3 QueryOne Operator

Hak:

- execute approved demo scenario;
- execute approved safe write actions jika policy mengizinkan;
- tidak boleh mengubah critical policy.

## 40.4 QueryOne Manager

Hak:

- create/edit query;
- validate;
- manage scenario;
- approve low/medium risk;
- melihat execution logs.

## 40.5 QueryOne Administrator

Hak:

- critical configuration;
- high-risk query approval;
- write unlock;
- security settings;
- technical trace;
- all audit.

---

# 41. Suggested Permission Matrix

| Capability | Viewer | Query User | Operator | Manager | Admin |
|---|:---:|:---:|:---:|:---:|:---:|
| View query | ✓ | ✓ | ✓ | ✓ | ✓ |
| Execute SELECT |  | ✓ | ✓ | ✓ | ✓ |
| Create query |  |  |  | ✓ | ✓ |
| Edit SQL |  |  |  | ✓ | ✓ |
| Execute INSERT |  |  | Policy | Policy | ✓ |
| Execute UPDATE |  |  | Policy | Policy | ✓ |
| Execute DELETE |  |  |  | Policy | ✓ |
| ORM Create |  |  | ✓ | ✓ | ✓ |
| ORM Write |  |  | Policy | ✓ | ✓ |
| ORM Unlink |  |  |  |  | Policy |
| Approve query |  |  |  | ✓ | ✓ |
| Manage scenario |  |  |  | ✓ | ✓ |
| Reset scenario |  |  | Policy | ✓ | ✓ |
| Configure environment |  |  |  |  | ✓ |
| View technical trace |  |  |  |  | ✓ |

`Policy` berarti masih harus lolos execution policy dan environment guard.

---

# 42. Access Control Principles

Raw SQL melewati ORM security rule pada tabel yang diakses.

Karena itu:

1. ACL QueryOne saja tidak cukup;
2. SQL author harus trusted;
3. query execution harus melalui policy;
4. end-user input tidak boleh langsung menjadi SQL fragment;
5. query write hanya untuk privileged users;
6. audit wajib.

---

# 43. Query State Workflow

```text
Draft
  ↓
Validated
  ↓
Approved
  ↓
Executable
```

Possible state:

```text
draft
validated
approved
disabled
```

Flow:

```text
Draft
  └─ Validate → Validated
                 └─ Approve → Approved
Approved
  └─ Disable → Disabled
Disabled
  └─ Reopen → Draft
```

Perubahan SQL text setelah approved:

```text
state kembali ke draft
version +1
approval invalidated
```

---

# 44. Risk Classification

## Low

- SELECT limited;
- metadata inspection;
- EXPLAIN.

## Medium

- INSERT;
- ORM CREATE;
- controlled WRITE.

## High

- UPDATE bulk;
- DELETE;
- ORM UNLINK;
- repair operation.

## Critical

- DDL;
- privilege changes;
- unrestricted destructive operation.

Critical default:

```text
NOT SUPPORTED in normal QueryOne runtime
```

---

# 45. Approval Model

Recommended:

```text
Low      : manager approval optional
Medium   : manager approval required
High     : administrator approval required
Critical : blocked / separate engineering path
```

Future enterprise enhancement:

- two-person approval;
- maker-checker;
- approval expiry.

---

# 46. Confirmation UX

Write execution harus menampilkan summary.

Contoh:

```text
WARNING — DATABASE WRITE

Database       : fleetone19
Environment    : Demo
Query          : Create Demo Vehicles
Operation      : INSERT
Risk           : Medium
Estimated Rows : 10

This action modifies the active database.

[Cancel] [Execute]
```

High-risk operation dapat meminta user mengetik:

```text
EXECUTE
```

sebagai second confirmation.

---

# 47. Preview / Dry Run

## SELECT

Preview langsung.

## UPDATE / DELETE

Jika query dapat direpresentasikan dengan target predicate yang aman, QueryOne dapat menawarkan preview candidate rows.

Tidak boleh mengklaim dry-run sempurna untuk arbitrary SQL hanya berdasarkan manipulasi string.

## ORM

ORM action dapat mempunyai explicit preview melalui `search(domain)` sebelum write/unlink.

---

# 48. Query Versioning

Setiap perubahan material:

```text
version + 1
```

Version snapshot mencakup:

- SQL;
- ORM model;
- domain;
- values;
- operation;
- parameters.

Minimal v1 dapat menyimpan version number + execution snapshot.

Future:

```text
queryone.query.version
```

untuk full version history.

---

# 49. Checksum

Checksum dapat dihitung dari canonical definition.

Contoh input:

```text
execution_mode
operation_type
sql_text
orm_model
domain
values
handler_code
```

Tujuan:

- mendeteksi perubahan;
- approval invalidation;
- audit integrity.

---

# 50. Query Ownership & Sharing

Fields:

```text
owner_id
visibility:
- private
- shared
- system
```

Private:

hanya owner + manager/admin.

Shared:

grup yang diizinkan.

System:

query packaged oleh addon, edit dapat dibatasi.

---

# 51. System Query vs User Query

## System Query

Didefinisikan oleh XML/data addon.

Contoh:

```text
FleetOne Demo Create Drivers
```

## User Query

Dibuat melalui UI.

System query dapat memiliki:

```text
is_system = True
```

dan edit permission lebih ketat.

---

# 52. Menu Architecture

```text
QueryOne
│
├── Workspace
│   ├── My Queries
│   ├── Shared Queries
│   └── Favorites
│
├── Demo & Scenarios
│   ├── Scenarios
│   ├── Scenario Runs
│   └── Demo Records
│
├── Results
│   └── Query Results
│
├── Audit
│   └── Execution History
│
└── Configuration
    ├── Query Categories
    ├── Execution Policies
    └── Settings
```

Optional future:

```text
Developer
├── Database Explorer
├── Model Explorer
└── Query Templates
```

---

# 53. Query Form UX

Header:

```text
[Validate] [Approve] [Preview] [Execute]
```

Statusbar:

```text
Draft → Validated → Approved
```

Tabs:

```text
Definition
Parameters
Security
Execution History
Documentation
```

Definition tab:

```text
Name
Code
Category
Execution Mode
Operation
Risk Level

SQL Editor / ORM Definition / Handler
```

---

# 54. SQL Editor

Baseline:

- multiline text;
- monospace;
- syntax-friendly display;
- line numbers optional.

Future:

- syntax highlighting;
- auto indent;
- autocomplete;
- model/table metadata helper.

---

# 55. Execution History UX

Columns:

```text
Execution #
Query
Mode
Operation
User
Started
Duration
Rows
Status
Database
```

Form:

```text
Summary
Query Snapshot
Parameters
Result
Error
Technical
```

Technical trace hanya Administrator.

---

# 56. Scenario Form UX

Header:

```text
[Validate] [Run Scenario] [Reset Demo Data]
```

Tabs:

```text
Steps
Run History
Generated Records
Documentation
```

Step list:

```text
Seq | Step | Query | Required | Stop on Error | Last Status
```

---

# 57. Scenario Error Handling

Per step:

```text
required = True/False
stop_on_error = True/False
```

Contoh:

```text
Create Vehicles     required=True
Create Drivers      required=True
Create Sample Note  required=False
```

Jika optional step gagal:

```text
scenario dapat menjadi partial
```

Jika mandatory + stop-on-error gagal:

```text
scenario gagal
```

---

# 58. ORM Demo Builder Standard

Bridge addon sebaiknya menggunakan service/helper, bukan menaruh banyak logic di UI model.

Contoh conceptual service:

```python
class FleetOneDemoBuilder(models.AbstractModel):
    _name = "fleetone.demo.builder"

    def create_driver_demo(self, context):
        ...
```

QueryOne scenario step memanggil registered safe handler.

---

# 59. Extension API

QueryOne harus menyediakan extension point agar addon lain tidak perlu mengubah core.

Contoh pattern:

```python
class QueryOneScenario(models.Model):
    _inherit = "queryone.scenario"

    def _get_additional_context(self):
        values = super()._get_additional_context()
        ...
        return values
```

Atau abstract service:

```text
queryone.execution.service
queryone.scenario.service
```

---

# 60. Recommended Internal Services

```text
queryone.validator
queryone.sql.executor
queryone.orm.executor
queryone.policy.service
queryone.scenario.runner
queryone.demo.registry
queryone.result.serializer
```

Di Odoo dapat diwujudkan melalui abstract models atau helper classes yang jelas tanggung jawabnya.

---

# 61. Separation: Model vs Service

Hindari `queryone.query` menjadi class raksasa.

Contoh:

```text
queryone.query
    = data definition + actions

queryone.sql.executor
    = execute SQL

queryone.validator
    = validation

queryone.policy.service
    = authorization policy

queryone.scenario.runner
    = orchestration
```

---

# 62. Database Explorer — Future Feature

Tujuan:

melihat metadata, bukan full DBA tool.

Potential views:

```text
Tables
Columns
Indexes
Foreign Keys
Row Estimate
```

Harus read-only.

---

# 63. Odoo Model Explorer — Future Feature

Mapping:

```text
Odoo Model
Technical Model
Database Table
Fields
Field Type
Relation
Stored / Computed
```

Manfaat:

developer lebih mudah menyusun query.

---

# 64. Data Integrity Policy

QueryOne tidak boleh mengasumsikan raw SQL selalu aman hanya karena syntax valid.

Sebelum SQL write digunakan pada business table, developer harus mempertimbangkan:

- required field;
- foreign key;
- unique constraint;
- Python constraint;
- computed field;
- sequence;
- mail/thread;
- onchange;
- business state;
- company consistency;
- access logic;
- cross-model side effects.

Karena alasan ini, ORM tetap menjadi default untuk business record creation.

---

# 65. Cache Consistency

Raw SQL yang mengubah data yang juga sudah berada pada ORM cache dapat menimbulkan state yang tidak sinkron.

Implementation harus mengikuti API Odoo untuk flushing/invalidation bila diperlukan.

Rule:

```text
SQL write implementation harus punya explicit cache consistency handling.
```

Jangan mengeksekusi SQL write lalu mengasumsikan recordset lama otomatis mempunyai nilai terbaru.

---

# 66. Multi-Company

QueryOne harus menyimpan active company pada execution log.

Default:

- query tidak otomatis menambahkan company filter;
- author bertanggung jawab pada SQL scope;
- ORM execution menggunakan environment company context.

Untuk query shared, company scope harus explicit.

Fields:

```text
company_scope:
- current
- allowed
- global
```

Global hanya privileged.

---

# 67. Multi-Database

QueryOne hanya mengeksekusi query pada database Odoo yang sedang aktif melalui current Odoo cursor.

Tidak ada fitur default:

```text
connect to arbitrary remote database
```

Ini sengaja untuk mengurangi credential dan security complexity.

---

# 68. Data Retention

Suggested defaults:

```text
Execution metadata       : 365 days
Technical trace          : 90 days
Result preview           : 30 days
Scenario run history     : 365 days
Demo registry            : until reset/manual archive
```

Retention harus configurable.

Critical audit dapat dipertahankan lebih lama.

---

# 69. Scheduled Cleanup

Cron:

```text
QueryOne: Cleanup Expired Results
```

Tugas:

- delete expired result preview;
- optionally scrub old technical traces;
- tidak menghapus execution metadata critical tanpa policy.

---

# 70. Logging

Application log minimal:

```text
QueryOne execution started
QueryOne execution success
QueryOne execution failed
QueryOne policy blocked execution
```

Jangan menulis sensitive parameter ke log plaintext bila field `sensitive=True`.

---

# 71. Error Classification

Contoh kategori:

```text
VALIDATION_ERROR
POLICY_DENIED
PERMISSION_DENIED
SQL_ERROR
ORM_ERROR
TIMEOUT
LOCK_TIMEOUT
DATA_INTEGRITY_ERROR
SCENARIO_ERROR
RESET_ERROR
```

User-facing error harus jelas tetapi tidak membocorkan secret.

---

# 72. Error Example

User:

```text
Execution Failed

Query       : Create Demo Vehicle
Step        : 04
Error Type  : Data Integrity Error
Message     : Required vehicle category is missing.
Execution   : QEX-000154
```

Admin dapat melihat technical trace.

---

# 73. Performance Requirements

Target baseline:

- form load normal Odoo;
- 200-row preview responsif;
- execution log insert overhead minimal;
- scenario 1,000 demo records tetap manageable;
- no full-table fetch untuk preview;
- pagination digunakan untuk history.

QueryOne bukan alasan untuk bypass proper PostgreSQL indexing.

---

# 74. Concurrency

Dua user dapat mencoba menjalankan scenario sama.

QueryOne harus mempunyai guard:

```text
scenario is already running
```

Possible mechanism:

- run state;
- database lock/advisory strategy future;
- duplicate stable-key checks.

Untuk v1 minimal:

```text
prevent concurrent active run per scenario + company
```

---

# 75. Lock Safety

Write query dengan lock tinggi harus dicegah melalui:

- statement timeout;
- lock timeout;
- admin-only risk;
- production write lock.

Tidak boleh menawarkan "wait forever".

---

# 76. Demo Data Volume Profiles

Bridge addon dapat menyediakan profile:

```text
Small
Medium
Large
```

Contoh FleetOne:

```text
Small   : 10 vehicle, 10 driver, 30 trip
Medium  : 60 vehicle, 70 driver, 500 trip
Large   : 200 vehicle, 250 driver, 5,000 trip
```

QueryOne core hanya menyediakan mechanism, bukan angka FleetOne hardcoded.

---

# 77. Demo Date Strategy

Demo scenario sebaiknya mendukung relative date:

```text
TODAY
TODAY - 30 days
TODAY + 7 days
```

Agar demo tidak cepat terlihat kadaluarsa.

Business bridge menghasilkan date values melalui ORM/parameter, bukan SQL string interpolation.

---

# 78. Demo Referential Order

Create:

```text
Parent → Child
```

Reset:

```text
Child → Parent
```

Scenario step dependency harus mencerminkan foreign key/business relationship.

---

# 79. Demo User Identity

Record demo dibuat oleh current executor atau optional designated demo user.

Execution history tetap mencatat real executor.

Jangan memalsukan executor audit.

---

# 80. Audit Immutability

Execution record setelah selesai:

- user biasa tidak dapat edit;
- query manager tidak dapat mengubah historical snapshot;
- administrator pun sebaiknya tidak edit kecuali exceptional technical process.

Jika perlu correction, buat audit note terpisah.

---

# 81. API / RPC Security

Public method Odoo dapat dipanggil melalui RPC.

Karena itu action seperti:

```python
def action_execute(self):
```

tidak boleh hanya bergantung pada tombol UI disembunyikan.

Method wajib melakukan server-side:

```text
group check
state check
policy check
environment check
operation check
validation
```

setiap kali dipanggil.

---

# 82. No `sudo()` by Default

QueryOne tidak boleh otomatis menggunakan:

```python
sudo()
```

untuk semua execution.

Jika suatu registered handler membutuhkan sudo:

- harus explicit;
- documented;
- approved;
- audited.

Raw SQL sendiri sudah melewati ORM record rules sehingga perlu kontrol ekstra.

---

# 83. No Arbitrary Python

QueryOne tidak menyediakan field:

```text
Python Code
```

yang dieksekusi melalui `eval()` / `exec()`.

Ini di luar scope karena sangat berisiko.

---

# 84. No Shell Execution

QueryOne tidak boleh mempunyai:

```text
Shell Command
```

atau kemampuan menjalankan OS command.

---

# 85. No Credential Storage in Query Text

Query tidak boleh menyimpan:

```text
password
API secret
database credential
private key
```

Untuk integrasi gunakan mekanisme configuration/secret management yang sesuai.

---

# 86. Notifications

Milestone 2 optional:

- notify user when long scenario complete;
- notify admin on failed high-risk execution.

Tidak perlu menjadi dependency AlertOne di core.

Jika integrasi diperlukan:

```text
queryone_alertone
```

sebagai bridge addon.

---

# 87. Integration Pattern dengan AlertOne

Benar:

```text
queryone
alertone
queryone_alertone
```

Bukan:

```text
queryone depends alertone
```

Bridge dapat membuat alert untuk:

```text
scenario failed
high-risk query failed
production write executed
```

---

# 88. Integration Pattern dengan FleetOne

```text
queryone
fleetone_*
fleetone_demo
```

`fleetone_demo`:

- mendefinisikan scenario;
- mendefinisikan registered handler;
- menyediakan data example;
- menggunakan QueryOne runner.

---

# 89. Example FleetOne Scenario

```text
Scenario:
FleetOne Trucking Demo 60

Steps:
10 Create 20 Vendors
20 Create 60 Vehicles
30 Create 75 Drivers
40 Create 120 Components
50 Create PM Plans
60 Create 200 Historical Maintenance Events
70 Create 300 Fuel Records
80 Create 150 Completed Trips
90 Create 20 Active Trips
100 Create Reminder-ready Records
```

QueryOne hanya menjalankan urutan tersebut.

Knowledge mengenai FleetOne berada di `fleetone_demo`.

---

# 90. Example ClinicOne Scenario

```text
ClinicOne Demo Basic

10 Doctors
20 Patients
30 Schedules
40 Bookings
50 Treatment Sessions
60 Billing
70 Membership
80 Follow-up
```

Core QueryOne tetap tidak berubah.

---

# 91. Example ManufactureOne Scenario

```text
ManufactureOne Demo Basic

10 Products
20 BOM / Formulation
30 Work Centers
40 Routing
50 Production Orders
60 Material Consumption
70 Finished Goods
80 Quality / Scheduling Example
```

---

# 92. Query Templates

QueryOne dapat menyediakan generic template:

```text
Safe SELECT
Count Table
Find Duplicate
Foreign Key Diagnostics
Recent Records
```

Jangan menyediakan destructive template tanpa alasan kuat.

---

# 93. Naming Convention

## Models

```text
queryone.query
queryone.query.execution
queryone.query.result
queryone.scenario
queryone.scenario.step
queryone.scenario.run
queryone.demo.record
queryone.execution.policy
```

## Sequences

```text
QRY-000001
QEX-000001
QSC-000001
QRUN-000001
```

## External IDs

```text
queryone.group_queryone_viewer
queryone.group_queryone_user
queryone.group_queryone_operator
queryone.group_queryone_manager
queryone.group_queryone_admin
```

---

# 94. Coding Standard

- follow Odoo 19 coding style;
- `_name` dan `_description` jelas;
- method private memakai prefix `_`;
- action method melakukan security check;
- no SQL string interpolation;
- no uncontrolled `sudo()`;
- no arbitrary `eval`;
- no manual commit unless documented exceptional infrastructure need;
- log meaningful errors;
- tests untuk critical security path.

---

# 95. Test Architecture

Testing dibagi menjadi:

## Unit / Transaction Tests

- validation;
- policy;
- risk;
- parameter handling;
- scenario order.

## Security Tests

- unauthorized SELECT;
- unauthorized write;
- RPC method bypass attempt;
- hidden button bypass;
- production lock;
- SQL injection-like parameter values.

## Data Integrity Tests

- ORM create;
- rollback;
- failed step;
- reset order;
- duplicate rerun.

## Performance Tests

- 200 preview;
- 5,000 select;
- 1,000-record demo;
- execution log volume.

---

# 96. Mandatory Security Test Cases

Minimal:

```text
SEC-001 User without QueryOne group cannot access menu
SEC-002 User cannot call execute through RPC without group
SEC-003 SELECT user cannot execute UPDATE
SEC-004 Operation mismatch blocked
SEC-005 Multi statement blocked
SEC-006 DDL blocked
SEC-007 Production raw write blocked
SEC-008 Query edit invalidates approval
SEC-009 Sensitive parameters masked
SEC-010 Unauthorized reset blocked
SEC-011 Arbitrary ORM method blocked
SEC-012 Query parameters do not concatenate SQL
```

---

# 97. Mandatory Functional Test Cases

```text
FUN-001 Create SQL SELECT query
FUN-002 Validate query
FUN-003 Approve query
FUN-004 Execute query
FUN-005 Show result
FUN-006 Save audit
FUN-007 ORM create demo record
FUN-008 Run scenario
FUN-009 Rerun skip existing
FUN-010 Reset scenario
FUN-011 Failed step rollback
FUN-012 Scenario history
FUN-013 Timeout handling
FUN-014 Result limit
FUN-015 Query version update
```

---

# 98. Demo Scenario Test Example

Test:

```text
Run FleetOne Demo Small
```

Expected:

```text
10 vehicles created
10 drivers created
30 trips created
scenario state = success
demo registry contains all generated records
```

Run again with:

```text
rerun_policy = skip_existing
```

Expected:

```text
no duplicate vehicle
no duplicate driver
no duplicate stable key
```

Reset:

```text
all scenario-owned child records deleted
all scenario-owned parent records deleted
non-demo record unchanged
```

---

# 99. Development Phases

## Phase 1 — Foundation / MVP

Build:

- security groups;
- query category;
- `queryone.query`;
- `queryone.query.execution`;
- SQL SELECT;
- basic result preview;
- SQL INSERT/UPDATE/DELETE with policy;
- approval state;
- execution logging;
- settings;
- environment guard.

## Phase 2 — ORM & Demo Engine

Build:

- ORM create/write;
- safe unlink;
- query parameters;
- scenario;
- scenario step;
- scenario run;
- demo record registry;
- reset;
- stable keys.

## Phase 3 — Enterprise Hardening

Build:

- advanced policy;
- timeout;
- lock timeout;
- cache consistency hardening;
- retention cron;
- detailed audit;
- concurrency guard;
- registered handler framework.

## Phase 4 — Developer Experience

Build:

- SQL editor enhancement;
- database explorer;
- Odoo model explorer;
- CSV/XLSX export;
- query templates.

## Phase 5 — Optional Integrations

```text
fleetone_demo
clinicone_demo
onehr_demo
eam_demo
manufactureone_demo
queryone_alertone
```

---

# 100. Recommended MVP Boundary

MVP tidak perlu langsung mempunyai:

- SQL IDE lengkap;
- visual query builder;
- remote DB;
- charts;
- scheduler;
- BI;
- arbitrary method call;
- DDL execution.

MVP harus kuat pada:

```text
Safe Definition
Controlled Execution
Security
Audit
Demo Data Foundation
```

---

# 101. Definition of Done — QueryOne Core

Core dianggap enterprise-ready ketika:

1. query tidak dapat dieksekusi tanpa permission server-side;
2. write query mempunyai environment policy;
3. execution selalu tercatat;
4. query snapshot tersimpan;
5. SELECT memiliki row limit;
6. execution mempunyai timeout;
7. multi-statement default blocked;
8. DDL blocked;
9. SQL parameter tidak dibangun melalui string interpolation;
10. query edit membatalkan approval;
11. ORM demo data didukung;
12. scenario dapat dijalankan;
13. scenario dapat di-reset secara aman;
14. demo record mempunyai provenance;
15. reset tidak menyentuh data non-demo;
16. error/rollback ditest;
17. concurrency minimal ditangani;
18. security tests PASS;
19. functional tests PASS;
20. upgrade module PASS pada Odoo 19 CE.

---

# 102. Recommended First Release Version

```text
QueryOne
Version: 19.0.1.0.0
```

Target:

```text
Foundation + SQL Query + Audit + ORM Demo + Scenario Basic
```

---

# 103. Suggested Initial Menu Release

```text
QueryOne
├── Queries
├── Scenarios
├── Execution History
└── Configuration
    ├── Categories
    └── Settings
```

Jangan terlalu banyak menu pada release pertama.

---

# 104. Example User Journey — Developer Creates Query

```text
1. Open QueryOne
2. Queries
3. New
4. Name = Active Fleet Vehicles
5. Execution Mode = SQL
6. Operation = SELECT
7. Enter SQL
8. Validate
9. Save
10. Approve
11. Preview
12. Execute
13. Review results
14. Execution history automatically created
```

---

# 105. Example User Journey — Create Demo Data

```text
1. Open QueryOne
2. Scenarios
3. Select FleetOne Demo Small
4. Review scenario steps
5. Click Run Scenario
6. System validates environment
7. System validates permissions
8. Confirmation shown
9. Steps executed in sequence
10. ORM creates records
11. Demo registry records provenance
12. Run finishes
13. User sees summary
```

Summary:

```text
Scenario: FleetOne Demo Small
Status: Success

Created:
Vehicles : 10
Drivers  : 10
Trips    : 30

Duration : 4.82 sec
Run      : QRUN-000025
```

---

# 106. Example User Journey — Reset Demo

```text
1. Open Scenario
2. Click Reset Demo Data
3. QueryOne lists generated records
4. System checks dependencies
5. Confirmation
6. Delete child demo records
7. Delete parent demo records
8. Registry updated
9. Run marked reset
```

---

# 107. Example User Journey — Production Protection

Environment:

```text
Production
```

User attempts:

```sql
DELETE FROM fleet_trip;
```

Result:

```text
Execution Blocked

Reason:
Raw SQL write is disabled in Production.

Operation : DELETE
Risk      : High
Policy    : Production Protection
```

Execution attempt tetap dapat dicatat sebagai blocked audit event.

---

# 108. Recommended Environment Defaults

## Development

```text
SELECT            ON
SQL INSERT        ON
SQL UPDATE        ON
SQL DELETE        Admin
ORM Create        ON
ORM Write         ON
ORM Unlink        Admin
Scenario Reset    ON
DDL               OFF
```

## Demo

```text
SELECT            ON
SQL INSERT        Policy
SQL UPDATE        Policy
SQL DELETE        Admin
ORM Create        ON
ORM Write         ON
ORM Unlink        Policy
Scenario Reset    ON
DDL               OFF
```

## Production

```text
SELECT            ON
SQL INSERT        OFF by default
SQL UPDATE        OFF by default
SQL DELETE        OFF
ORM Create        Policy
ORM Write         Policy
ORM Unlink        OFF by default
Scenario Reset    OFF
DDL               OFF
```

---

# 109. Architectural Decision Records

## ADR-001 — QueryOne Is a Separate Addon

Decision:

QueryOne menjadi addon terpisah.

Reason:

- reusable;
- no business coupling;
- independent security;
- independent release cycle.

## ADR-002 — Business Demo Logic Lives Outside QueryOne

Decision:

FleetOne demo logic berada pada `fleetone_demo`, bukan `queryone`.

## ADR-003 — ORM First for Business Demo

Decision:

Default creation of business records menggunakan ORM.

## ADR-004 — Raw SQL Remains Supported

Decision:

SQL tetap tersedia untuk reporting, diagnostics, bulk/technical work, migration, dan controlled data repair.

## ADR-005 — No DDL in Normal Runtime

Decision:

DDL diblokir default.

## ADR-006 — Every Execution Is Audited

Decision:

Successful, failed, dan blocked execution mempunyai execution record.

## ADR-007 — Demo Reset Uses Provenance Registry

Decision:

Reset berdasarkan registry, bukan pattern nama.

## ADR-008 — No Arbitrary Python/Shell Execution

Decision:

QueryOne bukan remote code execution platform.

---

# 110. Security Threat Model

QueryOne dianggap high-privilege addon.

Threat utama:

1. SQL injection;
2. privilege misuse;
3. accidental full-table UPDATE;
4. accidental DELETE;
5. production execution;
6. bypass melalui RPC;
7. arbitrary method invocation;
8. demo reset menghapus real data;
9. sensitive data exposure melalui SELECT;
10. denial of service melalui heavy query;
11. lock contention;
12. audit tampering.

Mitigasi:

- bind parameters;
- server-side checks;
- operation allowlist;
- production lock;
- approval;
- confirmation;
- timeout;
- row cap;
- immutable audit;
- stable demo registry;
- restricted groups;
- controlled handlers.

---

# 111. Full-Table Write Guard

Recommended enterprise enhancement:

Jika UPDATE/DELETE tidak mempunyai predicate yang dapat diverifikasi, classify sebagai critical/high risk.

Contoh:

```sql
UPDATE fleet_vehicle
SET active = FALSE;
```

QueryOne harus memberikan strong warning atau block sesuai policy.

Catatan:

Mendeteksi semantic safety arbitrary SQL tidak selalu sederhana; implementasi tidak boleh memberi false sense of security.

---

# 112. Read-Sensitive Data

SELECT pun dapat membocorkan:

- password hash;
- token;
- credential;
- personal data;
- private messages;
- medical data;
- payroll data.

Karena itu "SELECT only" bukan berarti unlimited read.

Future policy:

- blocked tables;
- blocked columns;
- approved query only;
- query owner/security scope.

---

# 113. Table/Model Denylist

Recommended settings:

```text
blocked_sql_tables
blocked_sql_patterns
```

Contoh class data yang dapat diblokir:

```text
authentication-related
secrets
session/token
credential
```

Implementasi denylist bukan satu-satunya security layer.

---

# 114. Query Approval Expiration

Future:

Approval dapat expired setelah:

- query berubah;
- addon version berubah;
- database environment berubah;
- policy berubah;
- configured number of days.

---

# 115. Scenario Documentation Standard

Setiap scenario harus memiliki:

```text
Purpose
Prerequisite
Models affected
Record volume
Execution mode
Rerun behavior
Reset behavior
Known dependencies
Expected output
```

---

# 116. Bridge Addon Documentation Standard

Contoh `fleetone_demo/README.md`:

```text
# FleetOne Demo

Requires:
- queryone
- fleetone_vehicle
- fleetone_driver
- fleetone_trip

Scenarios:
- Basic 10 Truck
- Standard 60 Truck
- Enterprise 200 Truck

Reset supported:
Yes
```

---

# 117. Deployment Procedure

General:

```text
1. Place queryone addon in custom addons path
2. Restart Odoo
3. Update Apps List
4. Install QueryOne
5. Assign QueryOne Administrator
6. Configure environment type
7. Configure policy
8. Install application demo addon if required
9. Run tests in non-production
10. Approve queries/scenarios
```

---

# 118. Upgrade Procedure

Saat update:

```text
1. Backup database
2. Deploy new code
3. Restart service
4. Upgrade queryone
5. Run automated tests
6. Verify security groups
7. Verify execution policy
8. Verify existing scenarios
9. Test SELECT
10. Test demo scenario on non-production DB
```

QueryOne tidak boleh otomatis menjalankan write scenario setelah module upgrade.

---

# 119. Uninstall Consideration

Uninstall QueryOne dapat menghapus QueryOne metadata.

Namun data bisnis yang pernah dibuat melalui ORM tidak otomatis harus dihapus.

Sebelum uninstall:

```text
reset demo scenario if desired
export audit if required
```

Uninstall hook tidak boleh melakukan destructive cleanup luas tanpa explicit design.

---

# 120. Operational Governance

Untuk organisasi enterprise, definisikan role:

## Developer

Membuat draft query/handler.

## Reviewer / Manager

Memvalidasi purpose dan scope.

## QueryOne Admin

Approve high-risk action dan environment policy.

## Demo Operator

Menjalankan approved scenario.

Pemisahan ini mencegah satu user mempunyai unrestricted write tanpa review.

---

# 121. Monitoring Metrics — Future

Possible metrics:

```text
executions/day
success rate
failure rate
average duration
slowest queries
write executions
production blocked attempts
scenario success
reset count
```

Bisa menjadi dashboard future.

---

# 122. Scheduler — Future, Not MVP

Jika suatu hari query dijalankan terjadwal, jangan menambahkan scheduler langsung ke query tanpa security design.

Future model:

```text
queryone.schedule
```

Tetapi scheduled write harus lebih ketat dibanding manual write.

---

# 123. AlertOne Integration — Future

Jika scheduled/critical execution gagal:

```text
QueryOne → queryone_alertone → AlertOne
```

Alert example:

```text
QueryOne scenario FleetOne Demo failed at Step 70.
Execution: QEX-001245
```

---

# 124. Audit Report — Future

Report dapat menunjukkan:

```text
Period
User
Query
Operation
Database
Success/Failed
Rows
Duration
Risk
Environment
```

---

# 125. Recommended Technical Decisions for v1

Untuk menghindari scope creep, v1 sebaiknya:

```text
YES
- SQL SELECT
- Controlled SQL write
- ORM create/write/unlink
- Query approval
- Execution log
- Query parameters
- Scenario
- Scenario run
- Demo record registry
- Reset
- Environment guard
- Timeout
- Result limit
- Registered handlers

NO
- DDL
- Shell
- Python eval
- Remote DB
- Full BI
- Full visual query builder
- Arbitrary scheduler
```

---

# 126. Core Workflow Summary

## Query Lifecycle

```text
Create
  ↓
Validate
  ↓
Approve
  ↓
Preview
  ↓
Execute
  ↓
Audit
```

## Demo Lifecycle

```text
Define Scenario
  ↓
Validate
  ↓
Run
  ↓
Create/Update Data
  ↓
Register Provenance
  ↓
Audit
  ↓
Optional Reset
```

---

# 127. Enterprise Architecture Summary

```text
┌───────────────────────────────────────────────┐
│                 QUERYONE UI                   │
│ Query | Scenario | Result | Audit | Config   │
└──────────────────────┬────────────────────────┘
                       │
┌──────────────────────▼────────────────────────┐
│             SECURITY & POLICY LAYER           │
│ ACL | Group | Approval | Risk | Env Guard    │
└──────────────────────┬────────────────────────┘
                       │
┌──────────────────────▼────────────────────────┐
│              EXECUTION SERVICES               │
│ Validator | SQL | ORM | Handler | Scenario   │
└──────────────┬───────────────────┬────────────┘
               │                   │
       ┌───────▼───────┐   ┌──────▼────────┐
       │ ODOO ORM      │   │ PostgreSQL    │
       │ Business API  │   │ Current DB    │
       └───────┬───────┘   └──────┬────────┘
               │                   │
               └─────────┬─────────┘
                         │
┌────────────────────────▼──────────────────────┐
│             AUDIT & PROVENANCE               │
│ Execution | Scenario Run | Demo Registry     │
└───────────────────────────────────────────────┘
```

---

# 128. Recommended Addon Family

Long-term ecosystem:

```text
queryone
│
├── queryone_alertone
│
├── fleetone_demo
├── clinicone_demo
├── onehr_demo
├── eam_demo
└── manufactureone_demo
```

QueryOne tetap independen.

---

# 129. Final Design Rules

Aturan final yang harus dipertahankan selama development:

1. QueryOne adalah technical platform addon terpisah.
2. QueryOne tidak menyimpan business-specific logic.
3. Business demo scenario berada pada bridge/demo addon.
4. ORM adalah default untuk business record.
5. Raw SQL tetap tersedia tetapi high privilege.
6. SQL write tidak boleh enabled secara longgar di production.
7. DDL bukan fitur normal.
8. Multi-statement default blocked.
9. Parameter harus dipisahkan dari SQL text.
10. Tidak ada arbitrary Python atau shell execution.
11. Server-side security wajib pada setiap action.
12. Semua execution diaudit, termasuk blocked attempt penting.
13. Query edit membatalkan approval.
14. Demo record provenance wajib untuk safe reset.
15. Reset hanya menghapus record milik scenario.
16. Scenario mempunyai clear rerun policy.
17. Timeout dan row limit wajib.
18. Query result tidak boleh membebani database/browser tanpa limit.
19. Raw SQL write harus mempertimbangkan ORM cache consistency.
20. QueryOne harus mudah di-extend tanpa memodifikasi core.

---

# 130. Recommended Development Starting Point

Urutan implementasi yang disarankan:

```text
01 Security groups
02 queryone.query.category
03 queryone.query
04 queryone.query.execution
05 settings/environment policy
06 validator
07 SQL SELECT executor
08 result preview
09 SQL write executor
10 approval + risk
11 ORM executor
12 query parameters
13 scenario
14 scenario step
15 scenario run
16 demo record registry
17 reset engine
18 registered handler
19 automated tests
20 first bridge addon: fleetone_demo
```

Dengan urutan tersebut, fondasi security dan audit tersedia sebelum fitur destructive dibangun.

---

# 131. Reference Implementation Principles from Odoo 19

Desain ini mengikuti prinsip resmi Odoo 19 bahwa:

- `env.cr` adalah cursor transaction database aktif dan dapat digunakan untuk SQL execution;
- raw SQL melewati ORM dan Odoo security rules sehingga harus digunakan secara hati-hati;
- SQL parameter tidak boleh dibuat dengan string concatenation/interpolation;
- Odoo menyediakan `odoo.tools.SQL` untuk membantu membangun SQL composable dengan parameter yang benar;
- access/security decision pada public methods tetap harus divalidasi server-side;
- module dependency dideklarasikan melalui `__manifest__.py`.

Referensi resmi:

- Odoo 19 ORM API:  
  https://www.odoo.com/documentation/19.0/developer/reference/backend/orm.html

- Odoo 19 Security:  
  https://www.odoo.com/documentation/19.0/developer/reference/backend/security.html

- Odoo 19 Module Manifests:  
  https://www.odoo.com/documentation/19.0/developer/reference/backend/module.html

---

# 132. Closing Architecture Statement

QueryOne harus dipandang sebagai **controlled execution platform**, bukan sekadar form yang mempunyai field SQL dan tombol Execute.

Versi sederhana seperti:

```text
Text Field → cr.execute()
```

memang dapat bekerja secara teknis, tetapi belum memenuhi kebutuhan enterprise.

Enterprise QueryOne harus menyediakan:

```text
Definition
+ Validation
+ Security
+ Approval
+ Policy
+ Transaction Safety
+ Execution
+ Audit
+ Demo Provenance
+ Reset
+ Extension Architecture
```

Dengan desain ini, QueryOne dapat menjadi fondasi reusable untuk pembuatan demo data, diagnostics, migration support, data repair, developer tooling, dan controlled data operation pada seluruh ecosystem Odoo 19 CE tanpa mencampurkan technical utility dengan business process aplikasi lain.

---

# 133. Baseline Approval

Dokumen ini menetapkan baseline arsitektur:

```text
Product      : QueryOne
Addon        : queryone
Target       : Odoo 19 CE
Architecture : Generic Technical Platform
Primary Use  : Query + ORM + Demo Data + Scenario + Audit
Status       : READY FOR DEVELOPMENT DESIGN
```

Perubahan yang menyentuh prinsip berikut harus dianggap architectural change dan dicatat dalam ADR baru:

```text
security model
execution boundary
DDL support
arbitrary code execution
remote database support
transaction behavior
demo reset provenance
business-addon dependency direction
```

---

**END OF MASTER SPECIFICATION**
