import fs from "node:fs";
import path from "node:path";

export interface SkillInputSpec {
  field: string;
  detail: string;
}

export interface WorkflowStepSpec {
  stepTitle: string;
  actions: string[];
}

export interface SkillSpecification {
  id: string;
  slug: string;
  title: string;
  description: string;
  category: string;
  language: string;
  inputsRequired: SkillInputSpec[];
  workflowSteps: WorkflowStepSpec[];
  rules: string[];
  pitfalls: string[];
  checklist: string[];
}

export interface ValidationSummary {
  slug: string;
  ready: boolean;
  readinessPercent: number;
  presentFields: string[];
  missingFields: string[];
}

export const SKILL_SPEC: SkillSpecification = {
  "id": "243",
  "slug": "aut-github-api-issue-pr-triage",
  "title": "Automating GitHub Issue Labeling, PR Checks, and Release Notes",
  "description": "Implements GitHub Actions workflows and `gh` CLI / Octokit scripts for automated issue labeling, PR size/path checks, stale-issue hygiene, and categorized release notes with least-privilege permissions.",
  "category": "Workflow Automation & Scripting",
  "language": "en",
  "nd30Compliant": false,
  "inputsRequired": [
    {
      "field": "Repository & Trigger Events",
      "detail": "Target repo (`owner/repo`) and triggers (`issues`, `pull_request`, `release`, `schedule`)."
    },
    {
      "field": "Labeling & Triage Rules",
      "detail": "Path-to-label mappings, size thresholds, or issue-form field rules."
    },
    {
      "field": "Security & Fork Policy",
      "detail": "Whether external fork PRs are accepted and which labels/checks require maintainer approval."
    },
    {
      "field": "Release Notes Grouping",
      "detail": "`.github/release.yml` category definitions by label and excluded labels (`chore`, `skip-changelog`)."
    }
  ],
  "workflowSteps": [
    {
      "stepTitle": "Configure Least-Privilege Workflow Permissions",
      "actions": [
        "Declare explicit `permissions:` block on every `.github/workflows/*.yml` file, defaulting `contents: read`.",
        "Separate read-only fork PR validation (`pull_request`) from privileged labeling/commenting (`workflow_run` or safe metadata-only `pull_request_target`)."
      ]
    },
    {
      "stepTitle": "Implement Path and Size PR Labeling",
      "actions": [
        "Configure `actions/labeler` (`.github/labeler.yml`) for path-based labels and a lightweight script for PR line-count size labels.",
        "Add `concurrency:` groups (`group: ${{ github.workflow }}-${{ github.ref }}`, `cancel-in-progress: true`) to cancel redundant runs."
      ]
    },
    {
      "stepTitle": "Automate Issue Triage and Hygiene",
      "actions": [
        "Parse structured GitHub Issue Forms (`.github/ISSUE_TEMPLATE/*.yml`) to apply component/priority labels deterministically.",
        "Ensure bot comments update a single sticky comment (tagged with an HTML marker `<!-- triage-bot -->`) rather than posting duplicates on every push."
      ]
    },
    {
      "stepTitle": "Configure Automated Release Notes",
      "actions": [
        "Create `.github/release.yml` mapping PR labels (`feat`, `fix`, `security`, `dependencies`) to release note sections.",
        "Trigger `gh release create \"$TAG\" --generate-notes` or `softprops/action-gh-release` on semver tag push."
      ]
    },
    {
      "stepTitle": "Test with Act/Dry-Run and Audit Logs",
      "actions": [
        "Validate YAML syntax with `actionlint` to catch expression typos and injection risks.",
        "Test `gh` CLI scripts with `--dry-run` or against a sandbox repository before enabling on `main`."
      ]
    }
  ],
  "rules": [
    "Script injection rule: never interpolate `${{ github.event.issue.title }}` or `pull_request.title` directly inside `run:`; pass via `env:` first.",
    "Fork PR safety: `pull_request_target` checks out the base branch and holds a write token - NEVER `actions/checkout` the PR head SHA inside it.",
    "Sticky comment pattern: search existing comments for `<!-- bot-id -->` and `PATCH` it instead of creating a new comment on every commit.",
    "Rate limit header: inspect `X-RateLimit-Remaining` and `Retry-After` in `gh api` / Octokit scripts."
  ],
  "pitfalls": [
    "Interpolating `${{ github.event.pull_request.title }}` directly in a bash `run:` step, creating a command-injection vulnerability.",
    "Using `pull_request_target` + `actions/checkout` of `github.event.pull_request.head.sha`, exposing repo secrets to untrusted PRs.",
    "Posting a new bot comment on every `synchronize` event, cluttering PR timelines."
  ],
  "checklist": [
    "`.github/workflows/` YAML files with explicit minimal `permissions:` and `concurrency:` blocks.",
    "`.github/labeler.yml` and `.github/release.yml` configs.",
    "Zero `${{ ... }}` inline bash injection patterns, verified with `actionlint`.",
    "Idempotent sticky-comment or label update behavior verified on a test issue/PR."
  ]
};

export function createInputTemplate(): Record<string, string> {
  const template: Record<string, string> = {};
  for (const item of SKILL_SPEC.inputsRequired) {
    template[item.field] = "";
  }
  return template;
}

export function validateSkillInput(payload: Record<string, unknown>): ValidationSummary {
  const presentFields: string[] = [];
  const missingFields: string[] = [];
  for (const item of SKILL_SPEC.inputsRequired) {
    const raw = payload[item.field];
    const hasValue = raw !== undefined && raw !== null && String(raw).trim().length > 0;
    if (hasValue) presentFields.push(item.field);
    else missingFields.push(item.field);
  }
  const total = SKILL_SPEC.inputsRequired.length;
  const readinessPercent = total > 0 ? Math.round((presentFields.length / total) * 1000) / 10 : 100;
  return { slug: SKILL_SPEC.slug, ready: missingFields.length === 0, readinessPercent, presentFields, missingFields };
}

function runCli(): void {
  const args = process.argv.slice(2);
  if (args.includes("--checklist")) {
    console.log(SKILL_SPEC.checklist.map((item, idx) => `${idx + 1}. [ ] ${item}`).join("\n"));
    return;
  }
  const tplIdx = args.indexOf("--template");
  if (tplIdx !== -1 && args[tplIdx + 1]) {
    const outPath = path.resolve(args[tplIdx + 1]);
    fs.writeFileSync(outPath, JSON.stringify(createInputTemplate(), null, 2) + "\n", "utf8");
    console.log("Wrote template:", outPath);
    return;
  }
  const valIdx = args.indexOf("--validate");
  if (valIdx !== -1 && args[valIdx + 1]) {
    const parsed = JSON.parse(fs.readFileSync(path.resolve(args[valIdx + 1]), "utf8")) as Record<string, unknown>;
    const result = validateSkillInput(parsed);
    console.log(JSON.stringify(result, null, 2));
    if (!result.ready) process.exitCode = 2;
    return;
  }
  console.log(JSON.stringify({
    id: SKILL_SPEC.id,
    slug: SKILL_SPEC.slug,
    title: SKILL_SPEC.title,
    category: SKILL_SPEC.category,
    inputs: SKILL_SPEC.inputsRequired.map((x) => x.field),
  }, null, 2));
}

if (process.argv[1] && process.argv[1].endsWith("skill_runner.ts")) {
  runCli();
}
