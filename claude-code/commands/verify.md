# Verify App

Run comprehensive verification suite for the your-project platform.

## Pre-computed Context

```bash
git diff --name-only origin/main...HEAD 2>/dev/null | head -30
echo "---"
git status --short
```

## Instructions

1. **Identify changed areas** from the context above:
   - Web (TypeScript): `*.ts`, `*.tsx`, `*.js`, `*.jsx`
   - iOS (Swift): `*.swift`
   - Backend (.NET): `*.cs`, `*.csproj`
   - Backend (Node): `*.ts` in services/
   - Infrastructure: `*.tf`, `*.yaml`

2. **Security scan:**
   - Check for secrets: `gitleaks detect --source . --no-git --redact` (if
     installed)
   - Review code for OWASP vulnerabilities (XSS, SQL injection, command
     injection)
   - Check for hardcoded credentials or API keys

3. **Run tests by area:**
   - Web/Node: `npx turbo run test --filter='...[origin/main]'`
   - iOS (if Swift files changed):
     ```bash
     cd apps/your-ios-app && xcodebuild test -scheme YourApp -destination 'platform=iOS Simulator,name=iPhone 15 Pro' -quiet
     ```
   - Type check: `npx turbo run type-check`

4. **Build verification:**

   ```bash
   npx turbo run build --filter='...[origin/main]'
   ```

5. **UX verification (if UI changed):**
   - Run Playwright E2E: `npx playwright test`
   - For iOS: Verify in simulator visually

6. **Generate summary report:**

```
## Verification Summary

### Changed Files
- [list by category]

### Results
| Check | Status | Notes |
|-------|--------|-------|
| Security Scan | PASS/FAIL | |
| Lint | PASS/FAIL | |
| Type Check | PASS/FAIL | |
| Unit Tests | PASS/FAIL | X passed, Y failed |
| Build | PASS/FAIL | |
| E2E Tests | PASS/FAIL/SKIPPED | |

### Issues Found
- [list any issues]

### Ready for PR?
[Yes/No with explanation]
```
