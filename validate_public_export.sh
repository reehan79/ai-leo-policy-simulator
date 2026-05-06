#!/usr/bin/env bash
# validate_public_export.sh
# Pre-publication validator for the AI-LEO Policy Simulator public export.
# Runs from the export root. Exits non-zero on any FAIL; warns on DOI_PENDING.

set -uo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "${ROOT_DIR}"

FAILS=0
WARNS=0

pass() { printf "  [PASS] %s\n" "$1"; }
fail() { printf "  [FAIL] %s\n" "$1"; FAILS=$((FAILS + 1)); }
warn() { printf "  [WARN] %s\n" "$1"; WARNS=$((WARNS + 1)); }

section() { printf "\n==> %s\n" "$1"; }

# 1. Required files exist
section "1. Required files"
REQUIRED_FILES=(
  "README.md"
  "LICENSE"
  "CITATION.cff"
  ".zenodo.json"
  "requirements.txt"
  "REPRODUCIBILITY.md"
  "DATA_AVAILABILITY.md"
  "NON_OPERATIONAL_NOTICE.md"
  "CHANGELOG_PUBLIC.md"
  "CONTRIBUTING.md"
  "SECURITY.md"
  "validate_public_export.sh"
  "docs/ARCHITECTURE.md"
  "docs/GOVERNANCE_REGIMES.md"
  "docs/SCREENSHOTS.md"
  "docs/CITATION_AND_DOI.md"
  "screenshots/ai_leo_screenshot_collage.png"
)

for f in "${REQUIRED_FILES[@]}"; do
  if [ -e "${f}" ]; then
    pass "${f}"
  else
    fail "missing: ${f}"
  fi
done

REQUIRED_DIRS=(
  "phaseC"
  "phaseC/src"
  "phaseC/scripts"
  "phaseC/configs"
  "phaseC/tests"
  "phaseC/backend"
  "phaseC/frontend"
  "website_static"
  "screenshots"
  "evidence_pack_preview"
)

for d in "${REQUIRED_DIRS[@]}"; do
  if [ -d "${d}" ]; then
    pass "${d}/"
  else
    fail "missing directory: ${d}/"
  fi
done

# 2. Forbidden paths absent
section "2. Forbidden paths absent"
FORBIDDEN_DIRS=(
  "paperA"
  "paperB"
  "submission"
  "node_modules"
  ".next"
  ".venv"
  "__pycache__"
  "input"
  "sot"
)

for name in "${FORBIDDEN_DIRS[@]}"; do
  hits="$(find . -name "${name}" -print 2>/dev/null | head -5 || true)"
  if [ -z "${hits}" ]; then
    pass "no '${name}' directory or file present"
  else
    fail "forbidden path '${name}' present:"
    printf "%s\n" "${hits}" | sed 's/^/         /'
  fi
done

# Forbidden path tokens in any file path
FORBIDDEN_PATH_TOKENS=("/home/ubuntu" "work/thesis" "Editorial Manager")
for tok in "${FORBIDDEN_PATH_TOKENS[@]}"; do
  hits="$(find . -path "*${tok}*" -print 2>/dev/null | head -5 || true)"
  if [ -z "${hits}" ]; then
    pass "no path containing '${tok}'"
  else
    fail "forbidden path token '${tok}' present:"
    printf "%s\n" "${hits}" | sed 's/^/         /'
  fi
done

# 3. Forbidden private strings absent (in file contents)
section "3. Forbidden private strings absent (file contents)"
FORBIDDEN_PATTERNS=(
  "\\+92"
  "322 5063748"
  "Editorial Manager"
  "ASR technical"
  "reviewer correspondence"
  "/home/ubuntu"
  "work/thesis"
)

for pat in "${FORBIDDEN_PATTERNS[@]}"; do
  if grep -rIE --binary-files=without-match \
      --exclude-dir='.git' \
      --exclude='validate_public_export.sh' \
      "${pat}" . > /tmp/_validate_export_hits.txt 2>/dev/null; then
    fail "forbidden string '${pat}' present:"
    head -5 /tmp/_validate_export_hits.txt | sed 's/^/         /'
  else
    pass "no occurrence of '${pat}'"
  fi
done
rm -f /tmp/_validate_export_hits.txt

# 4. DOI_PENDING warning
section "4. DOI_PENDING warning (non-fatal)"
if grep -rIE --binary-files=without-match \
    --exclude-dir='.git' \
    --exclude='validate_public_export.sh' \
    'DOI_PENDING' . > /tmp/_validate_doi_hits.txt 2>/dev/null; then
  count="$(wc -l < /tmp/_validate_doi_hits.txt | tr -d ' ')"
  warn "DOI_PENDING placeholder appears in ${count} location(s); replace once Zenodo mints DOIs."
else
  pass "no DOI_PENDING placeholders remain"
fi
rm -f /tmp/_validate_doi_hits.txt

# 5. Summary
section "Summary"
printf "  Failures : %d\n" "${FAILS}"
printf "  Warnings : %d\n" "${WARNS}"

if [ "${FAILS}" -gt 0 ]; then
  printf "\nRESULT: FAIL\n"
  exit 1
fi

printf "\nRESULT: PASS%s\n" "$([ "${WARNS}" -gt 0 ] && echo " (with warnings)")"
exit 0
