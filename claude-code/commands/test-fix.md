# Run Tests and Fix Failures

## Pre-computed Context
```bash
git diff --name-only origin/main...HEAD 2>/dev/null | head -20
echo "---"
npx turbo run test --filter='...[origin/main]' --dry-run 2>/dev/null | grep -E "(Tasks|packages)" || echo "Will run tests on changed packages"
```

## Instructions

1. Run tests on changed packages:
   ```bash
   npx turbo run test --filter='...[origin/main]'
   ```

2. If all tests pass, report success and exit

3. If tests fail:
   - Analyze the failure output carefully
   - Identify if it's a test bug or implementation bug
   - Fix the failing code or test
   - Re-run the specific failing test to verify the fix

4. Repeat step 3 until all tests pass

5. For iOS tests (if Swift files changed):
   ```bash
   cd apps/your-ios-app && xcodebuild test -scheme YourApp -destination 'platform=iOS Simulator,name=iPhone 15 Pro' -quiet
   ```

6. Report final test status with pass/fail counts
