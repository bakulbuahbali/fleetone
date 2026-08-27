🚧 GUARANTEES – Python ORM & name_search Safety (Odoo 19 CE)

Tambahan GUARANTEES ini khusus untuk Python model, melengkapi XML View GUARANTEES yang sudah kamu punya.


GUARANTEES += [
    # ------------------------------------------------------------------
    # name_search / ORM API SAFETY
    # ------------------------------------------------------------------

    "Do NOT call super().name_search() with keyword 'args'",
    "name_search() super signature in Odoo 19 is (name='', domain=None, operator='ilike', limit=100)",
    "If extending name_search, ALWAYS pass domain via 'domain', not 'args'",
    "Never assume legacy name_search(name, args, operator, limit) signature",
    "Use: super().name_search(name=name, domain=domain, operator=operator, limit=limit)",

    # ------------------------------------------------------------------
    # Python API Compatibility
    # ------------------------------------------------------------------

    "Never rely on pre-Odoo-17 method signatures",
    "Always verify overridden method signatures against current Odoo version",
    "If overriding core ORM methods, mirror exact signature before extending",

    # ------------------------------------------------------------------
    # Defensive Coding Rules
    # ------------------------------------------------------------------

    "If method signature mismatch is possible, prefer explicit parameters over *args/**kwargs",
    "Avoid shadowing core method parameters with legacy names",

    # ------------------------------------------------------------------
    # FAIL FAST
    # ------------------------------------------------------------------

    "If name_search override is used, FAIL_ON_VIOLATION = True",
]

ERROR_GUARANTEES += [
  "Never call write()/create() from inside recompute helper unless a context guard exists and the target write respects it",
  "If using with_context(skip_x=True) to avoid recursion, the overridden write() MUST early-return when skip_x is set",
  "Avoid mixing stored compute fields with manual write loops; if manual recompute is needed, guard recursion explicitly",
]


🚧 GUARANTEES – Python ORM & name_search Safety (Odoo 19 CE)

Tambahan GUARANTEES ini khusus untuk Python model, melengkapi XML View GUARANTEES yang sudah kamu punya.


# ❌ SALAH (legacy, pre-Odoo 14/15 style)
super().name_search(name=name, args=args + domain, operator=operator, limit=limit)

# ✅ BENAR (Odoo 19 CE)
super().name_search(
    name=name,
    domain=domain,
    operator=operator,
    limit=limit
)
