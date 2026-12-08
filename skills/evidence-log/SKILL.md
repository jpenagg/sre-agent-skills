---
name: evidence-log
description: >
  Keep an append-only UTC evidence and decision trail (TSV) for long incidents, multi-account
  audits, PRRs, or phased migrations so observations survive context compaction and feed
  cleanly into postmortems and on-call handoffs. Local and confidential by default. Use for
  /evidence-log or long-running SRE work.
disable-model-invocation: true
---

# Evidence Log

Keep one canonical, append-only UTC trail of key queries, live checks, hypotheses tested, and decisions. Built so another on-call engineer—or a follow-up `/postmortem` or `/oncall-handoff` run—can verify every claim without re-running the whole investigation.

## Format

A single TSV file with one row per checkpoint. Cells stay single-line; never paste secrets, PII, or raw multi-line dumps.

Columns (template at `references/evidence-log-template.tsv`):
- **ts_utc:** ISO-8601 UTC timestamp (`YYYY-MM-DDTHH:MM:SSZ`).
- **phase:** stage or lane (`discover`, `scope`, `metrics`, `logs`, `k8s`, `deploys`, `drift`, `blast-radius`, `interrogate`, `decision`, `start`).
- **source:** tool, API, repo, or channel queried (or `session` for a decision).
- **finding_or_decision:** plain one-line summary with exact retrieved numbers.
- **evidence:** exact command/query reference, `file:line`, resource ID, or local artifact path. Never a paragraph.
- **status:** `VERIFIED`, `REPORTED`, `INCONCLUSIVE`, `GAP`, `SUPERSEDED`, or `OPEN`.

## Logging a row

Use the helper `scripts/log.sh <logfile> <phase> <source> <finding_or_decision> <evidence> <status>` when shell access is available (it stamps UTC, initializes the header on first write, strips stray tabs/newlines, and neutralizes spreadsheet formula prefixes `=`, `+`, `-`, `@`). Otherwise append sanitized TSV rows directly.

Log meaningful checkpoints, not every trivial command:
- Scope and auth/identity confirmation.
- Each primary observation that enters a timeline, finding, or baseline check.
- Hypotheses tested and either supported or falsified.
- Gaps, retention limits, or blocked lanes.
- Phase handoffs and gated approvals.

When a new session or replacement agent resumes an existing log, write a `start` row naming the prior `ts_utc` range and current session context before appending new rows.

## Where it lives and confidentiality

- Keep the log local and **out of git** by default (in the user's configured `local_artifacts_dir` from `/setup-sre`, a requested path, or the host's private scratch directory—never a synced/public path).
- **Append-only.** Never edit or delete prior rows. If an earlier observation or hypothesis turns out wrong, append a new row superseding it with the new evidence.
- **Redact before logging.** No secret values, credentials, customer PII, or raw Terraform state; refer to colleagues by role.

## End-of-run check

Before handing back on a long run, spot-check that every pivotal number and hypothesis in your final report traces back to a `VERIFIED` row in the log, and that every `GAP` or `INCONCLUSIVE` row is carried into `Not checked / gaps`.
