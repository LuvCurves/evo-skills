#!/usr/bin/env python3
"""Lightweight Claude Code PreToolUse redaction hook for EvoSkills observations.

Blocks Write/Edit/MultiEdit calls targeting `**/skills/**/observations/**` when
unredacted internal hostnames, local user paths/slugs, private RFC1918 IPs, or
common credential/token patterns are detected. Exits silently on all other files.

Optional configuration:
    Set `EVOSKILLS_INTERNAL_DOMAINS` to a comma-separated list of custom
    internal domain suffixes (e.g. "mycorp.internal,acme.local") to extend the
    built-in internal hostname suffixes without editing this file.

Note: Inspects Claude Code's Write, Edit, and MultiEdit file tools only; shell
writes via Bash are outside this hook's scope.
"""

from __future__ import annotations

import json
import os
import re
import sys

DEFAULT_INTERNAL_DOMAINS = (
    "corp.local",
    "internal",
    "intranet",
    "localdomain",
    "home.arpa",
)


def build_internal_host_pattern() -> re.Pattern[str]:
    domains = list(DEFAULT_INTERNAL_DOMAINS)
    extra = os.environ.get("EVOSKILLS_INTERNAL_DOMAINS", "")
    for item in extra.split(","):
        cleaned = item.strip().lstrip(".")
        if cleaned:
            domains.append(cleaned)
    escaped = "|".join(re.escape(d) for d in dict.fromkeys(domains))
    return re.compile(rf"\b[a-zA-Z0-9.-]+\.(?:{escaped})\b", re.IGNORECASE)


def build_redaction_rules() -> list[tuple[str, re.Pattern[str], str]]:
    return [
        (
            "internal hostname",
            build_internal_host_pattern(),
            "Replace with `<internal-host>`.",
        ),
        (
            "local user path or project slug",
            re.compile(
                r"(?:/Users/[A-Za-z0-9._-]+|/home/[A-Za-z0-9._-]+|C:\\Users\\[A-Za-z0-9._-]+|-Users-[A-Za-z0-9._-]+-)"
            ),
            "Replace with `<project-slug>` or a repo-relative path.",
        ),
        (
            "private IPv4 address",
            re.compile(
                r"\b(?:10\.\d{1,3}\.\d{1,3}\.\d{1,3}|192\.168\.\d{1,3}\.\d{1,3}|172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3})\b"
            ),
            "Replace with `<private-ip>`.",
        ),
        (
            "credential or token pattern",
            re.compile(
                r"(?:-----BEGIN [A-Z ]*PRIVATE KEY-----|\b(?:ghp_[A-Za-z0-9]{20,}|glpat-[A-Za-z0-9_-]{15,}|ATATT[A-Za-z0-9_-]{20,}|AKIA[0-9A-Z]{16}|sk-[A-Za-z0-9_-]{20,})\b|Bearer\s+[A-Za-z0-9._-]{20,})"
            ),
            "Replace with `<REDACTED>`.",
        ),
    ]


def is_observation_path(path: str) -> bool:
    norm = path.replace("\\", "/")
    return "/observations/" in norm and (
        "/skills/" in norm or norm.startswith("skills/")
    )


def main() -> None:
    try:
        payload = json.load(sys.stdin)
    except Exception:
        sys.exit(0)

    if not isinstance(payload, dict):
        sys.exit(0)

    tool_name = payload.get("tool_name", "")
    if tool_name not in ("Write", "Edit", "MultiEdit"):
        sys.exit(0)

    tool_input = payload.get("tool_input") or {}
    if not isinstance(tool_input, dict):
        sys.exit(0)

    file_path = str(tool_input.get("file_path") or "")
    if tool_name == "Write":
        text = str(tool_input.get("content") or "")
    elif tool_name == "Edit":
        text = str(tool_input.get("new_string") or "")
    else:  # MultiEdit
        edits = tool_input.get("edits")
        if not isinstance(edits, list):
            sys.exit(0)
        text = "\n".join(
            str(entry.get("new_string") or "")
            for entry in edits
            if isinstance(entry, dict)
        )
    if not file_path or not text or not is_observation_path(file_path):
        sys.exit(0)

    findings = []
    for label, pattern, hint in build_redaction_rules():
        matches = sorted(set(pattern.findall(text)))
        if matches:
            sample = ", ".join(f"`{m[:40]}`" for m in matches[:3])
            findings.append(f"- {label}: {sample}. {hint}")

    if findings:
        reason = (
            "Blocked by EvoSkills Mandatory Redaction guardrail (PreToolUse hook) "
            "before writing to `observations/`:\n"
            + "\n".join(findings)
            + "\nSanitize these values and retry."
        )
        print(
            json.dumps(
                {
                    "hookSpecificOutput": {
                        "hookEventName": "PreToolUse",
                        "permissionDecision": "deny",
                        "permissionDecisionReason": reason,
                    }
                }
            )
        )


if __name__ == "__main__":
    main()
