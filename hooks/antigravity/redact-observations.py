#!/usr/bin/env python3
"""Antigravity PreToolUse redaction hook for EvoSkills observations.

Blocks file write/edit tool calls (`write_file`, `edit_file`, `write_to_file`,
`replace_file_content`, `multi_replace_file_content`) targeting
`**/skills/**/observations/**` when unredacted internal hostnames, local user
paths/slugs, private RFC1918 IPv4 addresses, or common credential/token
patterns are detected.

Emits `{"decision": "allow"}` on clean writes, non-observation files, or
non-matching tools (Antigravity requires an explicit `decision` field), and
`{"decision": "deny", "reason": "..."}` when unredacted data is found.

Optional configuration:
    Set `EVOSKILLS_INTERNAL_DOMAINS` to a comma-separated list of custom
    internal domain suffixes (e.g. "mycorp.internal,acme.local") to extend the
    built-in internal hostname suffixes without editing this file.

Note: Inspects Antigravity's file write/edit tools only; shell writes via
`run_command` are outside this hook's scope. Treat as defense-in-depth alongside
prompt guardrails and review.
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

SUPPORTED_TOOLS = frozenset(
    {
        "write_file",
        "edit_file",
        "write_to_file",
        "replace_file_content",
        "multi_replace_file_content",
    }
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


def first_str(mapping: dict, *keys: str) -> str:
    for key in keys:
        val = mapping.get(key)
        if isinstance(val, str) and val:
            return val
    return ""


def extract_text(tool_name: str, args: dict) -> str:
    if tool_name in ("write_file", "write_to_file"):
        return first_str(args, "Content", "content", "CodeContent", "codeContent")

    if tool_name == "edit_file":
        chunks: list[str] = []
        single = first_str(args, "Replacement", "replacement")
        if single:
            chunks.append(single)
        edits = args.get("Edits") if "Edits" in args else args.get("edits")
        if isinstance(edits, list):
            for entry in edits:
                if isinstance(entry, dict):
                    rep = first_str(entry, "Replacement", "replacement")
                    if rep:
                        chunks.append(rep)
        return "\n".join(chunks)

    if tool_name == "replace_file_content":
        return first_str(args, "ReplacementContent", "replacementContent")

    if tool_name == "multi_replace_file_content":
        chunks_arg = (
            args.get("ReplacementChunks")
            if "ReplacementChunks" in args
            else args.get("replacementChunks")
        )
        if not isinstance(chunks_arg, list):
            return ""
        return "\n".join(
            first_str(entry, "ReplacementContent", "replacementContent")
            for entry in chunks_arg
            if isinstance(entry, dict)
        )

    return ""


def allow() -> None:
    print(json.dumps({"decision": "allow"}))
    sys.exit(0)


def main() -> None:
    try:
        payload = json.load(sys.stdin)
    except Exception:
        allow()

    if not isinstance(payload, dict):
        allow()

    tool_call = payload.get("toolCall")
    if not isinstance(tool_call, dict):
        allow()

    tool_name = str(tool_call.get("name") or "")
    if tool_name not in SUPPORTED_TOOLS:
        allow()

    args = tool_call.get("args")
    if not isinstance(args, dict):
        allow()

    file_path = first_str(args, "Path", "path", "TargetFile", "targetFile", "target_file")
    if not file_path or not is_observation_path(file_path):
        allow()

    text = extract_text(tool_name, args)
    if not text:
        allow()

    findings: list[str] = []
    for label, pattern, hint in build_redaction_rules():
        matches = sorted(set(pattern.findall(text)))
        if matches:
            sample = ", ".join(f"`{m[:40]}`" for m in matches[:3])
            findings.append(f"- {label}: {sample}. {hint}")

    if not findings:
        allow()

    reason = (
        "Blocked by EvoSkills Mandatory Redaction guardrail (Antigravity PreToolUse hook) "
        "before writing to `observations/`:\n"
        + "\n".join(findings)
        + "\nSanitize these values and retry."
    )
    print(json.dumps({"decision": "deny", "reason": reason}))


if __name__ == "__main__":
    main()
