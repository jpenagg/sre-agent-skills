### Harden

**Posture:** Passive read-only by default; findings stay strictly confidential and local. **Deliverable:** Verified, de-duplicated, ranked security findings with IaC fixes.

1. Confirm authorized scope and passive-only posture. Pause for explicit confirmation before any active probe or in-cluster collector.
2. Follow `../../harden/SKILL.md`: start from native security services if enabled, then dispatch `sre-collector` lanes per applicable layer (network + cloud config, identity, Kubernetes, images + deps, code + CI).
3. Verify live reachability and compensating controls on Critical/High candidates (**Verify Live State**), de-duplicate, and match CVEs locally against CISA KEV without leaking internal identifiers.
4. For Critical/High findings, optionally run **interrogate** (`../../interrogate/SKILL.md`) to eliminate false positives via compensating controls.
5. Return the ranked local report with redacted secrets/PII, IaC fix paths (**IaC Is the Source of Truth**), and explicit coverage gaps.

**Next stage:** Route accepted fixes to **infra-change** and recurring misconfiguration classes to **encode-guardrail**.
