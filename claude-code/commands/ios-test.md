# Run iOS Tests

## Pre-computed Context

```bash
cd apps/your-ios-app && ruby scripts/sync-xcode-project.rb --dry-run 2>&1
echo "---"
echo "Test files:"
ls apps/your-ios-app/YourAppTests/*.swift 2>/dev/null | head -10
```

## Instructions

Run iOS unit tests and report results.

1. **Sync any new files first:**

   ```bash
   cd apps/your-ios-app && ruby scripts/sync-xcode-project.rb --quiet
   ```

2. **Run tests:**

   ```bash
   cd apps/your-ios-app && xcodebuild test -project YourApp.xcodeproj -scheme YourApp -destination 'platform=iOS Simulator,name=iPhone 16 Pro' -quiet 2>&1
   ```

3. **Parse test results:**
   - Count passed/failed tests
   - List any failing test names and failure reasons

4. **If tests fail:**
   - Analyze the failure message
   - Identify if it's a test isolation issue, missing mock, or actual bug
   - Suggest specific fixes

5. **Report summary:**
   - Total tests run
   - Pass/fail counts
   - List of failing tests (if any)
