# Build iOS App

## Pre-computed Context

```bash
cd apps/your-ios-app && ruby scripts/sync-xcode-project.rb --dry-run 2>&1
```

## Instructions

Build the iOS app and report status.

1. **Sync any new files first:**

   ```bash
   cd apps/your-ios-app && ruby scripts/sync-xcode-project.rb --quiet
   ```

2. **Build the app:**

   ```bash
   cd apps/your-ios-app && xcodebuild -project YourApp.xcodeproj -scheme YourApp -destination 'platform=iOS Simulator,name=iPhone 16 Pro' build 2>&1 | tail -50
   ```

3. **Report build status:**
   - If BUILD SUCCEEDED: report success
   - If BUILD FAILED: analyze errors and suggest fixes

4. **For build errors:**
   - Parse the error messages
   - Identify the file and line number
   - Suggest specific fixes or identify if it's a missing dependency
