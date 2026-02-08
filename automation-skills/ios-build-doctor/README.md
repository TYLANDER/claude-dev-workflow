# iOS Build Doctor Skill

Diagnoses and fixes iOS build issues automatically.

## Quick Start

### Analyze build failure
```bash
# Capture build log
xcodebuild -project YourApp.xcodeproj -scheme YourApp build 2>&1 | tee build.log

# Analyze
python build_analyzer.py --log build.log --project YourApp.xcodeproj
```

### Fix scope errors
```bash
python scope_fixer.py --project YourApp.xcodeproj --build-log build.log
```

### Deep clean
```bash
./clean_build.sh YourApp.xcodeproj
```

## Features

- **Build Log Analysis** - Identifies error patterns and suggests fixes
- **Scope Error Fixing** - Resolves "cannot find type in scope" issues
- **Deep Cleaning** - Removes all build artifacts and caches
- **Automated Fixes** - Applies known solutions automatically
- **Diagnostic Reports** - Detailed analysis of build failures

## Common Issues Fixed

### Scope Errors
- Cannot find type 'X' in scope
- Use of unresolved identifier
- Missing imports

### Module Errors
- No such module
- Could not build module
- Module cache corruption

### File Errors
- Build input file cannot be found
- Missing file references
- Incorrect paths

### Build Configuration
- Duplicate outputs
- Framework not found
- Architecture mismatches

## Diagnostic Process

1. **Capture Build Log**
   ```bash
   xcodebuild -project MyApp.xcodeproj build 2>&1 > build.log
   ```

2. **Analyze Errors**
   ```bash
   python build_analyzer.py --log build.log --output report.json
   ```

3. **Apply Fixes**
   ```bash
   python build_analyzer.py --log build.log --fix-script fix.sh
   ./fix.sh MyApp.xcodeproj
   ```

4. **Verify**
   ```bash
   xcodebuild -project MyApp.xcodeproj build
   ```

## Best Practices

1. Always save build logs for analysis
2. Start with analysis before applying fixes
3. Back up project before automated fixes
4. Clean incrementally, not nuclear first
5. Document unusual fixes for team
