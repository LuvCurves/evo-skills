#!/usr/bin/env python3
"""Unit tests for hooks/antigravity/redact-observations.py and hooks.json.

Run with:
    python3 -m unittest -v hooks/antigravity/test_redact_observations.py

Synthetic credential test inputs are assembled dynamically so static secret
scanners do not flag this test file.
"""

from __future__ import annotations

import json
import os
import pathlib
import subprocess
import sys
import unittest

HOOK_PATH = pathlib.Path(__file__).with_name("redact-observations.py")
HOOKS_JSON_PATH = pathlib.Path(__file__).with_name("hooks.json")
OBS_PATH = "/workspace/skills/demo-test-author/observations/2026-12-09-session.md"


def run_hook(
    payload: object, extra_env: dict[str, str] | None = None
) -> tuple[int, str, str]:
    raw = payload if isinstance(payload, str) else json.dumps(payload)
    env = os.environ.copy()
    env.pop("EVOSKILLS_INTERNAL_DOMAINS", None)
    if extra_env:
        env.update(extra_env)
    proc = subprocess.run(
        [sys.executable, str(HOOK_PATH)],
        input=raw,
        text=True,
        capture_output=True,
        env=env,
        check=False,
    )
    return proc.returncode, proc.stdout.strip(), proc.stderr.strip()


def wrap_tool_call(name: str, args: dict) -> dict:
    return {
        "hookEventName": "PreToolUse",
        "stepIdx": 10,
        "toolCall": {
            "id": "toolu_test",
            "name": name,
            "args": args,
        },
    }


class AntigravityRedactObservationsHookTests(unittest.TestCase):
    def assert_denied(
        self,
        payload: dict,
        expected_substring: str,
        extra_env: dict[str, str] | None = None,
    ) -> None:
        code, stdout, stderr = run_hook(payload, extra_env=extra_env)
        self.assertEqual(code, 0, msg=f"unexpected exit {code}: {stderr}")
        body = json.loads(stdout)
        # Antigravity protojson parser rejects unknown top-level keys.
        self.assertEqual(set(body.keys()), {"decision", "reason"})
        self.assertEqual(body["decision"], "deny")
        self.assertIn(expected_substring, body["reason"])

    def assert_allowed(
        self, payload: object, extra_env: dict[str, str] | None = None
    ) -> None:
        code, stdout, stderr = run_hook(payload, extra_env=extra_env)
        self.assertEqual(code, 0, msg=f"unexpected exit {code}: {stderr}")
        self.assertEqual(json.loads(stdout), {"decision": "allow"})

    def test_hooks_json_template_structure(self) -> None:
        cfg = json.loads(HOOKS_JSON_PATH.read_text())
        self.assertIn("evoskills-redact-observations", cfg)
        groups = cfg["evoskills-redact-observations"]["PreToolUse"]
        self.assertEqual(len(groups), 1)
        matcher = groups[0]["matcher"]
        for tool in (
            "write_file",
            "edit_file",
            "write_to_file",
            "replace_file_content",
            "multi_replace_file_content",
        ):
            self.assertIn(tool, matcher)

    def test_write_file_blocks_internal_hostnames_and_custom_env_domains(self) -> None:
        for host in ("files.corp.local", "api.svc.internal", "wiki.intranet"):
            with self.subTest(host=host):
                self.assert_denied(
                    wrap_tool_call(
                        "write_file",
                        {"Path": OBS_PATH, "Content": f"Reached {host} during triage."},
                    ),
                    "internal hostname",
                )

        custom_payload = wrap_tool_call(
            "write_file",
            {"Path": OBS_PATH, "Content": "Reached git.acme.example during triage."},
        )
        self.assert_allowed(custom_payload)
        self.assert_denied(
            custom_payload,
            "internal hostname",
            extra_env={"EVOSKILLS_INTERNAL_DOMAINS": "acme.example"},
        )

    def test_write_file_blocks_local_paths_and_project_slugs(self) -> None:
        for sample in (
            "/Users/alice/Repos/service",
            "/home/bob/work/repo",
            r"C:\Users\carol\src\app",
            "-Users-alice-Repos-service",
        ):
            with self.subTest(sample=sample):
                self.assert_denied(
                    wrap_tool_call("write_file", {"Path": OBS_PATH, "Content": sample}),
                    "local user path or project slug",
                )

    def test_write_file_blocks_private_ipv4_and_allows_non_rfc1918(self) -> None:
        for ip in ("10.0.1.5", "192.168.10.20", "172.16.0.1", "172.31.255.1"):
            with self.subTest(blocked_ip=ip):
                self.assert_denied(
                    wrap_tool_call("write_file", {"Path": OBS_PATH, "Content": f"node {ip}"}),
                    "private IPv4 address",
                )

        for ip in ("172.15.0.1", "172.32.0.1", "192.0.2.10", "8.8.8.8"):
            with self.subTest(allowed_ip=ip):
                self.assert_allowed(
                    wrap_tool_call("write_file", {"Path": OBS_PATH, "Content": f"doc {ip}"})
                )

    def test_write_file_blocks_synthetic_secrets(self) -> None:
        synthetic_secrets = [
            "ghp" + "_" + "a" * 24,
            "glpat" + "-" + "b" * 20,
            "ATATT" + "c" * 24,
            "AKIA" + "0" * 16,
            "sk" + "-" + "d" * 24,
            "Bearer " + "e" * 24,
            "-----BEGIN " + "PRIVATE KEY-----",
        ]
        for token in synthetic_secrets:
            with self.subTest(prefix=token[:8]):
                self.assert_denied(
                    wrap_tool_call(
                        "write_file",
                        {"Path": OBS_PATH, "Content": f"leaked: {token}"},
                    ),
                    "credential or token pattern",
                )

    def test_edit_file_single_and_multi_edits(self) -> None:
        self.assert_denied(
            wrap_tool_call(
                "edit_file",
                {"Path": OBS_PATH, "Target": "old", "Replacement": "ssh runner@10.1.2.3"},
            ),
            "private IPv4 address",
        )
        self.assert_allowed(
            wrap_tool_call(
                "edit_file",
                {"Path": OBS_PATH, "Target": "old", "Replacement": "ssh runner@<private-ip>"},
            )
        )

        token = "glpat" + "-" + "z" * 20
        code, stdout, stderr = run_hook(
            wrap_tool_call(
                "edit_file",
                {
                    "Path": OBS_PATH,
                    "Edits": [
                        {"Target": "a", "Replacement": "clean text"},
                        {"Target": "b", "Replacement": f"host box.corp.local token {token}"},
                    ],
                },
            )
        )
        self.assertEqual(code, 0, msg=stderr)
        body = json.loads(stdout)
        self.assertEqual(body["decision"], "deny")
        self.assertIn("internal hostname", body["reason"])
        self.assertIn("credential or token pattern", body["reason"])

        self.assert_allowed(
            wrap_tool_call("edit_file", {"Path": OBS_PATH, "Edits": "not-a-list"})
        )

    def test_ide_file_tools_and_camelcase_keys(self) -> None:
        self.assert_denied(
            wrap_tool_call(
                "write_to_file",
                {"TargetFile": OBS_PATH, "CodeContent": "192.168.1.5"},
            ),
            "private IPv4 address",
        )
        self.assert_denied(
            wrap_tool_call(
                "replace_file_content",
                {"targetFile": OBS_PATH, "replacementContent": "/Users/alice/work"},
            ),
            "local user path or project slug",
        )
        self.assert_denied(
            wrap_tool_call(
                "multi_replace_file_content",
                {
                    "TargetFile": OBS_PATH,
                    "ReplacementChunks": [
                        {"ReplacementContent": "clean"},
                        {"ReplacementContent": "host api.corp.local"},
                    ],
                },
            ),
            "internal hostname",
        )

    def test_path_scoping_and_allow(self) -> None:
        for path in (
            "skills/demo/observations/note.md",
            r".agents\skills\demo\observations\note.md",
        ):
            with self.subTest(checked_path=path):
                self.assert_denied(
                    wrap_tool_call("write_file", {"Path": path, "Content": "10.0.0.1"}),
                    "private IPv4 address",
                )

        for payload in (
            wrap_tool_call("write_file", {"Path": OBS_PATH, "Content": "clean <REDACTED>"}),
            wrap_tool_call("write_file", {"Path": OBS_PATH, "Content": None}),
            wrap_tool_call("write_file", {"Path": "src/app.py", "Content": "10.0.0.1"}),
            wrap_tool_call("write_file", {"Path": "skills/demo/SKILL.md", "Content": "10.0.0.1"}),
            wrap_tool_call("run_command", {"CommandLine": "echo 10.0.0.1"}),
            "not valid json",
        ):
            with self.subTest(allowed=payload):
                self.assert_allowed(payload)


if __name__ == "__main__":
    unittest.main()
