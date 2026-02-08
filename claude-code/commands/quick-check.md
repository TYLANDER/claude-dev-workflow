# Quick Check Command

Fast smoke tests for rapid iteration during development.

## Instructions

This command runs minimal validation for fast feedback. Use this during active development when you need quick sanity checks.

### What This Does (Under 30 seconds)

1. **Lint staged files only**
2. **Type check affected packages**
3. **Secret detection on staged files**

### Step 1: Check Staged Files

```bash
git diff --cached --name-only
```

### Step 2: Quick Lint

Only lint staged TypeScript/JavaScript files:

```bash
# Get staged files
STAGED_TS=$(git diff --cached --name-only --diff-filter=d | grep -E '\.(ts|tsx|js|jsx)$' | tr '\n' ' ')

if [ -n "$STAGED_TS" ]; then
  npx eslint $STAGED_TS --fix
fi
```

### Step 3: Type Check Changed Package

Identify which package was changed and type-check only that:

```bash
# Determine affected packages from staged files
CHANGED_APPS=$(git diff --cached --name-only | grep '^apps/' | cut -d'/' -f2 | sort -u)
CHANGED_SERVICES=$(git diff --cached --name-only | grep '^services/' | cut -d'/' -f2 | sort -u)
CHANGED_PACKAGES=$(git diff --cached --name-only | grep '^packages/' | cut -d'/' -f2 | sort -u)

for pkg in $CHANGED_APPS $CHANGED_SERVICES $CHANGED_PACKAGES; do
  echo "Type-checking $pkg..."
  npx turbo run type-check --filter=$pkg 2>/dev/null || true
done
```

### Step 4: Secret Scan

Quick pattern match on staged files:

```bash
git diff --cached | grep -iE "(password|secret|api_key|token|private_key)" && echo "⚠️ Possible secret detected!" || echo "✅ No obvious secrets"
```

## Output

```
## Quick Check Results

Checked [N] files in [X]s

| Check | Result |
|-------|--------|
| Lint | ✅/❌ |
| Types | ✅/❌ |
| Secrets | ✅/⚠️ |

[Ready to commit / Issues found]
```

## When to Use

- After making small changes
- Before `git commit`
- When you need fast feedback
- During TDD red-green-refactor cycles

## For Full Validation

Run `/validate` for comprehensive testing before creating PRs.

