# Calibrate to Blast Radius

A tier-1 customer-facing payment API and an internal nightly batch job do not share the same readiness bar; an internet-reachable database port and an internal hardening best practice do not share the same urgency.

- Establish **exposure × impact × exploitability** (or service criticality tier and failure impact) before ranking findings.
- Order reports by **risk and blast radius first**: active incidents, revert hazards, destructive pending changes, under-provisioned saturation, detection gaps, and internet-reachable exposures come before cost savings or hygiene.
- Match verification depth to irreversibility: one-way doors (stateful replacements, schema drops, DNS/IAM/network cutovers, tier-1 launches) earn `blast-radius` live checks and `interrogate` adversarial passes.
- Adjust severity for verified context (such as an intentionally public static-asset bucket) and state why.
