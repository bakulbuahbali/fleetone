
# Workflow Membuat Wizard di Odoo 19 Community Edition

Dokumen ini adalah panduan praktis (workflow) untuk membuat **wizard** di **Odoo 19 CE** secara rapi dan aman.

## Target Hasil Akhir

Kita akan punya struktur minimal seperti ini:

```text
my_module/
  __init__.py
  __manifest__.py
  security/
    ir.model.access.csv
  views/
    wizard_my_action_views.xml
  wizards/
    __init__.py
    wizard_my_action.py
```

---

## 1) Buat folder `wizards/`

Di root addon `my_module/`, buat folder:

```text
my_module/wizards/
```

---

## 2) Buat file `wizards/__init__.py`

Buat file:

```text
my_module/wizards/__init__.py
```

Isi:

```python
from . import wizard_my_action
```

---

## 3) Buat file Python wizard

Buat file:

```text
my_module/wizards/wizard_my_action.py
```

Isi contoh (TransientModel + tombol aksi):

```python
from odoo import fields, models, _
from odoo.exceptions import UserError


class WizardMyAction(models.TransientModel):
    _name = "my_module.wizard_my_action"
    _description = "My Action Wizard"

    name = fields.Char(string="Catatan", required=True, default="Draft")
    confirm = fields.Boolean(string="Saya yakin", default=False)

    def action_confirm(self):
        self.ensure_one()

        if not self.confirm:
            raise UserError(_("Centang 'Saya yakin' terlebih dahulu."))

        # Contoh penggunaan context saat wizard dipanggil dari record:
        active_model = self.env.context.get("active_model")
        active_ids = self.env.context.get("active_ids", [])

        # TODO: lakukan proses sesuai kebutuhan
        # records = self.env[active_model].browse(active_ids)
        # records.write({...})

        return {"type": "ir.actions.act_window_close"}
```

Catatan penting:
- Wizard harus memakai `models.TransientModel`.
- Kalau wizard dipanggil dari list/form record, biasanya context berisi `active_model` dan `active_ids`.

---

## 4) Buat file XML untuk wizard (view + action)

Buat file:

```text
my_module/views/wizard_my_action_views.xml
```

Isi contoh:

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>

  <!-- Form View -->
  <record id="view_wizard_my_action_form" model="ir.ui.view">
    <field name="name">my_module.wizard_my_action.form</field>
    <field name="model">my_module.wizard_my_action</field>
    <field name="arch" type="xml">
      <form string="My Action Wizard">
        <group>
          <field name="name"/>
          <field name="confirm"/>
        </group>

        <footer>
          <button name="action_confirm" type="object" string="Jalankan" class="btn-primary"/>
          <button string="Batal" special="cancel" class="btn-secondary"/>
        </footer>
      </form>
    </field>
  </record>

  <!-- Action -->
  <record id="action_wizard_my_action" model="ir.actions.act_window">
    <field name="name">My Action Wizard</field>
    <field name="res_model">my_module.wizard_my_action</field>
    <field name="view_mode">form</field>
    <field name="target">new</field>
  </record>

</odoo>
```

Catatan Odoo 19:
- Hindari penggunaan `attrs` dan `states`. Gunakan ekspresi langsung seperti `invisible="..."`, `readonly="..."`, `required="..."` bila diperlukan.
- Jika ada teks mengandung karakter `&` di value XML, wajib di-escape menjadi `&amp;`.

---

## 5) Update root `__init__.py` untuk import folder `wizards`

Update file:

```text
my_module/__init__.py
```

Contoh:

```python
from . import models
from . import wizards
```

Jika modul belum punya folder `models/`, cukup:

```python
from . import wizards
```

---

## 6) Pastikan XML wizard diload di `__manifest__.py`

Update bagian `data` pada:

```text
my_module/__manifest__.py
```

Contoh:

```python
'data': [
    'security/ir.model.access.csv',
    'views/wizard_my_action_views.xml',
],
```

---

## 7) Tambahkan akses wizard di `security/ir.model.access.csv`

Wizard tetap butuh ACL agar bisa dibuka/dipakai.

Contoh baris ACL (untuk user internal):

```csv
id,name,model_id:id,group_id:id,perm_read,perm_write,perm_create,perm_unlink
access_my_wizard,my wizard,model_my_module_wizard_my_action,base.group_user,1,1,1,1
```

---

## Checklist Cepat

- Folder `wizards/` dibuat
- `wizards/__init__.py` meng-import file wizard
- Wizard Python memakai `models.TransientModel`
- XML berisi view + action (target `new`)
- Root `__init__.py` meng-import `wizards`
- `__manifest__.py` meload XML wizard di `data`
- `ir.model.access.csv` ada ACL untuk model wizard
