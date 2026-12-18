---
name: aut-github-api-issue-pr-triage
description: >-
  Use when: Auto-labeling pull requests by changed file paths (`src/api/`, `docs/`, `infra/`) or PR diff size (`size/S`, `size/XL`). Implements GitHub Actions workflows and `gh` CLI / Octokit scripts for automated issue labeling, PR size/path checks, stale-issue hygiene, and categorized release notes with least-privilege permissions. Produces: `.github/workflows/` YAML files with explicit minimal `permissions:` and `concurrency:` blocks. | Kích hoạt khi cần: Tự động hóa gắn nhãn Issue, kiểm tra PR và xuất Release Notes trên GitHub - Triển khai GitHub Actions và script gh CLI / Octokit để tự động gắn nhãn issue, kiểm tra kích thước/đường dẫn PR, dọn issue cũ và tạo ghi chú phát hành theo nhóm với quyền tối thiểu..
---

# Automating GitHub Issue Labeling, PR Checks, and Release Notes (Tự động hóa gắn nhãn Issue, kiểm tra PR và xuất Release Notes trên GitHub)

> **Language Rule / Quy tắc ngôn ngữ:** Respond in the user's language (English or Vietnamese) or bilingually when requested.
> **Category / Danh mục:** Workflow Automation & Scripting | **Repository:** `vbc-official/aut-github-api-issue-pr-triage`
> **VI Summary:** Triển khai GitHub Actions và script gh CLI / Octokit để tự động gắn nhãn issue, kiểm tra kích thước/đường dẫn PR, dọn issue cũ và tạo ghi chú phát hành theo nhóm với quyền tối thiểu.

## 1. When to Use / Khi nào kích hoạt
- Auto-labeling pull requests by changed file paths (`src/api/`, `docs/`, `infra/`) or PR diff size (`size/S`, `size/XL`).
- Triaging incoming GitHub issues by template fields, keywords, or missing reproduction steps.
- Generating categorized GitHub Release notes (`Features`, `Bug Fixes`, `Dependencies`) automatically on tag push.
- Auditing and tightening `GITHUB_TOKEN` permissions and `pull_request_target` security in existing workflows.

## 2. Core Principles & Standards / Nguyên tắc & Tiêu chuẩn
- Enforce least-privilege `permissions:` at the workflow or job level (e.g., `issues: write`, `pull-requests: write`, `contents: read`).
- Never run untrusted fork code under `pull_request_target` with write tokens; keep fork PRs on `pull_request` with read-only permissions.
- Pin third-party GitHub Actions to full 40-character commit SHAs (`uses: actions/checkout@<sha> # v4`) in production repos.
- Respect GitHub REST/GraphQL primary and secondary rate limits by batching queries and avoiding comment-spam loops.

## 3. Required Inputs / Dữ liệu đầu vào
| Input Field | Requirement & Format |
| :--- | :--- |
| **Repository & Trigger Events** | Target repo (`owner/repo`) and triggers (`issues`, `pull_request`, `release`, `schedule`). |
| **Labeling & Triage Rules** | Path-to-label mappings, size thresholds, or issue-form field rules. |
| **Security & Fork Policy** | Whether external fork PRs are accepted and which labels/checks require maintainer approval. |
| **Release Notes Grouping** | `.github/release.yml` category definitions by label and excluded labels (`chore`, `skip-changelog`). |

## 4. Step-by-Step Workflow / Quy trình thực hiện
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

## 5. Rules, Formulas & Guardrails / Quy tắc kiểm soát
- Script injection rule: never interpolate `${{ github.event.issue.title }}` or `pull_request.title` directly inside `run:`; pass via `env:` first.
- Fork PR safety: `pull_request_target` checks out the base branch and holds a write token - NEVER `actions/checkout` the PR head SHA inside it.
- Sticky comment pattern: search existing comments for `<!-- bot-id -->` and `PATCH` it instead of creating a new comment on every commit.
- Rate limit header: inspect `X-RateLimit-Remaining` and `Retry-After` in `gh api` / Octokit scripts.

## 6. Common Pitfalls & Verification Checklist / Lỗi thường gặp & Checklist nghiệm thu
### Common Pitfalls to Avoid
- [!] Interpolating `${{ github.event.pull_request.title }}` directly in a bash `run:` step, creating a command-injection vulnerability.
- [!] Using `pull_request_target` + `actions/checkout` of `github.event.pull_request.head.sha`, exposing repo secrets to untrusted PRs.
- [!] Posting a new bot comment on every `synchronize` event, cluttering PR timelines.

### Verification Checklist
- [ ] `.github/workflows/` YAML files with explicit minimal `permissions:` and `concurrency:` blocks.
- [ ] `.github/labeler.yml` and `.github/release.yml` configs.
- [ ] Zero `${{ ... }}` inline bash injection patterns, verified with `actionlint`.
- [ ] Idempotent sticky-comment or label update behavior verified on a test issue/PR.
