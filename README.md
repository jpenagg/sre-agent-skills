# SRE Agent Skills

Reusable agent workflows for incident investigation, postmortems, on-call handoffs, alert audits, production readiness reviews, configuration drift audits, infrastructure security reviews, and right-sizing.

Each skill is a `SKILL.md` file with instructions for gathering evidence, checking it in context, and reporting findings. The workflows use the tools available in your environment, with AWS and Kubernetes examples throughout.

## Skills

| Skill | What it does | Output |
| --- | --- | --- |
| [investigate](investigate/SKILL.md) | Correlates alerts, metrics, logs, deploys, and incident discussions. | UTC timeline, ranked hypotheses, and evidence gaps. |
| [postmortem](postmortem/SKILL.md) | Rebuilds an incident's timeline from data, checks the team's narrative against it, and separates trigger from contributing factors. | Blameless draft with measured impact, key times, and action items tied to evidence. |
| [oncall-handoff](oncall-handoff/SKILL.md) | Summarizes a completed shift from live system state, paging history, incidents, active silences, workarounds, and upcoming changes. | Skimmable handoff draft prioritizing active risks, overrides, and carryover items. |
| [alert-audit](alert-audit/SKILL.md) | Compares alert definitions and routing with firing and response history to find noisy, broken, silenced, and duplicate alerts, plus coverage gaps. | Per-alert verdicts with backtested changes and a list of missed detections. |
| [prr](prr/SKILL.md) | Reviews availability, scaling, dependencies, durability, deploy safety, observability, and operability before launch or tier promotion. | Domain scorecard, ranked blockers and risks with fixes, and a readiness verdict. |
| [drift](drift/SKILL.md) | Compares IaC and GitOps definitions against live cloud and cluster state, filters expected noise, and traces drift origins through audit logs and incidents. | Prioritized drift inventory flagging revert hazards, destructive pending changes, and reconciliation direction. |
| [harden](harden/SKILL.md) | Reviews network exposure, identity, cloud configuration, Kubernetes, images, and CI/CD. | Verified, prioritized findings with remediation guidance. |
| [right-size](right-size/SKILL.md) | Compares historical utilization with provisioned capacity and candidate sizes. | Resource recommendations with verified specs, prices, and constraints. |

## Requirements

- An agent that can load `SKILL.md` instructions and read relevant evidence through files, APIs, CLIs, or connectors. Shell access is optional.
- Authenticated access to the systems you want to inspect: cloud CLIs, Kubernetes, observability tools, source repositories, or MCP servers.
- For right-sizing, at least 14 days of utilization data; the default lookback is 30 days.
- For alert audits, at least 14 days of alert firing history; the default lookback is 30 days. Paging or incident history is needed to judge whether alerts were acted on.

You do not need every tool mentioned in the skills. Each workflow starts with tool and access discovery and reports missing capabilities. No credentials, scanners, or MCP servers are bundled.

The skill metadata uses `name`, `description`, and `compatibility`; the workflows do not require named agent tools or model vendors. MCP discovery, permissions, and optional delegation depend on the host. If subagents are unavailable, collect independent evidence sources sequentially. Supplied exports can substitute for live tools when their time range and coverage are sufficient.

The installation and slash-command examples below are for **Claude Code on a POSIX-like shell**. For another host, use its documented skill-loading mechanism or provide the relevant `SKILL.md` as instructions. Shell snippets inside the skills are provider-specific examples to adapt, not a cross-platform installer or a claim of tested support for every provider.

## Install in Claude Code

From the root of your local checkout, link the skills into your personal skills directory:

```sh
mkdir -p "$HOME/.claude/skills"
for skill in investigate postmortem oncall-handoff alert-audit prr drift harden right-size; do
  dest="$HOME/.claude/skills/$skill"
  if [ -e "$dest" ] || [ -L "$dest" ]; then
    printf 'Already exists: %s\n' "$dest"
  else
    ln -s "$PWD/$skill" "$dest"
  fi
done
```

These commands skip existing installations. Keep the checkout in place because the links point to it. Changes in the checkout are available through the same links.

For a project-specific installation, copy the desired skill directories into that project's `.claude/skills/` directory instead. Each installed directory must contain its `SKILL.md` file.

## Usage

Provide the target, environment, and time range when relevant. For example:

```text
/investigate Why did checkout latency spike in staging around 14:20 UTC today?
/postmortem Draft the review for yesterday's checkout latency incident from the #inc-checkout channel.
/oncall-handoff Prepare the shift handoff for the payments rotation over the last 7 days.
/alert-audit Which of the payments team's paging alerts were noisy over the last 30 days?
/prr Run a production readiness review on the checkout service before next week's launch.
/drift Check for Terraform and Argo CD drift in the staging payments environment before we apply.
/harden Review the staging Kubernetes cluster's security configuration, passive checks only.
/right-size Review the orders database in staging using the last 30 days of metrics.
```

An alert URL, incident channel, resource identifier, or repository path can provide the starting scope. The agent should confirm the actual account, context, and available data before drawing conclusions.

## How they work

1. Discover tools and confirm access and scope.
2. Retrieve observations from the available sources.
3. Check candidates against context, baseline behavior, and constraints.
4. Report evidence, recommendations, and anything that could not be verified.

`investigate`, `postmortem`, `oncall-handoff`, `alert-audit`, `prr`, `drift`, and `right-size` are read-only workflows. `postmortem` and `oncall-handoff` produce drafts for human review; they do not post, publish, or file tickets. `harden` defaults to passive review; active probes require explicit approval, and reports stay local. These are instructions for the agent, not a permissions sandbox—use the host's permissions and appropriately scoped credentials to enforce access boundaries.

The workflows recommend changes; they do not apply remediations. AWS examples and default thresholds are starting points to interpret in the context of your systems.

## Repository layout

```text
investigate/SKILL.md
postmortem/SKILL.md
oncall-handoff/SKILL.md
alert-audit/SKILL.md
prr/SKILL.md
drift/SKILL.md
harden/SKILL.md
right-size/SKILL.md
```

Each skill is self-contained. There are no required supporting scripts or build steps.

## Background

[Turning SRE Workflows into Agent Skills](https://jpena.dev/posts/sre-agent-skills/)

## License

[MIT](LICENSE)
