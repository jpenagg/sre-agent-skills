# IaC Is the Source of Truth

Console fixes create drift and get silently overwritten on the next deploy.

- Locate the Terraform/OpenTofu module, Pulumi stack, Helm values, Kustomize overlay, alert mixin override, or CI workflow that owns each resource and cite `file:line`.
- For generated rules or vendored charts, point to the override/values layer—not generated output.
- If a resource or alert is genuinely UI-managed or unmanaged, say so explicitly and recommend bringing it under IaC or documenting the exception rather than hiding the gap.
- Never apply live changes during read-only reviews; even in `infra-change` workflows, deliver small reviewable IaC PRs with plan output and rollback steps.
