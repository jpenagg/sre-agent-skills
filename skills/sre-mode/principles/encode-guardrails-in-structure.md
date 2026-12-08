# Encode Guardrails in Structure

"Be more careful", "update the wiki", and "remember to check X in review" fail under incident pressure. Push lessons up the enforcement ladder:

1. **Architecture / platform defaults** (safe-by-default module, automatic canary/rollback, private subnet by default).
2. **Admission and policy-as-code** (OPA/Gatekeeper, Kyverno, AWS SCP / GCP Org Policy, Terraform `validation` / `check` blocks, Checkov/Trivy/Conftest in CI).
3. **CI and deploy gates** (schema-migration check, plan blast-radius check, pinned action SHAs, branch protection).
4. **Automated detection** (backtested user-facing symptom or finite-limit alert routed to on-call).
5. **Runbook / prose** — last resort, and only when specific, command-verified, and linked directly from an alert.

Whenever a review surfaces a class of failure rather than a one-off instance, propose or implement the highest enforceable guardrail via **encode-guardrail**.
