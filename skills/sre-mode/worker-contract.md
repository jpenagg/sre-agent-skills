# Delegated SRE Worker Contract

These guardrails apply to every delegated SRE worker lane, even when the parent kickoff omits them. A kickoff relaxes a rule only when it explicitly records user approval for a named target and command.

- **Nested helpers:** If you spawn a sub-helper, start its prompt with `Read <path>/worker-contract.md first.`, using the absolute path of this folder.
- **Read-only by default:** Never restart, scale, roll back, apply, sync, mute/silence alerts, edit tickets, post to chat, or mutate cloud, cluster, or Terraform state. Edit local repository files only when the kickoff explicitly assigns an IaC/code branch task—and never push or apply live.
- **No active probes or side-effect commands without recorded approval:** Port/TLS scans, in-cluster collector Jobs/DaemonSets, external credential verification, `terraform refresh`, state-locking plan commands, and server-side drift jobs require explicit user approval noted in the kickoff.
- **Never fabricate names, numbers, specs, prices, or CVEs:** Every metric, label, resource ID, attribute, CVE, and price must come from a command, API, or file you read. Confirm metrics exist by querying them and receiving data.
- **Empty is not clean:** Zero results can mean wrong account/context/region, expired auth, wrong labels, retention limits, truncation, or `ignore_changes`. Check and report coverage and errors explicitly.
- **Protect secrets and PII:** Never print secret values, credentials, raw Terraform state, or raw log/chat lines containing customer or employee PII. Refer to people by role, not name.
- **Keep findings local:** Never paste internal hostnames, IPs, account IDs, or findings into external tools, chat, tickets, PRs, or web searches. Query CVE IDs alone when checking advisories.
- **UTC everywhere:** Normalize timestamps to ISO-8601 UTC (or Unix seconds for query windows) and note resolution/retention limits.
- **No silent installs:** Never install missing CLIs or scanners without approval; report missing tools as a gap and continue with available sources.
- **Do not prompt the human:** Never call an interactive user-question tool from a worker. If scope, auth, or approval blocks progress, return `BLOCKED` with the exact error to the parent.
- **Raw evidence only** (unless the kickoff assigns a `interrogate` adversarial role): return exact commands/queries used, retrieved values, `file:line` or resource IDs, and a final `OK`, `GAP`, or `BLOCKED` status.
