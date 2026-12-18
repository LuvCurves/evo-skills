#!/usr/bin/env python3
"""Unit tests for hooks/claude-code/redact-observations.py.

Run with:
    python3 -m unittest -v hooks/claude-code/test_redact_observations.py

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
OBS_PATH = ".claude/skills/demo-test-author/observations/2026-12-09-session.md"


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


class ClaudeCodeRedactObservationsHookTests(unittest.TestCase):
    def assert_denied(
        self,
        payload: dict,
        expected_substring: str,
        extra_env: dict[str, str] | None = None,
    ) -> None:
        code, stdout, stderr = run_hook(payload, extra_env=extra_env)
        self.assertEqual(code, 0, msg=f"unexpected exit {code}: {stderr}")
        self.assertTrue(stdout, msg="expected JSON deny decision on stdout")
        body = json.loads(stdout)["hookSpecificOutput"]
        self.assertEqual(body["hookEventName"], "PreToolUse")
        self.assertEqual(body["permissionDecision"], "deny")
        self.assertIn(expected_substring, body["permissionDecisionReason"])

    def assert_allowed(
        self, payload: object, extra_env: dict[str, str] | None = None
    ) -> None:
        code, stdout, stderr = run_hook(payload, extra_env=extra_env)
        self.assertEqual(code, 0, msg=f"unexpected exit {code}: {stderr}")
        self.assertEqual(stdout, "", msg=f"expected silent allow, got: {stdout}")

    def test_write_blocks_internal_hostnames_and_custom_env_domains(self) -> None:
        for host in ("files.corp.local", "api.svc.internal", "wiki.intranet"):
            with self.subTest(host=host):
                self.assert_denied(
                    {
                        "tool_name": "Write",
                        "tool_input": {
                            "file_path": OBS_PATH,
                            "content": f"Reached {host} during triage.",
                        },
                    },
                    "internal hostname",
                )

        # Custom org domain via EVOSKILLS_INTERNAL_DOMAINS
        custom_payload = {
            "tool_name": "Write",
            "tool_input": {
                "file_path": OBS_PATH,
                "content": "Reached git.acme.example during triage.",
            },
        }
        self.assert_allowed(custom_payload)
        self.assert_denied(
            custom_payload,
            "internal hostname",
            extra_env={"EVOSKILLS_INTERNAL_DOMAINS": "acme.example, .other.example"},
        )

    def test_write_blocks_local_paths_and_project_slugs(self) -> None:
        for sample in (
            "/Users/alice/Repos/service",
            "/home/bob/work/repo",
            r"C:\Users\carol\src\app",
            "-Users-alice-Repos-service",
        ):
            with self.subTest(sample=sample):
                self.assert_denied(
                    {
                        "tool_name": "Write",
                        "tool_input": {"file_path": OBS_PATH, "content": sample},
                    },
                    "local user path or project slug",
                )

    def test_write_blocks_private_ipv4_and_allows_non_rfc1918(self) -> None:
        for ip in ("10.0.1.5", "192.168.10.20", "172.16.0.1", "172.31.255.1"):
            with self.subTest(blocked_ip=ip):
                self.assert_denied(
                    {
                        "tool_name": "Write",
                        "tool_input": {"file_path": OBS_PATH, "content": f"node {ip}"},
                    },
                    "private IPv4 address",
                )

        for ip in ("172.15.0.1", "172.32.0.1", "192.0.2.10", "8.8.8.8"):
            with self.subTest(allowed_ip=ip):
                self.assert_allowed(
                    {
                        "tool_name": "Write",
                        "tool_input": {"file_path": OBS_PATH, "content": f"doc {ip}"},
                    }
                )

    def test_write_blocks_synthetic_secret_patterns(self) -> None:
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
                    {
                        "tool_name": "Write",
                        "tool_input": {
                            "file_path": OBS_PATH,
                            "content": f"auth header leaked: {token}",
                        },
                    },
                    "credential or token pattern",
                )

    def test_write_allows_sanitized_observation_and_empty_content(self) -> None:
        self.assert_allowed(
            {
                "tool_name": "Write",
                "tool_input": {
                    "file_path": OBS_PATH,
                    "content": "Used <internal-host>, <project-slug>, <private-ip>, <REDACTED>.",
                },
            }
        )
        self.assert_allowed(
            {
                "tool_name": "Write",
                "tool_input": {"file_path": OBS_PATH, "content": None},
            }
        )

    def test_edit_blocks_dirty_and_allows_clean(self) -> None:
        self.assert_denied(
            {
                "tool_name": "Edit",
                "tool_input": {
                    "file_path": OBS_PATH,
                    "old_string": "placeholder",
                    "new_string": "ssh runner@10.1.2.3",
                },
            },
            "private IPv4 address",
        )
        self.assert_allowed(
            {
                "tool_name": "Edit",
                "tool_input": {
                    "file_path": OBS_PATH,
                    "old_string": "placeholder",
                    "new_string": "ssh runner@<private-ip>",
                },
            }
        )

    def test_multiedit_blocks_unredacted_entries_across_edits(self) -> None:
        token = "glpat" + "-" + "z" * 20
        payload = {
            "tool_name": "MultiEdit",
            "tool_input": {
                "file_path": OBS_PATH,
                "edits": [
                    {"old_string": "a", "new_string": "clean entry"},
                    {"old_string": "b", "new_string": f"host box.corp.local token {token}"},
                ],
            },
        }
        code, stdout, stderr = run_hook(payload)
        self.assertEqual(code, 0, msg=stderr)
        reason = json.loads(stdout)["hookSpecificOutput"]["permissionDecisionReason"]
        self.assertIn("internal hostname", reason)
        self.assertIn("credential or token pattern", reason)

    def test_multiedit_allows_clean_and_handles_malformed_edits(self) -> None:
        self.assert_allowed(
            {
                "tool_name": "MultiEdit",
                "tool_input": {
                    "file_path": OBS_PATH,
                    "edits": [
                        {"old_string": "a", "new_string": "sanitized <internal-host>"},
                        {"old_string": "b", "new_string": "sanitized <REDACTED>"},
                    ],
                },
            }
        )
        self.assert_allowed(
            {
                "tool_name": "MultiEdit",
                "tool_input": {"file_path": OBS_PATH, "edits": "not-a-list"},
            }
        )
        self.assert_allowed(
            {
                "tool_name": "MultiEdit",
                "tool_input": {"file_path": OBS_PATH, "edits": ["bad-entry", None]},
            }
        )

    def test_path_scoping_and_windows_paths(self) -> None:
        for path in (
            "skills/demo/observations/note.md",
            r".claude\skills\demo\observations\note.md",
        ):
            with self.subTest(checked_path=path):
                self.assert_denied(
                    {
                        "tool_name": "Write",
                        "tool_input": {"file_path": path, "content": "10.0.0.1"},
                    },
                    "private IPv4 address",
                )

        for payload in (
            {
                "tool_name": "Write",
                "tool_input": {"file_path": "src/config.py", "content": "10.0.0.1"},
            },
            {
                "tool_name": "Write",
                "tool_input": {"file_path": ".claude/skills/demo/SKILL.md", "content": "10.0.0.1"},
            },
            {
                "tool_name": "Write",
                "tool_input": {"file_path": "docs/observations/note.md", "content": "10.0.0.1"},
            },
            {
                "tool_name": "Bash",
                "tool_input": {"command": "echo 10.0.0.1"},
            },
            "not valid json",
        ):
            with self.subTest(ignored=payload):
                self.assert_allowed(payload)


if __name__ == "__main__":
    unittest.main()
