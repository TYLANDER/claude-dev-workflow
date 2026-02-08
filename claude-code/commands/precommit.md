# Smart Precommit Validation

One command to validate your changes before committing. Analyzes your diff and
runs exactly the right checks — no more, no less.

## Pre-computed Context

```bash
echo "=== CHANGE ANALYSIS ==="
echo "Staged files:"
git diff --cached --name-only --diff-filter=d 2>/dev/null | head -40
echo "---"
echo "Unstaged changes:"
git diff --name-only --diff-filter=d 2>/dev/null | head -40
echo "---"
echo "File type breakdown (staged + unstaged):"
ALL_CHANGED=$(git diff --name-only HEAD 2>/dev/null || git diff --name-only --cached)
echo "  TypeScript/JS: $(echo "$ALL_CHANGED" | grep -cE '\.(ts|tsx|js|jsx)$' || echo 0)"
echo "  Swift: $(echo "$ALL_CHANGED" | grep -cE '\.swift$' || echo 0)"
echo "  C#/.NET: $(echo "$ALL_CHANGED" | grep -cE '\.cs$' || echo 0)"
echo "  Config/JSON: $(echo "$ALL_CHANGED" | grep -cE '\.(json|yml|yaml|toml)$' || echo 0)"
echo "  Styles/CSS: $(echo "$ALL_CHANGED" | grep -cE '\.(css|scss)$' || echo 0)"
echo "  Markdown/Docs: $(echo "$ALL_CHANGED" | grep -cE '\.md$' || echo 0)"
echo "  Terraform: $(echo "$ALL_CHANGED" | grep -cE '\.tf$' || echo 0)"
echo "  Workflows: $(echo "$ALL_CHANGED" | grep -c '.github/workflows/' || echo 0)"
echo "---"
echo "Total files changed: $(echo "$ALL_CHANGED" | wc -l | xargs)"
echo "---"
echo "Packages affected:"
echo "$ALL_CHANGED" | grep -E '^(apps|packages|services)/' | cut -d'/' -f1-2 | sort -u
echo "---"
echo "Lines changed (additions + deletions):"
git diff --stat HEAD 2>/dev/null | tail -1
```

## Flags

| Flag              | Effect                                        |
| ----------------- | --------------------------------------------- |
| `--force`         | Run ALL checks regardless of change analysis  |
| `--skip-tests`    | Skip test execution (keep lint/type/security) |
| `--ci-equivalent` | Run the exact same checks CI would run        |

## Instructions

You are an AI-driven precommit validator. Analyze the pre-computed context above
to determine WHICH checks to run. Follow the decision matrix below.

### Phase 0: Classify the Change

Based on the file breakdown, classify this change into one or more categories:

| Category               | Trigger                                                          | Checks Selected                             |
| ---------------------- | ---------------------------------------------------------------- | ------------------------------------------- |
| **docs-only**          | Only .md files changed                                           | Format only                                 |
| **config-only**        | Only .json/.yml/.yaml/.toml (not package.json)                   | Format + validate syntax                    |
| **style-only**         | Only .css/.scss files, or only formatting diffs                  | Format + lint                               |
| **code-ts**            | Any .ts/.tsx/.js/.jsx changed                                    | Format + lint + type-check + tests + build  |
| **code-swift**         | Any .swift changed                                               | Swift format + iOS build + iOS tests        |
| **code-dotnet**        | Any .cs/.csproj changed                                          | dotnet format + build + test                |
| **deps**               | package.json or package-lock.json changed                        | Syncpack + audit + lockfile verify          |
| **security-sensitive** | Files in auth/, payment/, checkout/, stripe, credential patterns | ALL of code-ts + secret scan + OWASP review |
| **ui-change**          | Files in components/, Views/, or .css alongside .tsx             | code-ts + accessibility check hint          |
| **infra**              | .tf files or infrastructure/ changes                             | Terraform validate + plan                   |
| **workflow**           | .github/workflows/ changes                                       | Workflow syntax validation                  |
| **big-change**         | 20+ files or 500+ lines changed                                  | Run comprehensive (all applicable checks)   |

Multiple categories can overlap. Union all selected checks.

**If `--force` flag is used:** Run ALL checks applicable to the file types
present.

### Phase 1: Format Changed Files (ALWAYS runs)

```bash
# TypeScript/JavaScript
CHANGED_TS=$(git diff --name-only HEAD 2>/dev/null | grep -E '\.(ts|tsx|js|jsx)$' | tr '\n' ' ')
if [ -n "$CHANGED_TS" ]; then
  npx prettier --write $CHANGED_TS
  npx eslint --fix $CHANGED_TS 2>/dev/null || true
fi

# Swift (if applicable)
CHANGED_SWIFT=$(git diff --name-only HEAD 2>/dev/null | grep -E '\.swift$' | tr '\n' ' ')
if [ -n "$CHANGED_SWIFT" ]; then
  swift-format -i $CHANGED_SWIFT 2>/dev/null || echo "swift-format not installed, skipping"
fi

# C# (if applicable)
CHANGED_CS=$(git diff --name-only HEAD 2>/dev/null | grep -E '\.cs$' | tr '\n' ' ')
if [ -n "$CHANGED_CS" ]; then
  dotnet format --include $CHANGED_CS 2>/dev/null || echo "dotnet format skipped"
fi

# JSON/YAML/Markdown
CHANGED_CONFIG=$(git diff --name-only HEAD 2>/dev/null | grep -E '\.(json|md|yml|yaml)$' | tr '\n' ' ')
if [ -n "$CHANGED_CONFIG" ]; then
  npx prettier --write $CHANGED_CONFIG 2>/dev/null || true
fi
```

Re-stage any files that were reformatted.

### Phase 2: Secret Detection (ALWAYS runs - Critical Gate)

```bash
if command -v gitleaks &>/dev/null; then
  gitleaks detect --source . --no-git --redact -v
else
  git diff HEAD | grep -iE "(password|secret|api[_-]?key|private[_-]?key|token|credential|AWS_|STRIPE_SECRET|DATABASE_URL)" && echo "CRITICAL: Possible secret detected!" || echo "No obvious secrets found"
fi
```

**If secrets detected:** STOP IMMEDIATELY. Do not proceed. Report the finding.

### Phase 3: Commit Message Lint (ALWAYS runs)

Check the most recent commit message follows conventional commits:

```bash
LAST_MSG=$(git log -1 --pretty=format:"%s" 2>/dev/null || echo "")
if [ -n "$LAST_MSG" ]; then
  echo "$LAST_MSG" | grep -qE "^(feat|fix|docs|style|refactor|test|chore|perf|ci|build|revert)(\(.+\))?: .+" || echo "WARNING: Commit message does not follow conventional commits format"
fi
```

Report as warning, not blocker.

### Phase 4: Type Check (if code-ts, code-dotnet, deps, security-sensitive, big-change)

```bash
npx turbo run type-check --filter='...[HEAD~1]' --output-logs=errors-only 2>/dev/null || \
  npx turbo run type-check --filter='...[origin/main]' --output-logs=errors-only
```

**If fails:** Report errors and STOP.

### Phase 5: Lint (if code-ts, style-only, deps, security-sensitive, ui-change, big-change)

```bash
npx turbo run lint --filter='...[HEAD~1]' --output-logs=errors-only 2>/dev/null || \
  npx turbo run lint --filter='...[origin/main]' --output-logs=errors-only
```

### Phase 6: Unit Tests (if code-ts, code-swift, code-dotnet, security-sensitive, big-change)

**Skip if `--skip-tests` flag is used.**

```bash
# Node.js tests
npx turbo run test --filter='...[HEAD~1]' --output-logs=errors-only 2>/dev/null || \
  npx turbo run test --filter='...[origin/main]' --output-logs=errors-only

# iOS tests (if Swift files changed and on macOS)
if [ -n "$CHANGED_SWIFT" ] && [[ "$OSTYPE" == "darwin"* ]]; then
  cd apps/your-ios-app && xcodebuild test \
    -project YourApp.xcodeproj \
    -scheme YourApp \
    -destination 'platform=iOS Simulator,name=iPhone 15 Pro' \
    -quiet 2>/dev/null || echo "iOS tests failed or Xcode unavailable"
  cd -
fi

# .NET tests (if C# files changed)
if [ -n "$CHANGED_CS" ]; then
  cd services/backend-service
  dotnet test YourApp.sln --configuration Release --verbosity quiet 2>/dev/null || echo ".NET tests failed or dotnet unavailable"
  cd -
fi
```

**If tests fail:** Report which tests failed. Suggest `/test-fix`. STOP.

### Phase 7: Build Verification (if code-ts, deps, big-change, security-sensitive)

```bash
npx turbo run build --filter='...[HEAD~1]' --output-logs=errors-only 2>/dev/null || \
  npx turbo run build --filter='...[origin/main]' --output-logs=errors-only
```

### Phase 8: Security Review (if security-sensitive)

Perform an AI code review of the diff looking for:

- XSS: Unescaped user input in JSX/HTML (`dangerouslySetInnerHTML`, template
  strings in DOM)
- SQL Injection: String concatenation in database queries
- Command Injection: User input in `exec()`, `spawn()`, shell commands
- Auth bypass: Missing auth checks on routes/endpoints
- Insecure dependencies: Check `package.json` changes against known CVEs

Report findings with severity (Critical/High/Medium/Low). Critical findings STOP
the process.

### Phase 9: Dependency Health (if deps)

```bash
npm run syncpack:check || echo "Version mismatches found"
npm audit --audit-level=high 2>/dev/null || echo "Audit findings present"
```

### Phase 10: Generate Validation Certificate

After ALL selected checks pass, generate a validation certificate:

```
## Precommit Validation Results

**Change Classification:** [list categories detected]
**Checks Executed:** [list what ran]
**Duration:** ~[estimated time]

| Check      | Status          | Details                          |
| ---------- | --------------- | -------------------------------- |
| Format     | [result]        | [N files formatted]              |
| Secrets    | [result]        | [None detected / BLOCKED]        |
| Commit Msg | [result]        | [Conventional / Warning]         |
| Types      | [result/skipped]| [Pass / N errors]                |
| Lint       | [result/skipped]| [Pass / N issues]                |
| Tests      | [result/skipped]| [N passed, N failed]             |
| Build      | [result/skipped]| [Success / Failed]               |
| Security   | [result/skipped]| [Clean / N findings]             |
| Deps       | [result/skipped]| [Aligned / Mismatches]           |

### Validation Certificate
Validated-By: claude-code
Checks-Run: [comma-separated list of phases that ran]
Timestamp: [ISO 8601]
Files-Hash: [first 8 chars of SHA of changed files list]

**READY** - Run `/commit-push-pr` to commit and create PR
**OR**
**BLOCKED** - Fix issues above and re-run `/precommit`
```

The validation certificate (especially the `Checks-Run` and `Files-Hash` fields)
will be embedded in the commit message by `/commit-push-pr` so CI can make trust
decisions.

## Superseded Commands

This command replaces:

- `/precommit-fast` (use `/precommit` for small changes - AI will auto-select
  fast checks)
- `/precommit-balanced` (use `/precommit` - default behavior)
- `/precommit-thorough` (use `/precommit --force` for comprehensive checks)
