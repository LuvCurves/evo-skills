/**
 * Lightweight zero-dependency OpenCode plugin (`tool.execute.before`) for
 * EvoSkills observation redaction.
 *
 * Copy to `.opencode/plugins/redact-observations.js` in your repository.
 * Blocks `write`, `edit`, `multiedit`, and `apply_patch` tool calls targeting
 * `**\/skills/**\/observations/**` when unredacted internal hostnames, local
 * user paths/slugs, private RFC1918 IPv4 addresses, or common credential/token
 * patterns are detected.
 *
 * Optional configuration:
 *   Set `EVOSKILLS_INTERNAL_DOMAINS` to a comma-separated list of custom
 *   internal domain suffixes (e.g. "mycorp.internal,acme.local") to extend
 *   the built-in internal hostname suffixes without editing this file.
 *
 * Scope note: Inspects OpenCode's `write`, `edit`, `multiedit`, and `apply_patch` file
 * tools only; shell writes via `bash` are outside this plugin's scope. Treat
 * as defense-in-depth alongside prompt guardrails, PR review, and secret
 * scanning.
 */

const DEFAULT_INTERNAL_DOMAINS = [
  "corp.local",
  "internal",
  "intranet",
  "localdomain",
  "home.arpa",
];

function escapeRegex(str) {
  return str.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
}

function buildInternalHostPattern() {
  const domains = [...DEFAULT_INTERNAL_DOMAINS];
  const extra = process.env.EVOSKILLS_INTERNAL_DOMAINS || "";
  for (const item of extra.split(",")) {
    const cleaned = item.trim().replace(/^\.+/, "");
    if (cleaned && !domains.includes(cleaned)) {
      domains.push(cleaned);
    }
  }
  const escaped = domains.map(escapeRegex).join("|");
  return new RegExp(`\\b[a-zA-Z0-9.-]+\\.(?:${escaped})\\b`, "gi");
}

function buildRedactionRules() {
  return [
    {
      label: "internal hostname",
      pattern: buildInternalHostPattern(),
      hint: "Replace with `<internal-host>`.",
    },
    {
      label: "local user path or project slug",
      pattern:
        /(?:\/Users\/[A-Za-z0-9._-]+|\/home\/[A-Za-z0-9._-]+|C:\\Users\\[A-Za-z0-9._-]+|-Users-[A-Za-z0-9._-]+-)/g,
      hint: "Replace with `<project-slug>` or a repo-relative path.",
    },
    {
      label: "private IPv4 address",
      pattern:
        /\b(?:10\.\d{1,3}\.\d{1,3}\.\d{1,3}|192\.168\.\d{1,3}\.\d{1,3}|172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3})\b/g,
      hint: "Replace with `<private-ip>`.",
    },
    {
      label: "credential or token pattern",
      pattern:
        /(?:-----BEGIN [A-Z ]*PRIVATE KEY-----|\b(?:ghp_[A-Za-z0-9]{20,}|glpat-[A-Za-z0-9_-]{15,}|ATATT[A-Za-z0-9_-]{20,}|AKIA[0-9A-Z]{16}|sk-[A-Za-z0-9_-]{20,})\b|Bearer\s+[A-Za-z0-9._-]{20,})/g,
      hint: "Replace with `<REDACTED>`.",
    },
  ];
}

export function isObservationPath(filePath) {
  if (typeof filePath !== "string" || !filePath) return false;
  const norm = filePath.replace(/\\/g, "/");
  return (
    norm.includes("/observations/") &&
    (norm.includes("/skills/") || norm.startsWith("skills/"))
  );
}

/**
 * Extract `{ filePath, text }` chunks targeting `observations/` from an
 * OpenCode `apply_patch` payload.
 */
function extractApplyPatchTargets(patchText) {
  if (typeof patchText !== "string" || !patchText) return [];
  const targets = [];
  let currentPath = "";
  let currentLines = [];

  const flush = () => {
    if (currentPath && isObservationPath(currentPath) && currentLines.length) {
      targets.push({ filePath: currentPath, text: currentLines.join("\n") });
    }
    currentLines = [];
  };

  for (const line of patchText.split(/\r?\n/)) {
    const header = line.match(/^\*\*\*\s+(?:Add|Update)\s+File:\s+(.+)$/);
    if (header) {
      flush();
      currentPath = header[1].trim();
      continue;
    }
    if (line.startsWith("*** ")) {
      flush();
      currentPath = "";
      continue;
    }
    if (currentPath && line.startsWith("+")) {
      currentLines.push(line.slice(1));
    }
  }
  flush();
  return targets;
}

export function inspectToolCall(toolName, args) {
  if (!args || typeof args !== "object") return [];

  const targets = [];
  if (toolName === "write") {
    const filePath = args.filePath || args.file_path || args.path || "";
    const text = typeof args.content === "string" ? args.content : "";
    if (isObservationPath(filePath) && text) {
      targets.push({ filePath, text });
    }
  } else if (toolName === "edit") {
    const filePath = args.filePath || args.file_path || args.path || "";
    const text =
      typeof args.newString === "string"
        ? args.newString
        : typeof args.new_string === "string"
          ? args.new_string
          : "";
    if (isObservationPath(filePath) && text) {
      targets.push({ filePath, text });
    }
  } else if (toolName === "multiedit" || toolName === "multi_edit") {
    const filePath = args.filePath || args.file_path || args.path || "";
    const edits = Array.isArray(args.edits) ? args.edits : [];
    const chunks = [];
    for (const item of edits) {
      if (!item || typeof item !== "object") continue;
      const chunk =
        typeof item.newString === "string"
          ? item.newString
          : typeof item.new_string === "string"
            ? item.new_string
            : "";
      if (chunk) chunks.push(chunk);
    }
    if (isObservationPath(filePath) && chunks.length) {
      targets.push({ filePath, text: chunks.join("\n") });
    }
  } else if (toolName === "apply_patch") {
    const patchText = args.patchText || args.patch_text || args.patch || "";
    targets.push(...extractApplyPatchTargets(patchText));
  } else {
    return [];
  }

  if (!targets.length) return [];

  const combinedText = targets.map((t) => t.text).join("\n");
  const findings = [];
  for (const { label, pattern, hint } of buildRedactionRules()) {
    const rawMatches = combinedText.match(pattern) || [];
    const unique = [...new Set(rawMatches)].sort();
    if (unique.length) {
      const sample = unique
        .slice(0, 3)
        .map((m) => `\`${m.slice(0, 40)}\``)
        .join(", ");
      findings.push(`- ${label}: ${sample}. ${hint}`);
    }
  }
  return findings;
}

export const RedactObservationsPlugin = async () => {
  return {
    "tool.execute.before": async (input, output) => {
      const toolName = input?.tool || "";
      const args = output?.args;
      const findings = inspectToolCall(toolName, args);
      if (findings.length > 0) {
        throw new Error(
          "Blocked by EvoSkills Mandatory Redaction guardrail (OpenCode plugin) " +
            "before writing to `observations/`:\n" +
            findings.join("\n") +
            "\nSanitize these values and retry."
        );
      }
    },
  };
};

export default RedactObservationsPlugin;
