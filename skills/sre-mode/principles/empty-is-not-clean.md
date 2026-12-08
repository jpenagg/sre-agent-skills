# Empty Is Not Clean

Never treat an empty query, zero count, or clean diff as proof that nothing happened or nothing is wrong.

Before concluding absence, check:
1. **Identity and scope:** right cloud account, project, subscription, region, cluster, namespace, workspace, or escalation policy.
2. **Auth and permissions:** expired token, read-only role lacking `describe`/`list` on a resource class, or delegated admin account hiding findings.
3. **Instrumentation and naming:** metric not collected (such as EC2 memory without an agent), renamed metric, wrong label/tag key, or disabled high-cardinality tag.
4. **Retention, caps, and ignores:** expired Kubernetes events or previous-container logs, truncated log/event search hitting a result cap, trimmed deploy history, `-refresh=false`, or broad `lifecycle { ignore_changes }`.

If any of those could explain the empty result, record a **Gap** (or `not measured` / `insufficient data`) instead of `none` or `0`.
