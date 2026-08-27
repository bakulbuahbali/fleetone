# FleetOne Integration — Stable Downstream Contracts

Integration #38 may be consumed by later addons but never depends on them.

- **Mobile #39** may call the same secured Integration backend actions and read permitted
  Event/Telemetry/Sync evidence. Mobile must not bypass API authentication, role checks,
  Run As User owner security or immutable evidence guards.
- **AI Predictive #40** may consume Integration Telemetry Messages, Event/Attempt outcomes
  and source/result identities as feature/evidence inputs. AI must not rewrite Integration
  evidence or become transport owner.

Stable public compatibility APIs also include the preserved Tracker Unit and Tracker Rate
external payload methods. Later addons must not redefine Tracker ownership around them.
