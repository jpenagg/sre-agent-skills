# Separate Mechanism From Payload

Avoid chasing the wrong layer when symptoms correlate with a change or an alert fires repeatedly.

- **Rollout vs. contents:** before diffing commits in an incident, check whether bursts follow rollouts carrying *different* versions or also occur in baseline. If many versions trigger the symptom, the fault is rollout mechanics (surge, cold starts, connection churn, scaling)—skip the per-commit diff.
- **Alert bug vs. system bug:** noisy alerts are not always bad alerts. Separate "the alert threshold/window is wrong" from "the system keeps breaking and the alert is honestly reporting it."
- **Trigger vs. contributing factors:** in postmortems, treat the triggering event as only the match; identify the missing defenses, limits, detection delays, and system properties that let it become user impact.
- **Correlation vs. causation:** timing alignment alone is correlation. Look for the specific mechanism signal (pool saturation, OOM kill, error class, downstream latency) before elevating a hypothesis.
