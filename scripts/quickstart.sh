#!/usr/bin/env bash
set -euo pipefail

SKILL_ID="243"
SKILL_SLUG="aut-github-api-issue-pr-triage"
REPO_URL="https://github.com/vbc-official/aut-github-api-issue-pr-triage.git"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

show_help() {
  cat <<EOF
Usage: bash scripts/quickstart.sh [--info | --inputs | --checklist | --template FILE | --validate FILE | --install DIR]
Skill: [${SKILL_ID}] ${SKILL_SLUG}
EOF
}

show_info() {
  printf 'Skill ID: %s\n' "${SKILL_ID}"
  printf 'Slug:     %s\n' "${SKILL_SLUG}"
  printf 'Repo:     %s\n' "${REPO_URL}"
}

show_inputs() {
  printf 'Required inputs for %s:\n' "${SKILL_SLUG}"
  printf '  - %s: %s\n' "Repository & Trigger Events" "Target repo (`owner/repo`) and triggers (`issues`, `pull_request`, `release`, `schedule`)."
  printf '  - %s: %s\n' "Labeling & Triage Rules" "Path-to-label mappings, size thresholds, or issue-form field rules."
  printf '  - %s: %s\n' "Security & Fork Policy" "Whether external fork PRs are accepted and which labels/checks require maintainer approval."
  printf '  - %s: %s\n' "Release Notes Grouping" "`.github/release.yml` category definitions by label and excluded labels (`chore`, `skip-changelog`)."
}

show_checklist() {
  printf 'Verification checklist for %s:\n' "${SKILL_SLUG}"
  printf '%s\n' "1. [ ] `.github/workflows/` YAML files with explicit minimal `permissions:` and `concurrency:` blocks."
  printf '%s\n' "2. [ ] `.github/labeler.yml` and `.github/release.yml` configs."
  printf '%s\n' "3. [ ] Zero `${{ ... }}` inline bash injection patterns, verified with `actionlint`."
  printf '%s\n' "4. [ ] Idempotent sticky-comment or label update behavior verified on a test issue/PR."
}

MODE="${1:---info}"
case "${MODE}" in
  --help|-h) show_help ;;
  --info) show_info ;;
  --inputs) show_inputs ;;
  --checklist) show_checklist ;;
  --template)
    OUT_FILE="${2:-input-template.json}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --template "${OUT_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --template "${OUT_FILE}"; fi
    ;;
  --validate)
    IN_FILE="${2:?Missing input JSON file path}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --validate "${IN_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --validate "${IN_FILE}"; fi
    ;;
  --install)
    TARGET_DIR="${2:-.agents/skills/${SKILL_SLUG}}"
    git clone "${REPO_URL}" "${TARGET_DIR}"
    ;;
  *)
    show_help
    exit 1
    ;;
esac
