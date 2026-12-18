/**
 * Unit tests for hooks/opencode/redact-observations.js
 *
 * Run with:
 *   node --test hooks/opencode/test_redact_observations.mjs
 *
 * Synthetic credential test inputs are assembled dynamically so static secret
 * scanners do not flag this test file.
 */

import assert from "node:assert/strict";
import { describe, it, beforeEach, afterEach } from "node:test";
import { RedactObservationsPlugin } from "./redact-observations.js";

const OBS_PATH =
  ".opencode/skills/demo-test-author/observations/2026-12-09-session.md";

async function invokeBefore(tool, args) {
  const plugin = await RedactObservationsPlugin();
  await plugin["tool.execute.before"]({ tool }, { args });
}

describe("OpenCode RedactObservationsPlugin", () => {
  let savedDomains;

  beforeEach(() => {
    savedDomains = process.env.EVOSKILLS_INTERNAL_DOMAINS;
    delete process.env.EVOSKILLS_INTERNAL_DOMAINS;
  });

  afterEach(() => {
    if (savedDomains === undefined) {
      delete process.env.EVOSKILLS_INTERNAL_DOMAINS;
    } else {
      process.env.EVOSKILLS_INTERNAL_DOMAINS = savedDomains;
    }
  });

  it("blocks internal hostnames on write and supports EVOSKILLS_INTERNAL_DOMAINS", async () => {
    for (const host of ["files.corp.local", "api.svc.internal", "wiki.intranet"]) {
      await assert.rejects(
        () =>
          invokeBefore("write", {
            filePath: OBS_PATH,
            content: `Reached ${host} during triage.`,
          }),
        /internal hostname/
      );
    }

    const customArgs = {
      filePath: OBS_PATH,
      content: "Reached git.acme.example during triage.",
    };
    await assert.doesNotReject(() => invokeBefore("write", customArgs));

    process.env.EVOSKILLS_INTERNAL_DOMAINS = "acme.example";
    await assert.rejects(
      () => invokeBefore("write", customArgs),
      /internal hostname/
    );
  });

  it("blocks local user paths and project slugs on write", async () => {
    for (const sample of [
      "/Users/alice/Repos/service",
      "/home/bob/work/repo",
      "C:\\Users\\carol\\src\\app",
      "-Users-alice-Repos-service",
    ]) {
      await assert.rejects(
        () => invokeBefore("write", { filePath: OBS_PATH, content: sample }),
        /local user path or project slug/
      );
    }
  });

  it("blocks RFC1918 private IPs and allows public/documentation IPs", async () => {
    for (const ip of ["10.0.1.5", "192.168.10.20", "172.16.0.1", "172.31.255.1"]) {
      await assert.rejects(
        () => invokeBefore("write", { filePath: OBS_PATH, content: `node ${ip}` }),
        /private IPv4 address/
      );
    }
    for (const ip of ["172.15.0.1", "172.32.0.1", "192.0.2.10", "8.8.8.8"]) {
      await assert.doesNotReject(() =>
        invokeBefore("write", { filePath: OBS_PATH, content: `doc ${ip}` })
      );
    }
  });

  it("blocks synthetic credential and token patterns", async () => {
    const secrets = [
      "ghp" + "_" + "a".repeat(24),
      "glpat" + "-" + "b".repeat(20),
      "ATATT" + "c".repeat(24),
      "AKIA" + "0".repeat(16),
      "sk" + "-" + "d".repeat(24),
      "Bearer " + "e".repeat(24),
      "-----BEGIN " + "PRIVATE KEY-----",
    ];
    for (const token of secrets) {
      await assert.rejects(
        () =>
          invokeBefore("write", {
            filePath: OBS_PATH,
            content: `leaked header: ${token}`,
          }),
        /credential or token pattern/
      );
    }
  });

  it("blocks dirty edits and allows sanitized edits", async () => {
    await assert.rejects(
      () =>
        invokeBefore("edit", {
          filePath: OBS_PATH,
          oldString: "placeholder",
          newString: "ssh runner@10.1.2.3",
        }),
      /private IPv4 address/
    );

    await assert.doesNotReject(() =>
      invokeBefore("edit", {
        filePath: OBS_PATH,
        oldString: "placeholder",
        newString: "ssh runner@<private-ip>",
      })
    );
  });

  it("blocks unredacted entries across multiedit edits (newString and new_string)", async () => {
    const token = "glpat" + "-" + "m".repeat(20);
    await assert.rejects(
      () =>
        invokeBefore("multiedit", {
          filePath: OBS_PATH,
          edits: [
            { oldString: "a", newString: "clean sanitized summary" },
            { oldString: "b", newString: "reached box.corp.local" },
            { old_string: "c", new_string: `token=${token}` },
          ],
        }),
      (err) => {
        assert.match(err.message, /internal hostname/);
        assert.match(err.message, /credential or token pattern/);
        return true;
      }
    );
  });

  it("allows sanitized multiedit edits and handles malformed edits safely", async () => {
    await assert.doesNotReject(() =>
      invokeBefore("multiedit", {
        filePath: OBS_PATH,
        edits: [
          { oldString: "a", newString: "reached <internal-host>" },
          { old_string: "b", new_string: "token=<REDACTED>" },
        ],
      })
    );

    await assert.doesNotReject(() =>
      invokeBefore("multiedit", {
        filePath: OBS_PATH,
        edits: [null, "not-an-object", { oldString: "a", newString: 123 }],
      })
    );

    await assert.doesNotReject(() =>
      invokeBefore("multiedit", {
        filePath: "src/app.ts",
        edits: [{ oldString: "a", newString: "host=10.0.0.1" }],
      })
    );
  });

  it("inspects apply_patch hunks targeting observations/ and ignores non-observation files", async () => {
    const token = "glpat" + "-" + "z".repeat(20);
    const dirtyPatch = [
      "*** Begin Patch",
      "*** Update File: src/app.py",
      "+host = '10.0.0.1'",
      `*** Add File: ${OBS_PATH}`,
      "+- Observation: clean summary",
      `+- Leaked: box.corp.local and ${token}`,
      "*** End Patch",
    ].join("\n");

    await assert.rejects(
      () => invokeBefore("apply_patch", { patchText: dirtyPatch }),
      (err) => {
        assert.match(err.message, /internal hostname/);
        assert.match(err.message, /credential or token pattern/);
        return true;
      }
    );

    const cleanPatch = [
      "*** Begin Patch",
      "*** Update File: src/app.py",
      "+host = '10.0.0.1'",
      `*** Add File: ${OBS_PATH}`,
      "+- Observation: used <internal-host> and <REDACTED>",
      "*** End Patch",
    ].join("\n");

    await assert.doesNotReject(() =>
      invokeBefore("apply_patch", { patchText: cleanPatch })
    );
  });

  it("scopes strictly to skills/**/observations/** and ignores unrelated tools", async () => {
    for (const checkedPath of [
      "skills/demo/observations/note.md",
      ".claude/skills/demo/observations/note.md",
      ".opencode\\skills\\demo\\observations\\note.md",
    ]) {
      await assert.rejects(
        () =>
          invokeBefore("write", { filePath: checkedPath, content: "10.0.0.1" }),
        /private IPv4 address/
      );
    }

    await assert.doesNotReject(() =>
      invokeBefore("write", { filePath: "src/config.ts", content: "10.0.0.1" })
    );
    await assert.doesNotReject(() =>
      invokeBefore("write", {
        filePath: ".opencode/skills/demo/SKILL.md",
        content: "10.0.0.1",
      })
    );
    await assert.doesNotReject(() =>
      invokeBefore("bash", { command: "echo 10.0.0.1" })
    );
  });
});
