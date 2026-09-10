# Cross-Addon Scenario Matrix

| Hero | Intended chain | Current build rule |
|---|---|---|
|A Normal|Unit → Driver → Assignment → Trip → Meter/Fuel → history|same Hero identity reused; no silo masters|
|B Preventive Maintenance|Unit/Meter → PM → Tickler/Repair → Workshop → History → Reporting|owner workflow only|
|C Fuel / Fluid Exception|Unit → meter/fuel/fluid exception → Alert → Reporting/KPI/Dashboard|Alert/analytics evidence only through owners|
|D Governance / Compliance|Unit/Driver → license/document/insurance/contract → compliance/alert|source expiry/state semantics|
|E Recall|canonical Recall → unit lines → RO/Tickler → Workshop/History → progress|`fleetone_recall` remains canonical owner|
|F AI Predictive|historical owner evidence → AI feature/scoring/explanation/forecast|AI owner service only; no private token import|







