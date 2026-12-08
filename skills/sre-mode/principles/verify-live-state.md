# Verify Live State

Static config and live infrastructure routinely disagree. Check both whenever both are accessible.

- **For risk findings:** confirm reachability and compensating controls before calling something Critical. Is the open security group attached to an ENI with a public IP? Is the public S3 bucket policy blocked at the account level? Does an upstream WAF, private subnet, or service mesh mitigate the gap? Downgrade or drop with the verified control cited.
- **For safeguards:** a fix or control committed in IaC that was never applied does not protect production; a live setting missing from IaC can be silently reverted on the next deploy.
- **For shift handoffs:** re-check every "silence removed", "auto-sync re-enabled", or "back to normal" claim against live state.
- When live access is unavailable, label results **IaC/code-verified** or **Reported (unverified live)**—never present static analysis as verified live exposure or live health.
