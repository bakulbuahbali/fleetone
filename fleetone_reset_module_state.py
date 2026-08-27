# -*- coding: utf-8 -*-

print("=" * 80)
print("FLEETONE — ODOO MODULE OPERATION STATE RECOVERY")
print("=" * 80)

Module = env["ir.module.module"].sudo()

blocking_states = [
    "to install",
    "to upgrade",
    "to remove",
]

# -------------------------------------------------------------------------
# 1. Show the modules currently blocking all module operations
# -------------------------------------------------------------------------

blocking_modules = Module.search(
    [("state", "in", blocking_states)],
    order="state, name",
)

print()
print("BLOCKING_MODULES_BEFORE_RESET:")
print("-" * 80)

if blocking_modules:
    for module in blocking_modules:
        print(
            f"{module.name:<45} "
            f"state={module.state:<12} "
            f"version={module.latest_version or '-'}"
        )
else:
    print("NONE")

# -------------------------------------------------------------------------
# 2. Show FleetOne Driver state before recovery
# -------------------------------------------------------------------------

driver_module = Module.search(
    [("name", "=", "fleetone_driver")],
    limit=1,
)

print()
print("FLEETONE_DRIVER_BEFORE_RESET:")

if driver_module:
    print(
        f"name={driver_module.name} "
        f"state={driver_module.state} "
        f"latest_version={driver_module.latest_version or '-'}"
    )
else:
    print("fleetone_driver NOT FOUND in ir_module_module")

# -------------------------------------------------------------------------
# 3. Use Odoo's own official transient-state recovery
#
# Odoo 19 provides button_reset_state() specifically for module operations
# that were interrupted unexpectedly.
# -------------------------------------------------------------------------

if blocking_modules:
    print()
    print("Running Odoo button_reset_state() ...")

    Module.button_reset_state()

    # This shell script is an administrative recovery operation.
    # Commit explicitly so the repaired states survive shell exit.
    env.cr.commit()

    print("button_reset_state(): DONE")
else:
    print()
    print("No transient module state requires resetting.")

# -------------------------------------------------------------------------
# 4. Verify database state after recovery
# -------------------------------------------------------------------------

blocking_modules_after = Module.search(
    [("state", "in", blocking_states)],
    order="state, name",
)

print()
print("BLOCKING_MODULES_AFTER_RESET:")
print("-" * 80)

if blocking_modules_after:
    for module in blocking_modules_after:
        print(
            f"{module.name:<45} "
            f"state={module.state:<12}"
        )
else:
    print("NONE")

driver_module = Module.search(
    [("name", "=", "fleetone_driver")],
    limit=1,
)

print()
print("FLEETONE_DRIVER_AFTER_RESET:")

if driver_module:
    print(
        f"name={driver_module.name} "
        f"state={driver_module.state} "
        f"latest_version={driver_module.latest_version or '-'}"
    )
else:
    print("fleetone_driver NOT FOUND")

print()
print("=" * 80)

if blocking_modules_after:
    print("RECOVERY_RESULT: FAIL")
    print("There are still modules in transient states.")
else:
    print("RECOVERY_RESULT: PASS")
    print("Module-operation queue is clean.")

print("=" * 80)