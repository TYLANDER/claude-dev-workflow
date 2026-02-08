# Commit, Push, and Create PR (Enhanced)

The ONE command developers need to submit their work. This comprehensive command
validates, commits, pushes, and creates a PR with preview environment links.

Integrates with `/precommit` for validation — if precommit was already run,
skips redundant checks via validation certificate.

## Pre-computed Context

```bash
git status --short
git diff --stat
git log origin/main..HEAD --oneline 2>/dev/null || echo "No commits ahead of main"
gh pr list --head $(git branch --show-current) 2>/dev/null || echo "No existing PR"
```

## Flags

| Flag               | Effect                                               |
| ------------------ | ---------------------------------------------------- |
| `--quick`          | Skip tests and build, keep formatting and security   |
| `--thorough`       | Add OWASP security scan + code quality suggestions   |
| `--no-docs`        | Skip documentation prompt (Step 6)                   |
| `--precommit-done` | Trust that `/precommit` was already run successfully |

## Instructions

Follow these steps in order. If any critical step fails, stop and report the
issue to the user.

---

### Step 0: Precommit Validation Gate

Check if precommit validation has already been performed in this session.

**If `--precommit-done` flag is used:**

1. Trust the previous validation — skip Steps 1-4
2. Proceed directly to Step 5 (Secret Detection)

**If `--quick` flag is used:**

1. Run only: Format (Step 1) + Secret Detection (Step 5)
2. Skip Steps 2-4 (lint, tests, build)

**Otherwise (default):**

1. Run the full `/precommit` logic (analyze the diff, select appropriate checks)
2. If any blocking check fails, STOP and report
3. If all checks pass, capture the validation certificate fields:
   - `Checks-Run`: comma-separated list of phases that ran
   - `Files-Hash`: first 8 chars of SHA of sorted changed files list

---

### Step 1: Format Changed Files

Format all staged/changed files to ensure consistent code style:

```bash
# Get list of changed files
CHANGED_FILES=$(git diff --name-only HEAD~1 2>/dev/null || git diff --name-only --cached)

# Format TypeScript/JavaScript files
echo "$CHANGED_FILES" | grep -E '\.(ts|tsx|js|jsx)$' | xargs -r npx prettier --write 2>/dev/null
echo "$CHANGED_FILES" | grep -E '\.(ts|tsx|js|jsx)$' | xargs -r npx eslint --fix 2>/dev/null || true

# Format JSON/Markdown files
echo "$CHANGED_FILES" | grep -E '\.(json|md)$' | xargs -r npx prettier --write 2>/dev/null || true

# Format Swift files (if swift-format available)
if command -v swift-format &>/dev/null; then
  echo "$CHANGED_FILES" | grep -E '\.swift$' | xargs -r swift-format -i 2>/dev/null || true
fi

# Format C# files (if dotnet available)
if command -v dotnet &>/dev/null; then
  echo "$CHANGED_FILES" | grep -E '\.cs$' | while read file; do
    dotnet format --include "$file" 2>/dev/null || true
  done
fi
```

**Note:** Re-stage any formatted files after this step.

---

### Step 2: Pre-flight Validation (Lint + Type-check)

Run quick validation to catch issues early:

```bash
npx turbo run lint type-check --filter='...[origin/main]' --output-logs=errors-only
```

**If validation fails:**

1. Show the errors clearly
2. Ask the user: "Validation failed. Would you like me to attempt auto-fix, or
   would you prefer to fix manually?"
3. If auto-fix chosen, run formatting again and re-validate
4. If still failing, stop and let user fix manually

---

### Step 3: Run Unit Tests

**Skip this step if `--quick` flag is used.**

Run tests for changed packages:

```bash
npx turbo run test --filter='...[origin/main]' --output-logs=errors-only
```

**For iOS changes (if Swift files modified):**

```bash
SWIFT_CHANGED=$(git diff --name-only HEAD~1 2>/dev/null | grep -E '\.swift$' || true)

if [ -n "$SWIFT_CHANGED" ]; then
  echo "Swift files changed, running iOS tests..."
  cd apps/your-ios-app && xcodebuild test \
    -scheme YourApp \
    -destination 'platform=iOS Simulator,name=iPhone 15 Pro' \
    -quiet \
    2>/dev/null || echo "iOS tests skipped (simulator not available)"
  cd -
fi
```

**If tests fail:**

1. Show failing tests clearly
2. Ask user: "Tests failed. Run /test-fix to diagnose and fix?"
3. Stop until tests pass (do not proceed with broken tests)

---

### Step 4: Build Verification

**Skip this step if `--quick` flag is used.**

Verify the build succeeds before committing:

```bash
npx turbo run build --filter='...[origin/main]' --output-logs=errors-only
```

**If build fails:**

1. Show build errors clearly
2. Stop and let user fix the compilation issues

---

### Step 5: Secret Detection (CRITICAL)

**Never skip this step, even with `--quick` flag.**

Scan for potential secrets in staged files:

```bash
# Use gitleaks if available (more thorough)
if command -v gitleaks &>/dev/null; then
  gitleaks detect --staged --no-banner 2>/dev/null
else
  # Fallback to regex scan
  git diff --cached --name-only | while read file; do
    if [ -f "$file" ]; then
      grep -inE "(password|secret|api[_-]?key|token|private[_-]?key|AWS_|STRIPE_|DATABASE_URL|REDIS_URL)" "$file" && \
        echo "POSSIBLE SECRET in $file"
    fi
  done
fi
```

**If secrets detected:** STOP immediately and warn the user. Do NOT proceed with
commit. Suggest using environment variables instead.

---

### Step 6: Issue Linking

Check for open issues that this commit might address:

```bash
# List open issues assigned to the current user
gh issue list --assignee @me --state open --limit 10

# Or search for related issues by keyword
gh issue list --state open --search "<relevant keywords from changes>" --limit 5
```

**Ask the user:**

"Does this commit address any GitHub issues? Enter issue numbers (e.g.,
123, 456) or 'none':"

**For each issue number provided:**

1. Fetch the issue details:
   ```bash
   gh issue view <number> --json title,labels -q '.title'
   ```
2. Ask: "Does this **fix** (close) or **relate to** issue #<number>: <title>?"
   - **Fix**: The issue will be auto-closed when the PR merges
   - **Relate**: Links the issue but doesn't close it

**Track the issue references** to include in the commit message footer and PR
body (Step 7 and 9).

---

### Step 7: Stage and Commit

1. Stage all relevant changed files:

   ```bash
   git add <relevant files>
   ```

2. Compute the validation certificate fields:

   ```bash
   # Generate files hash for CI trust verification
   FILES_HASH=$(git diff --cached --name-only | sort | sha256sum | cut -c1-8)
   ```

3. Create a conventional commit message based on the changes:
   - Analyze the diff to determine the type: `feat:`, `fix:`, `refactor:`,
     `docs:`, `test:`, `chore:`
   - Write a concise, descriptive message focusing on the "why"
   - **Include issue references** in the footer if provided in Step 6
   - **Include validation certificate** so CI can trust local validation
   - Use the HEREDOC format to ensure proper formatting:

   ```bash
   git commit -m "$(cat <<'EOF'
   <type>(<scope>): <description>

   <optional body explaining what changed and why>

   Fixes #<issue_number>
   Relates to #<issue_number>

   Validated-By: claude-code
   Checks-Run: <comma-separated list of checks that passed>
   Files-Hash: <8-char hash from step above>
   Co-Authored-By: Claude Opus 4.6 <noreply@anthropic.com>
   EOF
   )"
   ```

**Notes:**

- Only include "Fixes" or "Relates to" lines if issues were provided in Step 6
- The "Fixes #X" syntax will auto-close the issue when the PR merges
- The `Validated-By` trailer tells CI to use the light verification path
- The `Files-Hash` lets CI verify the same files were validated locally

---

### Step 8: Documentation Check

**Skip this step if `--no-docs` flag is used.**

Check if documentation should be updated:

```bash
# Check if source files (not just tests/config) were changed
SOURCE_CHANGED=$(git diff --name-only HEAD~1 2>/dev/null | \
  grep -E '\.(ts|tsx|js|jsx|swift|cs)$' | \
  grep -vE '(test|spec|\.d\.ts)' || true)
```

**If source files changed:**

Ask the user: "Source files were modified. Would you like to run `/doc-write` to
update documentation? This will create a separate docs commit."

If user agrees:

1. Run the doc-write agent to update relevant docs
2. Create a separate `docs:` commit with the documentation updates
3. Continue to push step

---

### Step 9: Push to Remote

```bash
git push -u origin $(git branch --show-current)
```

---

### Step 10: Create or Update PR

**If no PR exists for this branch:**

Create a PR with comprehensive details. **Include issue references from Step 6**
in the Related Issues section:

```bash
gh pr create --title "<conventional commit title>" --body "$(cat <<'EOF'
## Summary
<2-3 bullet points describing what changed>

## Changes
<List of files/features modified>

## Test Plan
- [x] Formatted code
- [x] Lint and type-check pass
- [x] Unit tests pass
- [x] Build succeeds
- [x] No secrets detected
- [ ] Review preview environments

## Related Issues
<!-- Include issue references from Step 6 -->
- Closes #<issue_number> <!-- For issues this PR fixes -->
- Relates to #<issue_number> <!-- For related but not fixed issues -->

## Validation
Local validation performed with checks: <Checks-Run value>

---
🤖 Generated with [Claude Code](https://claude.ai/code)
EOF
)"
```

**Note:** GitHub automatically links PRs to issues when using keywords like
"Closes", "Fixes", or "Resolves". Issues with "Closes" will be automatically
closed when the PR merges.

**If a PR already exists:** Just push; the PR will auto-update.

---

### Step 11: Get Preview URLs

Wait for Vercel deployments and retrieve preview URLs:

```bash
# Get PR number
PR_NUMBER=$(gh pr view --json number -q '.number')

# Poll for Vercel deployment (up to 2 minutes)
for i in {1..12}; do
  PREVIEW_URLS=$(gh pr view $PR_NUMBER --json comments \
    -q '.comments[] | select(.body | contains("vercel.app")) | .body' | \
    grep -oE 'https://[a-zA-Z0-9-]+\.vercel\.app' | head -3)
  if [ -n "$PREVIEW_URLS" ]; then
    break
  fi
  sleep 10
done
```

---

### Step 12: Output Summary

After completing all steps, provide a summary:

```markdown
## PR Created Successfully

### Pull Request

https://github.com/<owner>/<repo>/pull/<number>

### Validation Summary

| Check             | Status |
| ----------------- | ------ |
| Formatting        | Passed |
| Lint + Type-check | Passed |
| Unit Tests        | Passed |
| Build             | Passed |
| Secret Scan       | Passed |

### Preview Environments

| App              | Preview URL                       |
| ---------------- | --------------------------------- |
| web-app     | <Vercel preview URL if available> |
| admin-app | <Vercel preview URL if available> |

### CI Status

- Watch: https://github.com/<owner>/<repo>/actions
- Trust level: VERIFIED (local validation embedded in commit)

### Next Steps

1. Wait for CI to pass (should be fast — local validation trusted)
2. Request code review from a team member
3. Address any review feedback
4. Merge when approved
```

---

## Thorough Mode (`--thorough`)

When `--thorough` flag is specified, add these additional checks after Step 4:

### Additional: OWASP Security Scan

```bash
# Check for common vulnerabilities
npx turbo run security-scan --filter='...[origin/main]' 2>/dev/null || \
  echo "Security scan not configured - skipping"
```

### Additional: Code Quality Review

Ask the code-simplifier agent to review the changes and suggest improvements.
Report suggestions to user but don't block commit.

---

## Error Handling

| Error                      | Action                          |
| -------------------------- | ------------------------------- |
| Validation fails           | Offer auto-fix or manual fix    |
| Tests fail                 | Stop, suggest `/test-fix`       |
| Build fails                | Stop, show errors               |
| Secrets detected           | STOP immediately, never proceed |
| Push fails (behind remote) | Offer to pull/rebase            |
| PR creation fails          | Check if PR exists, show URL    |

---

## Notes

- **Always run secret detection** — this is a safety-critical check
- **Tests and build are mandatory** unless `--quick` flag is used
- Use conventional commits for consistent changelog generation
- Include Co-Authored-By line for attribution
- Documentation updates go in a separate commit for clean history
- Provide actionable next steps in the summary
- The `Validated-By` trailer enables CI fast-path (light verification only)
