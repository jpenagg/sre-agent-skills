# Claims Are Not Evidence

What people write in Slack/Teams, incident tickets, status pages, handoffs, or AI summaries—and what automated recommenders or scanners claim—is a **claim**, not proof.

- Check every pivotal claim against primary data (metrics, logs, audit trails, live describe/get calls, git history).
- Label every timeline row and causal statement explicitly: **Verified** (retrieved primary data), **Reported** (stated by a person/tool, unchecked), or **Inferred** (reasoning from verified facts).
- Watch for common distortions: chat message timestamps lag actual action times; "mitigated" in chat may still show elevated errors live; a rollback flushes caches and restarts processes so recovery after rollback does not automatically prove the reverted commit caused the fault.
- When primary data contradicts the team's narrative or a native recommender, say so plainly with the numbers.
