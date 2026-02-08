# Automation Skills

Standalone automation scripts for iOS development, test generation, and
Xcode project management. Place in `.claude-skills/` at your project root.

## Available Skills

### Xcode Project Manager

Safely manage Xcode project files without corruption.

- Parse and modify `.pbxproj` files safely
- Add files with proper target membership
- Fix module import issues
- Automatic backup before modifications

```bash
python xcode-project-manager/backup_manager.py --project YourApp.xcodeproj
```

### Swift API Generator

Generate complete API integration layers from specifications.

- Generate services from OpenAPI specs
- Create Codable models from JSON
- Include error handling and caching
- Generate matching unit tests

```bash
python swift-api-generator/service_generator.py --spec api.yaml --output Services/
```

### iOS Build Doctor

Diagnose and fix iOS build issues automatically.

- Analyze build logs for errors
- Fix "cannot find type in scope" issues
- Clean derived data and caches
- Generate fix scripts

```bash
python ios-build-doctor/build_analyzer.py --log build.log --project YourApp.xcodeproj
```

### Test Suite Generator

Generate comprehensive test suites automatically.

- Generate unit tests from implementations
- Create protocol-based mocks
- Build test data factories
- Generate UI and performance tests

```bash
python test-suite-generator/unit_test_generator.py --class Services/OrderService.swift
```

## Setup

1. Install Python 3.8+ and dependencies:

   ```bash
   pip install -r requirements.txt
   ```

2. For Xcode automation:

   ```bash
   gem install xcodeproj
   ```

3. Run the setup script:

   ```bash
   bash setup.sh
   ```

4. Optionally install git hooks:
   ```bash
   bash install-git-hooks.sh
   ```

## Skill Structure

Each skill follows a consistent layout:

| File               | Purpose                            |
| ------------------ | ---------------------------------- |
| `SKILL.md`         | Capability description for Claude  |
| `README.md`        | Human-readable usage guide         |
| `*.py` / `*.sh`    | Automation scripts                 |
| `templates/`       | Code generation templates (if any) |
| `diagnostics.json` | Error pattern database (if any)    |

## Integration with Claude Code

These skills are designed to be placed in a `.claude-skills/` directory at
your project root. Claude will automatically discover and use them when
relevant tasks arise.

## Best Practices

1. Always back up project files before using modification skills
2. Start with analysis mode before applying automated fixes
3. Test in development before running against production code
4. Version control your skill customizations
