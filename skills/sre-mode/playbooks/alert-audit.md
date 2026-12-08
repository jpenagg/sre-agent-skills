### Alert Audit

**Posture:** Read-only; audit alerts, never individuals. **Deliverable:** Per-alert verdicts with backtested proposals and bounded coverage gaps.

1. Confirm team/service/environment, alert sources, and lookback (default 30 days, minimum 14). State what any missing source costs.
2. Follow `../../alert-audit/SKILL.md`: dispatch `sre-collector` lanes for definitions/routes, firing history, paging/response history, and incidents.
3. Resolve actual notification routes and verify whether quiet alerts can fire (**Configured Is Not Tested**).
4. Classify verdicts, separate alert noise from recurring system faults (**Separate Mechanism From Payload**), and backtest proposed changes (**Backtest Before Proposing Numbers**).
5. Run a bounded coverage-gaps pass and return recommendations ranked by detection gaps first, then off-hours page load removed.

**Next stage:** Implement approved rule/mixin edits via **infra-change**.
