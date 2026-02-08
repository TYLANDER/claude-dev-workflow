# Xcode Project Integration & Verification

## Pre-computed Context

```bash
cd apps/your-ios-app && ruby scripts/sync-xcode-project.rb --audit --dry-run 2>&1
```

## Instructions

Comprehensive Xcode project file sync, audit, and build verification.

### Step 1: Audit current project state

```bash
cd apps/your-ios-app && ruby scripts/sync-xcode-project.rb --audit --verbose 2>&1
```

Review the audit report. Note any issues found.

### Step 2: Fix issues (if any found)

If the audit found issues:

```bash
cd apps/your-ios-app && ruby scripts/sync-xcode-project.rb --fix --verbose 2>&1
```

This will:

- Remove orphan file references (files in project but deleted from disk)
- Remove duplicate file references
- Add missing build phase membership (files in project but not compiled/bundled)
- Sync new files from disk to the project

### Step 3: Sync resource files (if needed)

If there are non-Swift resource files (JSON, plist, etc.) to add:

```bash
cd apps/your-ios-app && ruby scripts/sync-xcode-project.rb --resources --verbose 2>&1
```

### Step 4: Verify the build

```bash
cd apps/your-ios-app && xcodebuild -project YourApp.xcodeproj \
  -scheme YourApp \
  -destination 'platform=iOS Simulator,name=iPhone 16 Pro' \
  build 2>&1 | grep -E "BUILD SUCCEEDED|BUILD FAILED|error:|warning:.*file" | head -20
```

### Step 5: Handle build failures

If build fails:

- Check if errors relate to file references (missing files, duplicate symbols)
- Re-run audit to verify fixes: `ruby scripts/sync-xcode-project.rb --audit`
- For compilation errors in newly added files, these may be WIP — remove them
- For "multiple commands produce" errors, check for duplicate references

### Step 6: Report final status

- Number of issues found and fixed
- Files synced/added/removed
- Build status (success/failure)
- Any remaining warnings
