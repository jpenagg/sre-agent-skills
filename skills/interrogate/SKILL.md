---
name: interrogate
description: >
  Adversarial verification for SRE conclusions, reports, and infrastructure plans: dispatches
  independent read-only reviewers (optionally across multiple models when configured) to
  disprove an incident hypothesis, test compensating controls on security findings, break a
  readiness or migration plan, or uncover hidden revert hazards in a drift or IaC review.
  Only objections backed by real queries, commands, or file:line evidence survive. Use for
  /interrogate, "challenge this RCA", "red-team this migration plan", or "check blind spots".
disable-model-invocation: true
---

# Interrogate (Adversarial SRE Verification)

Actively try to falsify an SRE conclusion, audit verdict, or infrastructure change plan before acting on it. **An objection survives only when backed by retrieved evidence** (query output, live API response, rendered plan, or exact `file:line`). Report verified objections; never apply fixes.

Read-only. Every reviewer obeys `../sre-mode/worker-contract.md` strictly (no live mutations, no active probes, no secret/PII leaks).

## Frame

Name the target artifact and restate its central claim in 2–4 lines:
- **Incident / Postmortem:** the leading root-cause hypothesis, timeline, and mitigation narrative.
- **IaC PR / Migration / PRR:** the proposed change or `Ready` verdict and its core safety assumptions.
- **Drift / Harden / Right-Size / Alert Audit / Cost Spike:** top recommendations—especially `Reconcile live to IaC`, Critical/High findings, downsize/delete calls, or cleanup actions.

## Dispatch Reviewers

Check `interrogate panel` in the user's `sre-stack` rule if present. When multiple models are configured and supported by the host, spawn one fresh reviewer per entry (cross-model panels catch distinct blind spots); otherwise spawn 1–2 fresh reviewers on the active model with distinct challenge angles. If delegation is unavailable, run the falsification pass explicitly in the main thread using fresh checks.

Start every reviewer prompt with `Read <path>/worker-contract.md first.` Include scope, target artifact, central claim, and the matching challenge prompt:

- **Incident hypothesis / postmortem:**
  > Attempt to disprove the leading cause. Check for competing explanations, baseline recurrence, timing mismatches, rollout mechanics mistaken for code bugs, or recovery beginning before mitigation. Every objection requires a real query, command, or timeline contradiction. Exclude speculation.
- **IaC PR / migration / PRR:**
  > Attempt to break this change or launch plan. Hunt forced replacements, downtime windows, unbackported live drift, non-reversible rollbacks, quota/connection-math overflows, single points of failure, and missing lifecycle guards. Every objection requires a rendered plan, live check, or exact `file:line`. Exclude style nits and triggerless hypotheticals.
- **Harden / drift / right-size / alert-audit / cost-spike:**
  > Challenge the top recommendations. Look for compensating controls or unattached resources that invalidate security findings, live incident fixes that a `Reconcile live to IaC` step would undo, or missed peaks, non-linear limits, commitments, and real incidents that a sizing/alert/cleanup proposal would break. Back every objection with retrieved data.

Each reviewer returns: objection title, exact command/query or `file:line`, observed output, and how it alters the central claim. `"No verified objections"` is a valid result.

## Re-Verify

In the main thread, re-verify every objection directly against its command, query, or file reference. Keep only objections where the evidence holds and materially changes a verdict, severity, or sequence. De-duplicate shared root causes and record dropped objections with brief reasons.

## Report

- **Claim under test:** restated verdict or plan.
- **Verified objections:** command/reference, observed output, impact on original conclusion, and reviewer/model (or `"No verified objections"`).
- **Dropped:** count per reviewer and reason (unproven, wrong scope, style nit, already mitigated).
- **Revised verdict:** keep, narrow, downgrade, or hold based strictly on verified objections.
