# Automating GitHub Issue Labeling, PR Checks, and Release Notes (Tự động hóa gắn nhãn Issue, kiểm tra PR và xuất Release Notes trên GitHub)

> **Category / Danh mục:** Workflow Automation & Scripting | **Repository:** `vbc-official/aut-github-api-issue-pr-triage` | **License:** MIT

- **EN:** Implements GitHub Actions workflows and `gh` CLI / Octokit scripts for automated issue labeling, PR size/path checks, stale-issue hygiene, and categorized release notes with least-privilege permissions.
- **VI:** **Tự động hóa gắn nhãn Issue, kiểm tra PR và xuất Release Notes trên GitHub** - Triển khai GitHub Actions và script gh CLI / Octokit để tự động gắn nhãn issue, kiểm tra kích thước/đường dẫn PR, dọn issue cũ và tạo ghi chú phát hành theo nhóm với quyền tối thiểu.

---

## 1. Overview & Core Capabilities / Tổng quan & Chức năng

This bilingual SEO skill equips AI agents and practitioners with a complete, repeatable execution workflow for **Automating GitHub Issue Labeling, PR Checks, and Release Notes** (**Tự động hóa gắn nhãn Issue, kiểm tra PR và xuất Release Notes trên GitHub**):
1. **Input Schema Enforcement / Kiểm tra đầu vào:** Validates 4 required input fields before execution begins.
2. **Structured 5-Step Workflow / Quy trình 5 bước chuẩn:** Guides execution from discovery and standards checks through final deliverable generation.
3. **Guardrails & Quality Gate / Kiểm soát chất lượng:** Enforces domain rules, highlights common failure modes, and provides a 4-item verification checklist.

## 2. When to Use & Sample Prompts / Khi nào sử dụng & Câu lệnh mẫu

- Auto-labeling pull requests by changed file paths (`src/api/`, `docs/`, `infra/`) or PR diff size (`size/S`, `size/XL`).
- Triaging incoming GitHub issues by template fields, keywords, or missing reproduction steps.
- Generating categorized GitHub Release notes (`Features`, `Bug Fixes`, `Dependencies`) automatically on tag push.
- Auditing and tightening `GITHUB_TOKEN` permissions and `pull_request_target` security in existing workflows.

**Sample Prompts (EN / VI):**
- *"Use `aut-github-api-issue-pr-triage` to execute Automating GitHub Issue Labeling, PR Checks, and Release Notes for my current project."*
- *"Áp dụng skill `aut-github-api-issue-pr-triage` (Tự động hóa gắn nhãn Issue, kiểm tra PR và xuất Release Notes trên GitHub) cho dự án hiện tại và xuất checklist nghiệm thu."*
- *"Generate the required input template and verification checklist for Automating GitHub Issue Labeling, PR Checks, and Release Notes."*

## 3. Core Principles & Standards / Nguyên tắc & Tiêu chuẩn

- Enforce least-privilege `permissions:` at the workflow or job level (e.g., `issues: write`, `pull-requests: write`, `contents: read`).
- Never run untrusted fork code under `pull_request_target` with write tokens; keep fork PRs on `pull_request` with read-only permissions.
- Pin third-party GitHub Actions to full 40-character commit SHAs (`uses: actions/checkout@<sha> # v4`) in production repos.
- Respect GitHub REST/GraphQL primary and secondary rate limits by batching queries and avoiding comment-spam loops.

## 4. Required Inputs / Dữ liệu đầu vào

| Input Field | Requirement & Format |
| :--- | :--- |
| **Repository & Trigger Events** | Target repo (`owner/repo`) and triggers (`issues`, `pull_request`, `release`, `schedule`). |
| **Labeling & Triage Rules** | Path-to-label mappings, size thresholds, or issue-form field rules. |
| **Security & Fork Policy** | Whether external fork PRs are accepted and which labels/checks require maintainer approval. |
| **Release Notes Grouping** | `.github/release.yml` category definitions by label and excluded labels (`chore`, `skip-changelog`). |

**Sample JSON Payload (`input.json`):**
```json
{
  "Repository & Trigger Events": "<Target repo (`owner/repo`) and triggers (`issues>",
  "Labeling & Triage Rules": "<Path-to-label mappings, size thresholds, or issu>",
  "Security & Fork Policy": "<Whether external fork PRs are accepted and which>",
  "Release Notes Grouping": "<`.github/release.yml` category definitions by la>"
}
```

## 5. Step-by-Step Workflow / Quy trình thực hiện từng bước

### Step 1: Configure Least-Privilege Workflow Permissions
  - Declare explicit `permissions:` block on every `.github/workflows/*.yml` file, defaulting `contents: read`.
  - Separate read-only fork PR validation (`pull_request`) from privileged labeling/commenting (`workflow_run` or safe metadata-only `pull_request_target`).

### Step 2: Implement Path and Size PR Labeling
  - Configure `actions/labeler` (`.github/labeler.yml`) for path-based labels and a lightweight script for PR line-count size labels.
  - Add `concurrency:` groups (`group: ${{ github.workflow }}-${{ github.ref }}`, `cancel-in-progress: true`) to cancel redundant runs.

### Step 3: Automate Issue Triage and Hygiene
  - Parse structured GitHub Issue Forms (`.github/ISSUE_TEMPLATE/*.yml`) to apply component/priority labels deterministically.
  - Ensure bot comments update a single sticky comment (tagged with an HTML marker `<!-- triage-bot -->`) rather than posting duplicates on every push.

### Step 4: Configure Automated Release Notes
  - Create `.github/release.yml` mapping PR labels (`feat`, `fix`, `security`, `dependencies`) to release note sections.
  - Trigger `gh release create "$TAG" --generate-notes` or `softprops/action-gh-release` on semver tag push.

### Step 5: Test with Act/Dry-Run and Audit Logs
  - Validate YAML syntax with `actionlint` to catch expression typos and injection risks.
  - Test `gh` CLI scripts with `--dry-run` or against a sandbox repository before enabling on `main`.

## 6. Rules, Formulas & Guardrails / Quy tắc & Định mức kiểm soát

- Script injection rule: never interpolate `${{ github.event.issue.title }}` or `pull_request.title` directly inside `run:`; pass via `env:` first.
- Fork PR safety: `pull_request_target` checks out the base branch and holds a write token - NEVER `actions/checkout` the PR head SHA inside it.
- Sticky comment pattern: search existing comments for `<!-- bot-id -->` and `PATCH` it instead of creating a new comment on every commit.
- Rate limit header: inspect `X-RateLimit-Remaining` and `Retry-After` in `gh api` / Octokit scripts.

## 7. Common Pitfalls & Verification Checklist / Lỗi thường gặp & Checklist nghiệm thu

### Common Pitfalls to Avoid
- [!] Interpolating `${{ github.event.pull_request.title }}` directly in a bash `run:` step, creating a command-injection vulnerability.
- [!] Using `pull_request_target` + `actions/checkout` of `github.event.pull_request.head.sha`, exposing repo secrets to untrusted PRs.
- [!] Posting a new bot comment on every `synchronize` event, cluttering PR timelines.

### Verification Checklist
- [ ] `.github/workflows/` YAML files with explicit minimal `permissions:` and `concurrency:` blocks.
- [ ] `.github/labeler.yml` and `.github/release.yml` configs.
- [ ] Zero `${{ ... }}` inline bash injection patterns, verified with `actionlint`.
- [ ] Idempotent sticky-comment or label update behavior verified on a test issue/PR.

## 8. Installation & Repository Layout / Hướng dẫn Cài đặt & Cấu trúc Kho

### Quick Install / Cài đặt nhanh
```bash
git clone https://github.com/vbc-official/aut-github-api-issue-pr-triage.git
```

- **Antigravity Plugin:** Copy this repository into `%USERPROFILE%\.gemini\config\plugins\aut-github-api-issue-pr-triage` (Windows) or `~/.gemini/config/plugins/aut-github-api-issue-pr-triage` (macOS/Linux).
- **Standalone Skill (Antigravity / Claude Code / Codex / Cursor / Gemini CLI):** Copy `skills/aut-github-api-issue-pr-triage/` into `.agents/skills/aut-github-api-issue-pr-triage` or `.claude/skills/aut-github-api-issue-pr-triage`.

### Repository Layout / Cấu trúc tệp
```text
aut-github-api-issue-pr-triage/
├── SKILL.md                              # Bilingual EN/VI agent instruction specification
├── skills/aut-github-api-issue-pr-triage/SKILL.md         # Plugin-compatible skill path
├── plugin.json                           # Antigravity plugin manifest
├── README.md                             # Bilingual EN/VI user & SEO guide
└── assets/icon.svg
```

## License / Giấy phép

MIT License - Copyright (c) 2026 Vietnam Enterprise Community Development Co., Ltd. (VBC).
