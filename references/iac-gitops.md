# IaC, Scanners & Deploy History Reference

Load only when Terraform/OpenTofu, IaC/security scanners, or git/CI deploy history is in scope. Prefer non-locking, read-only flags. Never run `terraform apply`, `terraform refresh`, `terraform import`, or `terraform state` mutations during read-only reviews.

## Terraform / OpenTofu Read-Only Drift Checks (`drift`, `blast-radius`)

```bash
# Check git baseline and working tree cleanliness first
git rev-parse --short HEAD
git status --porcelain

# Live-vs-state drift (non-locking, does NOT write state; verify backend allows -lock=false)
terraform plan -refresh-only -lock=false -no-color

# Code-vs-live pending changes
terraform plan -lock=false -no-color
```

*Trap:* Do not run `terraform init` if it downloads unknown plugins or mutates lockfiles without asking. If the backend forbids `-lock=false` or state read is denied, ask before locking or fall back to comparing HCL/tfvars directly against read-only cloud `describe-*` APIs.

## Deploy & Commit Correlation (`investigate`, `postmortem`, `oncall-handoff`)

```bash
# Durable deploy-repo history (survives capped cluster/tool rollout history)
git -C <deploy-repo> log origin/<branch> --since="<t0>" --until="<t1>" --date=iso-strict \
  --format='%cd|%h|%s' -- <app paths>

# Compare shipped commits between two image tags or SHAs (only when one deploy is suspect)
gh api repos/<org>/<repo>/compare/<old>...<new> \
  --jq '.commits[] | [.sha[0:8], .commit.author.date, (.commit.message|split("\n")[0])] | @tsv'

# Branch protection on production deploy repos
gh api repos/<org>/<repo>/branches/<branch>/protection
```

## Passive Security & IaC Scanners (`harden`)

```bash
# Container images & lockfiles (passive)
trivy image --severity HIGH,CRITICAL --ignore-unfixed --format json <image>
trivy config <dir>          # or: checkov -d <dir>
osv-scanner --lockfile=<file>

# Secrets in repo (redacted; never verify credentials against external providers without approval)
gitleaks detect --source <repo> --redact

# Local CISA KEV match (download catalog; match CVE IDs locally; never upload your CVE list)
curl -s https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json
```

*Active-mode warning:* Check installed scanner flags before running Kubernetes scanners (`kube-bench`, `trivy k8s` node collectors) or `trufflehog --only-verified`—any mode that creates cluster workloads, sends probes, or contacts external providers requires explicit user approval.
