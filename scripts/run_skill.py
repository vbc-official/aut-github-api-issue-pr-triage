#!/usr/bin/env python3
"""Python runner and input validator for aut-github-api-issue-pr-triage."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

SKILL_SPEC: Dict[str, Any] = json.loads(r"""{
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
}""")


def build_template() -> Dict[str, str]:
    """Create starter JSON keyed by every required field."""
    return {item["field"]: "" for item in SKILL_SPEC["inputsRequired"]}


def validate_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate input JSON against required fields."""
    missing: List[str] = []
    present: List[str] = []
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        val = payload.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
        else:
            present.append(field)
    total = len(SKILL_SPEC["inputsRequired"])
    score = round((len(present) / total) * 100, 1) if total else 100.0
    return {
        "skill": SKILL_SPEC["slug"],
        "ready": len(missing) == 0,
        "readinessPercent": score,
        "presentFields": present,
        "missingFields": missing,
    }


def render_runbook(payload: Dict[str, Any]) -> str:
    """Render structured Markdown runbook from supplied inputs."""
    lines = [
        f"# Runbook: [{SKILL_SPEC['id']}] {SKILL_SPEC['title']}",
        f"- Category: {SKILL_SPEC['category']}",
        "",
        "## Provided Inputs",
    ]
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        lines.append(f"- **{field}**: {payload.get(field, '<missing>')}")
    lines.append("")
    lines.append("## Workflow Steps")
    for idx, step in enumerate(SKILL_SPEC["workflowSteps"], start=1):
        lines.append(f"{idx}. **{step['stepTitle']}**")
        for act in step["actions"]:
            lines.append(f"   - {act}")
    lines.append("")
    lines.append("## Checklist")
    for chk in SKILL_SPEC["checklist"]:
        lines.append(f"- [ ] {chk}")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Runner for {SKILL_SPEC['slug']}")
    parser.add_argument("--info", action="store_true")
    parser.add_argument("--checklist", action="store_true")
    parser.add_argument("--template", metavar="FILE")
    parser.add_argument("--validate", metavar="FILE")
    parser.add_argument("--runbook", metavar="FILE")
    args = parser.parse_args()

    if args.template:
        out_path = Path(args.template)
        out_path.write_text(json.dumps(build_template(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote starter input template to {out_path}")
        return 0
    if args.validate:
        data = json.loads(Path(args.validate).read_text(encoding="utf-8"))
        report = validate_payload(data)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0 if report["ready"] else 2
    if args.runbook:
        data = json.loads(Path(args.runbook).read_text(encoding="utf-8"))
        print(render_runbook(data))
        return 0
    if args.checklist:
        for idx, chk in enumerate(SKILL_SPEC["checklist"], start=1):
            print(f"{idx}. [ ] {chk}")
        return 0

    print(json.dumps({
        "id": SKILL_SPEC["id"],
        "slug": SKILL_SPEC["slug"],
        "title": SKILL_SPEC["title"],
        "category": SKILL_SPEC["category"],
        "requiredInputCount": len(SKILL_SPEC["inputsRequired"]),
        "workflowStepCount": len(SKILL_SPEC["workflowSteps"]),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
