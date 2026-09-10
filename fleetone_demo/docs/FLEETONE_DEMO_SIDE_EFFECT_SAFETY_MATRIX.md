# Side-Effect Safety Matrix

| Domain | Safe demo behavior | Forbidden shortcut |
|---|---|---|
|Email/SMS|display-only `example.invalid`; no send call|real destination or global mail mutation|
|Integration|inactive/safe configuration and source evidence only|outbound HTTP/webhook merely to make evidence|
|Mobile|source-owner safe contracts only|fake session/token/device identity|
|AI|public owner features/scoring/forecast actions|direct protected Feature/Prediction/Explanation create or private token import|
|Alerts|in-app owner-safe evidence where source route allows|direct protected event fabrication / external delivery|
|Reporting|source transactions then report owner run|direct `fleetone.reporting.line` insert|
|KPI|owner refresh|direct KPI snapshot insert|
|Dashboard|owner workspace refresh|direct metric snapshot insert|
## Demo Company outbound-enrichment firewall 19.0.1.0.19
Owned Demo Company creation uses the standard demo-install context and, where the runtime field exists, marks enrichment complete. The demo engine does not disable global Partner Autocomplete and does not invoke a real enrichment transport merely to create demo evidence.




