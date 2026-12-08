# Configured Is Not Tested

Having a safeguard enabled is necessary, not sufficient. Separate **configured** from **verified** in every report.

- **Alerts:** a silent alert may be vital (disk full, cert expiry) or completely broken (renamed metric, dead receiver, disabled actions, unreachable threshold). Confirm the query returns data and test the resolved notification route.
- **Backups and failover:** automated snapshots and Multi-AZ replicas without a recorded restore test or failover drill are **configured, unverified**. Check for test evidence and measured RTO/RPO.
- **Runbooks and rollbacks:** verify that referenced dashboards, namespaces, commands, and rollback paths still match the running service and schema compatibility.
- Never recommend deleting a quiet alert solely for silence, and never mark a durability domain fully Ready solely because a backup checkbox is enabled.
