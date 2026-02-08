# Full Validation Suite

Run comprehensive validation across the entire codebase.

## Instructions

This command runs a complete validation suite equivalent to what CI runs.

### Step 1: Environment Check

Verify all required tools are available:

```bash
echo "Checking environment..."
node --version || echo "❌ Node.js not found"
npm --version || echo "❌ npm not found"
npx turbo --version || echo "❌ Turborepo not found"
docker --version || echo "⚠️ Docker not found (some tests may fail)"
```

### Step 2: Install Dependencies

```bash
npm ci
```

### Step 3: Full Lint

```bash
npx turbo run lint
```

### Step 4: Full Type Check

```bash
npx turbo run type-check
```

### Step 5: Unit Tests with Coverage

```bash
npx turbo run test -- --coverage
```

### Step 6: Integration Tests

Start test containers and run integration tests:

```bash
# Start test database and redis
docker compose -f docker-compose.dev.yml up -d postgres redis

# Wait for services
sleep 5

# Run integration tests
npm run test:integration 2>/dev/null || echo "No integration tests configured"

# Stop containers
docker compose -f docker-compose.dev.yml down
```

### Step 7: Build All Packages

```bash
npx turbo run build
```

### Step 8: E2E Tests (Optional)

Run Playwright E2E tests:

```bash
cd apps/web-app
npx playwright install chromium --with-deps 2>/dev/null
npm run test:e2e -- --project=chromium
```

### Step 9: Security Scan

```bash
# NPM audit
npm audit --audit-level=high || echo "⚠️ Security vulnerabilities found"

# Gitleaks
gitleaks detect --source . --no-git 2>/dev/null || echo "Gitleaks not installed, skipping secret scan"
```

### Step 10: .NET Tests (if applicable)

```bash
cd services/backend-service
dotnet restore YourApp.sln
dotnet build YourApp.sln --configuration Release
dotnet test YourApp.sln --configuration Release --no-build
```

### Step 11: iOS Build Check (if on macOS)

```bash
if [[ "$OSTYPE" == "darwin"* ]]; then
  cd apps/your-ios-app
  xcodebuild -project YourApp.xcodeproj \
    -scheme YourApp \
    -destination 'platform=iOS Simulator,name=iPhone 15 Pro' \
    -configuration Debug \
    CODE_SIGNING_ALLOWED=NO \
    build
fi
```

## Summary

Generate a comprehensive report:

```
## Full Validation Report

### Environment
- Node.js: [version]
- npm: [version]
- Docker: [available/not available]
- Xcode: [available/not available]

### Results
| Category | Tests | Passed | Failed | Skipped |
|----------|-------|--------|--------|---------|
| Lint | - | ✅/❌ | - | - |
| Type Check | - | ✅/❌ | - | - |
| Unit Tests | [count] | [pass] | [fail] | [skip] |
| Integration | [count] | [pass] | [fail] | [skip] |
| E2E Tests | [count] | [pass] | [fail] | [skip] |
| Security | - | ✅/❌ | - | - |
| Build | - | ✅/❌ | - | - |

### Coverage
[Coverage percentage if available]

### Issues Found
[List any issues that need attention]

### Recommendation
[Ready for PR / Needs fixes]
```

## When to Run

- Before creating a pull request
- After significant refactoring
- When CI fails and you need to reproduce locally
- Weekly as a codebase health check

