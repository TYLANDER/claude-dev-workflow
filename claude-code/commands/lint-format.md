# Lint and Format Changed Files

## Pre-computed Context
```bash
echo "Changed TypeScript/JavaScript files:"
git diff --name-only --diff-filter=d HEAD | grep -E '\.(ts|tsx|js|jsx)$' | head -20
echo "---"
echo "Changed Swift files:"
git diff --name-only --diff-filter=d HEAD | grep -E '\.swift$' | head -10
echo "---"
echo "Changed .NET files:"
git diff --name-only --diff-filter=d HEAD | grep -E '\.cs$' | head -10
```

## Instructions

1. **TypeScript/JavaScript files:**
   ```bash
   # Format with Prettier
   npx prettier --write [list of TS/JS files]

   # Fix ESLint issues
   npx eslint --fix [list of TS/JS files]
   ```

2. **Swift files (if any):**
   ```bash
   swift-format -i [list of Swift files]
   ```

3. **C# files (if any):**
   ```bash
   dotnet format --include [list of .cs files]
   ```

4. **Stage formatted files:**
   ```bash
   git add [formatted files]
   ```

5. **Report what was formatted:**
   - List files that were modified by formatters
   - Note any lint errors that couldn't be auto-fixed
