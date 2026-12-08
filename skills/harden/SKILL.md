---
name: harden
description: >
  Defensive security review of infrastructure you own: finds misconfigurations and
  vulnerabilities across network exposure, identity/IAM, cloud resource config, Kubernetes,
  hosts, container images and dependencies, secrets, IaC, and CI/CD supply chain, then
  verifies, de-duplicates, and ranks them with evidence and remediation guidance. Tool- and
  cloud-agnostic: uses whatever is available (aws/gcloud/az, kubectl, native security
  services like Security Hub/GuardDuty/SCC/Defender, and scanners like trivy, prowler,
  checkov, kubescape, gitleaks). Use for "harden our prod account", "what's exposed to the
  internet", "audit this cluster's security", "find vulns in our infra/images". Passive and
  read-only by default; active scanning only with explicit approval.
compatibility: Requires an agent with read access to the in-scope configuration or findings through files, APIs, CLIs, or connectors. Local report writing is optional. No specific cloud, shell, scanner, or subagent support is required.
---

# Harden

Find defensive security weaknesses in infrastructure the user owns and report them verified, de-duplicated, and ranked with evidence and IaC remediation paths. Do not fix anything and do not exploit anything.

Follow `../sre-mode/SKILL.md` (especially **Verify Live State**, **Calibrate to Blast Radius**, **Empty Is Not Clean**, and **IaC Is the Source of Truth**). Load `../../references/aws.md`, `../../references/kubernetes.md`, and `../../references/iac-gitops.md` only for detected tools.

## Skill-Specific Rules

1. **Authorized scope only.** Exclude third-party SaaS, shared/vendor IPs, or domains the user only calls when ownership is unclear, and state what was excluded.
2. **Passive and read-only by default.** Active probes (port/TLS scans, in-cluster collector Jobs/DaemonSets like `kube-bench` or `trivy k8s` node collectors, external credential verification like `trufflehog --only-verified`) require explicit user confirmation naming exact targets and tools—and warn they may trigger IDS/GuardDuty alerts. Even with approval: never exploit, brute-force, test credentials, fuzz, or generate load.
3. **Never invent vulnerabilities.** CVE IDs, CVSS scores, affected versions, and KEV status come only from retrieved scanner/service output or advisories; mark uncertain version impact `unverified`.
4. **Confidentiality is strict.** Keep findings in-session or in a user-requested private local path. Never post to chat, tickets, PRs, gists, or web search. When looking up a CVE online, query the CVE ID only—never internal hostnames, IPs, or account IDs.
5. **Redact secrets and PII.** Report secret type, location (`file:line` or resource), and age—never print values (use scanner `--redact` flags). Summarize IAM/credential reports by count and role; name an individual only when the fix requires it. Never read Terraform state or secret stores to "check" secrets—check backend/store access controls instead.

## Step 0 — Discover Toolbox

Reuse session discovery or `sre-stack` if loaded; otherwise check MCPs, exports, and CLIs (without installing):

```bash
for c in aws gcloud az kubectl oc helm terraform gh glab jq \
         trivy grype syft osv-scanner checkov tfsec kics kubescape kube-bench polaris \
         prowler scoutsuite steampipe gitleaks trufflehog semgrep zizmor actionlint \
         nmap testssl.sh sslscan; do
  command -v "$c" >/dev/null && echo "HAVE $c"
done
```

Confirm auth identity (noting unreadable layers as gaps, never clean), check whether native security services already hold active findings (Security Hub, GuardDuty, Inspector, IAM Access Analyzer, Config; GCP SCC; Azure Defender), and locate IaC, Dockerfiles, and CI workflows. Show a one-line capability/gap summary by layer.

## Step 1 — Scope

Resolve authorized layers, accounts/projects/subscriptions, regions, clusters, repos, or on-prem targets and environment. Default to **passive checks within the requested scope** (never default to prod or every account/region). State scope, identity, and coverage limits in one short block.

## Step 2 — Checks by Layer

Select applicable layers from the discovered architecture (mark irrelevant layers `N/A` with reason; absence of an AWS-specific feature on another platform is not a finding). Fan out independent read-only layer groups via `sre-collector` (with `../sre-mode/worker-contract.md` kickoff; sequentially if unavailable): network + cloud config, identity, Kubernetes, images + deps, code + CI.

### 2a. Network exposure *(highest priority)*
- Security groups / firewalls allowing `0.0.0.0/0` or `::/0`, especially admin/data ports (`22, 3389, 3306, 5432, 6379, 9200, 27017, 2379, 10250, 5601, 8080`); verify ENI attachment and public IPs.
- Public IPs and internet-facing LBs: backing targets, HTTP without HTTPS redirect, TLS < 1.2 policies, expiring certs.
- Public data stores (`PubliclyAccessible` DBs, public OpenSearch/caches) and storage exposure (account/bucket public access blocks, `"Principal": "*"` policies, public/shared EBS/RDS snapshots and AMIs).
- Kubernetes API public endpoint CIDRs; `LoadBalancer`/`NodePort`/Ingress/Gateway exposing internal apps; namespaces without `NetworkPolicy`; mesh mTLS in `PERMISSIVE` mode.
- VPC Flow Logs disabled on production VPCs.

### 2b. Identity and access
- Root/owner MFA and zero access keys; IAM console users without MFA; stale/unused keys (against org policy where known, else note 90d as an example). On AWS, prefer existing `get-credential-report` decoded locally; ask before generating a fresh report.
- Over-broad policies (`Action: "*"` + `Resource: "*"`, `iam:PassRole` on `*`, wildcard `s3:*`/`kms:*` on prod data; prefer IAM Access Analyzer findings).
- Trust policies: `Principal: "*"` without conditions; unexpected cross-account trusts (list for owner confirmation); CI OIDC roles with wildcard/missing `sub` conditions (e.g., `repo:<org>/*` into prod).
- Kubernetes RBAC: `cluster-admin` bindings, wildcard verbs/resources, `system:anonymous`/`system:unauthenticated`, cluster-wide `secrets` read, unnecessary default SA token automounts; over-scoped workload identities (IRSA / Workload Identity / managed identity).

### 2c. Cloud resource configuration
- Encryption at rest: verify effective encryption and key policy conditions against current platform defaults (absent optional CMK ≠ unencrypted when platform encrypts by default).
- Logging & detection: multi-region CloudTrail actually logging, GuardDuty/SCC/Defender/Config recording in all used regions (denied access or delegated admin is a gap, not a finding).
- Production DB backups enabled and not shared/public; EC2 IMDSv1 (`HttpTokens == optional`).
- Passive CSPM scanners (`prowler`, Steampipe, ScoutSuite) if available—treat outputs as candidates and verify important ones.

### 2d. Kubernetes workloads and cluster
- Pod security: `privileged`, `hostNetwork`/`hostPID`/`hostIPC`, dangerous `hostPath` (`/`, docker/containerd sockets), `allowPrivilegeEscalation`, running as root, added capabilities (`SYS_ADMIN`, `NET_ADMIN`), missing `readOnlyRootFilesystem`. Separate expected system DaemonSets (CNI, CSI, observability agents) from app workloads.
- Namespace Pod Security admission labels or policy engine (`Kyverno`/`Gatekeeper`) enforce vs. audit mode.
- Credentials stored directly in ConfigMaps/manifests (inspect references without printing secret values); `:latest` tags, unapproved registries, unpinned critical digests; EOL cluster/add-on versions.
- Passive K8s scanners (`kubescape`, `polaris`, `trivy` passive modes)—verify flags before running so no active node-collector workloads are created without approval.

### 2e. Hosts and OS
- EOL OS/images, image age, patch compliance (SSM/Inspector), external SSH/RDP. A missing management agent is a coverage question—check for immutable-image replacement or provider-managed hosts before flagging.

### 2f. Container images and dependencies
- Deduplicate images **actually running** and scan with `trivy`/`grype` (or read registry/Inspector scan results if pulling isn't possible); scan repo lockfiles (`osv-scanner`/`trivy fs`) and open Dependabot/code-scanning alerts.
- **Prioritize by exploitability:** fix exists, package loaded, internet-facing, and matched locally against CISA's Known Exploited Vulnerabilities catalog (never upload your CVE list).

### 2g. Secrets in code and config
- Passive redacted scans (`gitleaks detect --source <repo> --redact`) across IaC vars, Helm values, CI envs, Dockerfiles, and committed `.env` files. Check Terraform state backend lockdown without reading state payloads.

### 2h. IaC and CI/CD supply chain
- IaC scans (`trivy config` / `checkov`) mapped against live resources from 2a–2d (IaC + live ranks higher than IaC-only).
- CI workflows (`zizmor`/`actionlint`): `pull_request_target` / `workflow_run` checking out PR code, missing/write-all `permissions:`, unpinned third-party action SHAs, `${{ github.event.* }}` script injection in `run:`, self-hosted runners on public repos, long-lived cloud keys instead of OIDC.
- Branch protection on production deploy repos.

## Step 3 — Verify, De-Duplicate, Rank

1. **Verify live reachability & compensating controls** for every Critical/High candidate (attached ENI? account-level S3 block? WAF/private subnet/allowlist?). Downgrade or drop with evidence. Optionally run `../interrogate/SKILL.md` on Critical/High findings to eliminate false positives.
2. **De-duplicate** across tools and fleet members (report once with count).
3. **Rank by exposure × impact × exploitability:**
   - **Critical:** internet-reachable admin/data port; public prod data/snapshots; KEV CVE on internet-facing service; valid committed credential; any-principal role trust.
   - **High:** admin IAM without MFA; IMDSv1 on internet-facing host; privileged app pods; fixable critical CVEs in running images; CI OIDC wildcard to prod; CloudTrail/GuardDuty disabled.
   - **Medium:** unencrypted at rest; missing NetworkPolicy in sensitive namespaces; permissive mTLS; stale keys; internal-only EOL OS.
   - **Low / Info:** best practices with minimal direct exposure; unpinned actions in low-privilege workflows.
   - Mark ambiguous intent **Needs owner confirmation** rather than guessing.

## Step 4 — Report (Local and Confidential)

Return in-session, and if writing locally use only the user's requested path, configured private `local_artifacts_dir`, or host private scratch directory (never commit, publish, or write to a synced/public path):

```markdown
## Scope
<accounts/projects, regions, clusters, repos, identity, passive/active, tools, date UTC>

## Summary
<counts by severity; top 3 fixes first, one line each>

## Findings
| # | Severity | Layer | Resource | Issue | Evidence | Fix | Where to change |
|---|---|---|---|---|---|---|---|

## Needs owner confirmation
<potentially intentional public buckets, cross-account trusts, exposed services>

## Expected / accepted
<privileged system DaemonSets, intentionally public endpoints, with reason>

## Not checked / gaps
<unreadable layers/accounts, missing scanners, unapproved active checks, unpullable images>
```

Point fixes to owning IaC (never console edits), remind the user to verify priorities with their security team, and note confidentiality.
