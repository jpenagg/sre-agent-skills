### Infra Change (Safe IaC PR)

**Posture:** Local branch/worktree edits only; pause for explicit approval before pushing, opening a PR, or running any live `apply`/`sync`. **Deliverable:** Minimal validated IaC diff, `blast-radius` evidence, and rollback procedure.

1. Restate the goal, target environment(s), owning IaC/GitOps repo, and falsifiable verification check. Confirm a clean branch or worktree (never edit main directly).
2. Check for live drift or revert hazards in the target blast radius first (**Drift Is Often a Live Fix**; run a targeted `drift` check if live state is reachable).
3. Make the smallest change in the owning IaC, Helm values, Kustomize overlay, or rule override (**IaC Is the Source of Truth**). Leave unrelated resources untouched.
4. Run non-mutating validation locally (`terraform fmt -check`, `terraform validate`, `terraform plan -lock=false`, `helm template` / `kustomize build`, `promtool check rules`, `trivy config` / `checkov`, or repo CI checks).
5. Run **blast-radius** (`../../blast-radius/SKILL.md`) on the diff and rendered plan to catch replacements (`-/+`), downtime, lockouts, or cross-resource breakage and verify the core safety assumption.
6. For high-risk or prod changes, run **interrogate** (`../../interrogate/SKILL.md`) on the diff and plan before handing back.
7. Pause for explicit confirmation before pushing branches, opening a PR, or applying live.

**Output:** goal, exact diff summary, validation/plan output, **blast-radius** verification level, rollback steps, and pre-apply prerequisites.
