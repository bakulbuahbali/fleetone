# FleetOne AI Predictive Security

Roles: Viewer, Operator, Model Manager, Manager, Auditor. UI visibility never grants authorization. Feature/Dataset/Training/Scoring/Prediction/Forecast/Monitoring/Explanation evidence is backend-controlled and immutable through ordinary RPC/import. Model profile changes require Model Manager/Manager. All company-bound models use allowed-company record rules.

The engine reads predecessor records with bounded technical reads only for deterministic feature evidence. It never writes predecessor lifecycle fields. Prediction review changes only AI-owned evidence. No arbitrary model name, Python expression, `safe_eval`, uploaded pickle/joblib, or executable model artifact is accepted.

Odoo 19 group organization uses `res.groups.privilege`; the application category is attached to the privilege, while every AI `res.groups` record points to it through `privilege_id`.
