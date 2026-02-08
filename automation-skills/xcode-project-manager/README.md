# Xcode Project Manager Skill

Automates Xcode project file management without corruption.

## Quick Start

### Add files to project
```bash
python file_adder.py --project YourApp.xcodeproj \
    --files Services/NewService.swift Models/NewModel.swift \
    --target YourApp \
    --group Services
```

### Fix module issues
```bash
./module_fixer.sh YourApp.xcodeproj
```

### Backup management
```bash
# Create backup
python backup_manager.py --project YourApp.xcodeproj --action backup --description "Before API integration"

# List backups
python backup_manager.py --project YourApp.xcodeproj --action list

# Restore backup
python backup_manager.py --project YourApp.xcodeproj --action restore --timestamp 20250119_143022
```

## Features

- **Safe .pbxproj editing** - Never corrupts project files
- **Automatic backups** - Every operation is reversible
- **Module fixing** - Resolves "cannot find type in scope" errors
- **Batch operations** - Add multiple files at once
- **Validation** - Checks project integrity

## Common Issues Fixed

1. **Multiple commands produce** - Removes duplicate references
2. **Cannot find type in scope** - Fixes module imports
3. **Missing target membership** - Adds files to correct targets
4. **Corrupted project** - Restore from automatic backups

## Best Practices

1. Always use this skill instead of manual .pbxproj editing
2. Create descriptive backups before major changes
3. Validate project after modifications
4. Clean derived data after fixing modules
