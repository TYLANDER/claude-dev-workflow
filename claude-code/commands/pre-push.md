# Pre-Push Validation Command

Run this command before pushing code to validate changes locally.

## Instructions

When the user runs this command, perform the following validation steps in order. Stop if any critical step fails.

### Step 1: Identify Changed Files

```bash
# Get files changed compared to origin/main (or origin/develop if on develop)
git diff --name-only origin/main...HEAD 2>/dev/null || git diff --name-only HEAD~5
```

Categorize the changed files:
- **TypeScript/JavaScript**: `*.ts`, `*.tsx`, `*.js`, `*.jsx`
- **Swift**: `*.swift`
- **.NET**: `*.cs`, `*.csproj`
- **Infrastructure**: `*.tf`, `*.yaml`, `*.yml` in infrastructure/
- **Workflows**: `.github/workflows/*.yml`

### Step 2: Secret Detection (Critical)

Run Gitleaks to check for accidentally committed secrets:

```bash
# If gitleaks is installed
gitleaks detect --source . --no-git --redact -v

# Alternative: simple pattern check
git diff --cached --name-only | xargs grep -l -E "(api[_-]?key|secret|password|token)" 2>/dev/null || echo "No obvious secrets found"
```

**If secrets are found**: Stop immediately and report the issue.

### Step 3: Lint Changed Files

For TypeScript/JavaScript changes:
```bash
npx turbo run lint --filter='...[origin/main]'
```

For Swift changes:
```bash
cd apps/your-ios-app && swift-format lint --recursive Sources/ 2>/dev/null || echo "swift-format not installed, skipping"
```

### Step 4: Type Check

For TypeScript packages:
```bash
npx turbo run type-check --filter='...[origin/main]'
```

### Step 5: Run Unit Tests

For changed packages:
```bash
npx turbo run test --filter='...[origin/main]'
```

For iOS (if Swift files changed):
```bash
cd apps/your-ios-app && xcodebuild test \
  -project YourApp.xcodeproj \
  -scheme YourApp \
  -destination 'platform=iOS Simulator,name=iPhone 15 Pro' \
  -quiet 2>/dev/null || echo "iOS tests skipped (Xcode not available or test failure)"
```

### Step 6: Build Verification

Verify the build succeeds:
```bash
npx turbo run build --filter='...[origin/main]'
```

### Step 7: Commit Message Validation

Check that the last commit follows conventional commit format:
```bash
git log -1 --pretty=format:"%s" | grep -E "^(feat|fix|docs|style|refactor|test|chore|perf|ci|build|revert)(\(.+\))?: .+" || echo "Warning: Commit message doesn't follow conventional commits"
```

### Step 8: Generate Summary

Provide a summary:

```
## Pre-Push Validation Summary

### Changed Files
- [list categorized files]

### Validation Results
| Check | Status |
|-------|--------|
| Secret Detection | ✅/❌ |
| Lint | ✅/❌ |
| Type Check | ✅/❌ |
| Unit Tests | ✅/❌ |
| Build | ✅/❌ |
| Commit Message | ✅/⚠️ |

### Ready to Push?
[Yes/No with explanation]

### Suggested Next Steps
[Any recommended actions before pushing]
```

## Quick Mode

For faster validation, run with `--quick`:

1. Secret detection only
2. Lint on staged files only
3. Skip tests and full build

## Integration with Git Hooks

To automatically run before every push, install the git hook:

```bash
.claude-skills/install-git-hooks.sh
```

This will install a pre-push hook that runs validation automatically.

## Troubleshooting

### "origin/main not found"
Use `git fetch origin` to sync remote branches.

### "turbo not found"
Run `npm install` at the project root.

### iOS build fails
Ensure Xcode command line tools are installed: `xcode-select --install`

