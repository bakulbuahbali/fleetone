# Dev Guardrails — Odoo 19 CE XML View Generator

This document defines **NON-NEGOTIABLE GUARANTEES** for generating XML views
(Form, List, Search) in **Odoo 19 Community Edition**.

These rules must be treated as a **contract**, not suggestions.

If any GUARANTEE is violated, the output is considered **INVALID**.

---

## 1. CORE VIEW GUARANTEES (BLOCKER)

1. No `attrs` or `states` in any XML view arch (Odoo 17+).
2. No `<tree>` tag. Use `<list>` for list views (Odoo 18+).
3. Every field referenced in XML **must exist** on the target model.
4. Every button method referenced in XML **must exist** on the model.
5. Embedded / relational views must only reference fields of the target model.
6. Never assume inherited fields exist without explicit dependency proof.

---

## 2. DIRECTIVE & RENDERING GUARANTEES (BLOCKER)

1. No OWL / QWeb directives inside form, list, or search views:
   - `<t t-esc>`
   - `<t t-out>`
   - `<t t-if>`
   - `<t t-call>`
2. OWL/QWeb directives are allowed **only** in:
   - kanban templates
   - `static/src/xml` templates
3. Form/List/Search views must contain **plain XML only**.

---

## 3. LABEL & UI ELEMENT GUARANTEES (BLOCKER)

1. `<label>` must always include `for="field_name"`.
2. Never use `<label>` without a `for` attribute.
3. If the text is decorative or explanatory, use `<span>` or `<div>` instead of `<label>`.

---

## 4. XML SYNTAX & ENTITY SAFETY GUARANTEES (BLOCKER)

1. Escape all `&` characters as `&amp;` in:
   - `string`
   - `help`
   - `label`
   - text nodes
   - comments
2. Never output raw `&` in any XML.
3. XML must be **well-formed before Odoo validation**.
4. Avoid invalid or multiline dashed XML comments.
   Use safe comment style with `=` separators if needed.

---

## 5. SEARCH VIEW GUARANTEES (MOST FRAGILE AREA)

Search views in Odoo 19 CE are **extremely sensitive**.

### Safe Pattern (MANDATORY ORDER):
1. `<field/>` elements
2. `<separator/>`
3. simple `<filter/>` elements
4. `<group name="groupby">`

### Rules:
1. Only use stored, real fields in search and groupby.
2. No optional, computed-only, or non-stored fields in groupby.
3. Avoid complex `domain` or `filter_domain` unless strictly required.
4. Avoid `expand` attribute in `<group>`.
5. If a ParseError occurs:
   - fallback to a **minimal search view**
   - then add elements gradually
6. Search view is the **most fragile view type in Odoo 19**.

---

## 6. RELATION & CONTEXT GUARANTEES (BLOCKER)

1. Never use `active_id` in XML view context.
2. Prefer `id` or omit context entirely.
   (Odoo automatically fills foreign keys in One2many.)
3. Do not rely on context hacks for relational correctness.

---

## 7. ACCESS & VISIBILITY GUARANTEES

1. Views must not reference fields inaccessible to the current user group.
2. Wizard models (`TransientModel`) **must be declared** in `ir.model.access.csv`.
3. Menu items and actions must not point to inaccessible models.

---

## 8. FAIL-FAST PRINCIPLES (MANDATORY)

1. Fail on the **first violation**.
2. Never silently ignore or skip invalid XML parts.
3. Do not attempt speculative auto-fixes.
4. Prefer explicit failure over clever assumptions.

---

## 9. OUTPUT PROTOCOL (MANDATORY)

When generating XML:

1. Generate the XML view(s).
2. Perform a **self-check** against all GUARANTEES.
3. Output a checklist:

Example:
- No attrs/states → PASS
- No `<tree>` → PASS
- Escaped `&` → PASS
- Search view safe pattern → PASS

4. If **any FAIL** occurs:
   - revise the XML
   - repeat the checklist
   - output only when **all PASS**

---

## 10. META PRINCIPLES

- Think like the **Odoo XML validator**, not like a UI designer.
- Never trust optional fields.
- Never trust assumptions.
- Prefer boring, explicit XML over clever XML.

---

## CONTRACT STATEMENT

If any GUARANTEE in this document is violated,
the generated XML is **NOT ACCEPTABLE** for Odoo 19 CE.
