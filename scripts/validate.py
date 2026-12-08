#!/usr/bin/env python3
"""Validate sre-agent-skills manifests, skills, playbooks, principles, links, and scripts."""

from __future__ import annotations

import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
MAX_SKILL_LINES = 250

MANIFESTS = [
    "plugin.json",
    ".cursor-plugin/plugin.json",
    ".claude-plugin/plugin.json",
]

FORBIDDEN_PATTERNS = [
    (re.compile(r"\btsh\b|teleport", re.IGNORECASE), "Assumed Teleport/tsh wrapper reference"),
    (re.compile(r"worker\.md\b"), "Stale reference to renamed 'worker.md' (use worker-contract.md)"),
    (re.compile(r"\.\./(change-impact|stress-test|ops-workflow|sre)/"), "Stale path to renamed skill"),
]


def parse_frontmatter(path: pathlib.Path) -> tuple[dict[str, str] | None, str]:
    text = path.read_text(encoding="utf-8")
    match = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.DOTALL)
    if not match:
        return None, text
    raw_fm, body = match.group(1), match.group(2)
    fields: dict[str, str] = {}
    current_key: str | None = None
    for line in raw_fm.splitlines():
        key_match = re.match(r"^([a-zA-Z0-9_-]+):\s*(.*)$", line)
        if key_match:
            current_key = key_match.group(1)
            fields[current_key] = key_match.group(2).strip()
        elif current_key and (line.startswith("  ") or line.startswith("\t")):
            fields[current_key] = (fields[current_key] + " " + line.strip()).strip()
    return fields, body


def validate_manifests(errors: list[str]) -> None:
    versions: set[str] = set()
    names: set[str] = set()
    for rel in MANIFESTS:
        path = ROOT / rel
        if not path.exists():
            errors.append(f"Missing manifest: {rel}")
            continue
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"Invalid JSON in {rel}: {exc}")
            continue
        for req in ("name", "version", "description", "skills", "agents"):
            if not data.get(req):
                errors.append(f"Manifest {rel} missing required field '{req}'")
        if data.get("name"):
            names.add(data["name"])
        if data.get("version"):
            versions.add(data["version"])
        for dir_key in ("skills", "agents"):
            target = data.get(dir_key)
            if target and not (ROOT / target).is_dir():
                errors.append(f"Manifest {rel} points '{dir_key}' to missing directory: {target}")
    if len(names) > 1:
        errors.append(f"Manifest name mismatch across manifests: {sorted(names)}")
    if len(versions) > 1:
        errors.append(f"Manifest version mismatch across manifests: {sorted(versions)}")


def validate_frontmatter_and_hygiene(errors: list[str], warnings: list[str]) -> tuple[list[pathlib.Path], list[pathlib.Path]]:
    skill_files = sorted(ROOT.glob("skills/*/SKILL.md"))
    agent_files = sorted(ROOT.glob("agents/*.md"))

    if not skill_files:
        errors.append("No skills found under skills/*/SKILL.md")
    if not agent_files:
        errors.append("No agents found under agents/*.md")

    for path in skill_files + agent_files:
        rel = path.relative_to(ROOT)
        fields, body = parse_frontmatter(path)
        if fields is None:
            errors.append(f"{rel}: missing YAML frontmatter")
            continue
        name = fields.get("name", "").strip("\"'")
        desc = fields.get("description", "").strip("\"'")
        if not name:
            errors.append(f"{rel}: missing 'name' in frontmatter")
        if not desc or desc in (">", "|", ">-"):
            errors.append(f"{rel}: missing 'description' in frontmatter")
        expected = path.parent.name if path.name == "SKILL.md" else path.stem
        if name and name != expected:
            errors.append(f"{rel}: frontmatter name '{name}' != expected '{expected}'")

        if path.name == "SKILL.md":
            if re.search(r"^##\s+Install\b", body, re.MULTILINE):
                errors.append(f"{rel}: contains '## Install' section (keep install docs in README.md)")
            line_count = len(path.read_text(encoding="utf-8").splitlines())
            if line_count > MAX_SKILL_LINES:
                warnings.append(f"{rel}: {line_count} lines exceeds {MAX_SKILL_LINES}-line budget")

    return skill_files, agent_files


def validate_sre_router_sync(errors: list[str]) -> tuple[int, int]:
    router_path = ROOT / "skills/sre-mode/SKILL.md"
    if not router_path.exists():
        errors.append("Missing router skill: skills/sre-mode/SKILL.md")
        return 0, 0

    text = router_path.read_text(encoding="utf-8")

    # Principles bidirectional sync
    indexed_principles = set(re.findall(r"^- \*\*[^*]+\*\* \(`([a-z0-9-]+)`\):", text, re.MULTILINE))
    for slug in sorted(indexed_principles):
        if not (ROOT / "skills/sre-mode/principles" / f"{slug}.md").exists():
            errors.append(f"sre-mode router indexes missing principle: skills/sre-mode/principles/{slug}.md")

    disk_principles = {p.stem for p in ROOT.glob("skills/sre-mode/principles/*.md")}
    for orphan in sorted(disk_principles - indexed_principles):
        errors.append(f"Orphan principle not indexed in skills/sre-mode/SKILL.md: skills/sre-mode/principles/{orphan}.md")

    # Playbooks bidirectional sync
    playbooks_section = text.split("## Playbooks", 1)
    indexed_playbooks: set[str] = set()
    if len(playbooks_section) < 2:
        errors.append("skills/sre-mode/SKILL.md missing '## Playbooks' section")
    else:
        pb_line = playbooks_section[1].strip().splitlines()[-1]
        indexed_playbooks = set(re.findall(r"`([a-z0-9-]+)`", pb_line))
        for pb in sorted(indexed_playbooks):
            if not (ROOT / "skills/sre-mode/playbooks" / f"{pb}.md").exists():
                errors.append(f"sre-mode router lists missing playbook: skills/sre-mode/playbooks/{pb}.md")

    disk_playbooks = {p.stem for p in ROOT.glob("skills/sre-mode/playbooks/*.md")}
    for orphan in sorted(disk_playbooks - indexed_playbooks):
        errors.append(f"Orphan playbook not listed in skills/sre-mode/SKILL.md: skills/sre-mode/playbooks/{orphan}.md")

    if not (ROOT / "skills/sre-mode/worker-contract.md").exists():
        errors.append("Missing shared worker contract: skills/sre-mode/worker-contract.md")

    return len(indexed_principles), len(indexed_playbooks)


def validate_links_and_forbidden(errors: list[str]) -> None:
    link_re = re.compile(r"\]\(([^)#\s]+)\)|`((?:\.\./)+[a-zA-Z0-9_./-]+)`")
    for path in sorted(ROOT.rglob("*")):
        if ".git" in path.parts or not path.is_file():
            continue
        if path == pathlib.Path(__file__).resolve():
            continue
        rel = path.relative_to(ROOT)
        text = path.read_text(encoding="utf-8", errors="ignore")

        for pattern, label in FORBIDDEN_PATTERNS:
            if pattern.search(text):
                errors.append(f"{rel}: {label}")

        if path.suffix == ".md":
            for match in link_re.finditer(text):
                target = match.group(1) or match.group(2)
                if target.startswith(("http://", "https://", "mailto:")) or "<" in target or "*" in target:
                    continue
                resolved = (path.parent / target).resolve()
                if not resolved.exists():
                    errors.append(f"{rel}: broken relative reference '{target}'")


def validate_scripts(errors: list[str]) -> None:
    shell_scripts = sorted(ROOT.rglob("*.sh"))
    for script in shell_scripts:
        if ".git" in script.parts:
            continue
        rel = script.relative_to(ROOT)
        if not os.access(script, os.X_OK):
            errors.append(f"{rel}: shell script is not executable (chmod +x)")
        res = subprocess.run(["bash", "-n", str(script)], capture_output=True, text=True)
        if res.returncode != 0:
            errors.append(f"{rel}: bash syntax error: {res.stderr.strip()}")

    log_sh = ROOT / "skills/evidence-log/scripts/log.sh"
    if log_sh.exists():
        with tempfile.TemporaryDirectory() as tmpdir:
            tsv = pathlib.Path(tmpdir) / "nested" / "test.tsv"
            res = subprocess.run(
                [str(log_sh), str(tsv), "metrics", "prom", "=SUM(A1)\tline1\nline2", "rate(x[5m])", "VERIFIED"],
                capture_output=True,
                text=True,
            )
            if res.returncode != 0:
                errors.append(f"evidence-log log.sh failed: {res.stderr.strip()}")
            else:
                lines = tsv.read_text(encoding="utf-8").splitlines()
                if len(lines) != 2:
                    errors.append(f"evidence-log log.sh expected 2 lines, got {len(lines)}")
                elif lines[0] != "ts_utc\tphase\tsource\tfinding_or_decision\tevidence\tstatus":
                    errors.append(f"evidence-log log.sh unexpected header: {lines[0]!r}")
                else:
                    cols = lines[1].split("\t")
                    if len(cols) != 6:
                        errors.append(f"evidence-log log.sh expected 6 columns, got {len(cols)}")
                    elif not re.match(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$", cols[0]):
                        errors.append(f"evidence-log log.sh invalid UTC timestamp: {cols[0]!r}")
                    elif not cols[3].startswith("'="):
                        errors.append(f"evidence-log log.sh failed formula neutralization: {cols[3]!r}")


def main() -> int:
    errors: list[str] = []
    warnings: list[str] = []

    validate_manifests(errors)
    skill_files, agent_files = validate_frontmatter_and_hygiene(errors, warnings)
    principle_count, playbook_count = validate_sre_router_sync(errors)
    validate_links_and_forbidden(errors)
    validate_scripts(errors)

    print(
        f"Checked {len(MANIFESTS)} manifests, {len(skill_files)} skills, "
        f"{playbook_count} playbooks, {principle_count} principles, {len(agent_files)} agents."
    )
    for w in warnings:
        print(f"WARN: {w}")
    if errors:
        print(f"FAILED with {len(errors)} error(s):")
        for err in errors:
            print(f"  - {err}")
        return 1
    print("OK: all validations passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
