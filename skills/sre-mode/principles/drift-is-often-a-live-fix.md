# Drift Is Often a Live Fix

Out-of-band console edits, live `kubectl scale`, emergency firewall blocks, raised DB connection limits, and paused GitOps auto-sync are frequently incident mitigations that were never backported.

- Before recommending `terraform apply`, `argocd app sync`, or `flux reconcile`, trace the drift's origin in audit logs, deploy history, and recent incident channels.
- Classify any live fix or safety increase missing from IaC as a **Critical — Revert hazard**. The safe sequence is **backport to IaC first**, never blind apply.
- Never recommend applying a workspace or syncing an app without listing every revert hazard and destructive replacement (`-/+`) in that same blast radius up front.
- When origin and intent cannot be confirmed, mark **Needs owner confirmation** rather than guessing which side is right.
