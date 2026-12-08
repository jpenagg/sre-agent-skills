# Kubernetes & GitOps Read-Only Command Reference

Load only when Kubernetes / OpenShift / Argo CD / Flux is in scope. Confirm context and permissions first (`kubectl config current-context`, `kubectl auth can-i get pods`). Never run `kubectl exec`, `kubectl apply`, `kubectl patch`, `argocd app sync`, or `flux reconcile` during read-only reviews.

## Workload Health, Readiness & Certificates (`investigate`, `oncall-handoff`, `prr`)

```bash
# Unhealthy pods
kubectl get pods -A --field-selector=status.phase!=Running,status.phase!=Succeeded

# Deployments, StatefulSets, and PodDisruptionBudgets
kubectl -n <ns> get deploy,statefulset,pdb -o wide

# Expiring certificates (if cert-manager is present)
kubectl get certificates -A
```

## Security & Pod Posture (`harden`)

```bash
# Privileged / host-namespace containers (separate expected system DaemonSets from app workloads)
kubectl get pods -A -o json | jq -r '.items[] | . as $p | .spec.containers[] |
  select(.securityContext.privileged==true or .securityContext.allowPrivilegeEscalation==true
         or ($p.spec.hostNetwork==true) or ($p.spec.hostPID==true)) |
  [$p.metadata.namespace, $p.metadata.name, .name] | @tsv'

# Namespace Pod Security admission labels & service mesh mTLS mode
kubectl get ns --show-labels
kubectl get peerauthentication -A

# Deduplicated list of images actually running (for offline/registry scanning)
kubectl get pods -A -o jsonpath='{range .items[*]}{range .spec.containers[*]}{.image}{"\n"}{end}{end}' | sort -u
```

## GitOps & Cluster Drift (`drift`, `oncall-handoff`)

```bash
# Argo CD sync/health/auto-sync status and diff
argocd app list -o json | jq '.[] | {name:.metadata.name, sync:.status.sync.status, health:.status.health.status, autoSync:(.spec.syncPolicy.automated != null)}'
argocd app diff <app>

# Flux reconciliation status (watch for SUSPENDED=True)
flux get all -A

# Server-side dry-run diff (read-only; check RBAC first)
kubectl diff -f <rendered-manifests>
```

## Capacity & Node Inventory (`right-size`)

- List nodes with instance-type label `node.kubernetes.io/instance-type` and nodegroup/nodepool labels.
- Inspect workload CPU/memory requests and limits against historical usage metrics (use `kubectl top` only as a point-in-time sanity check, never for a right-sizing verdict).
