#!/bin/bash
# Pre-deployment verification hook
# Runs automatically before pushing to deploy branches (develop, main)
# Triggered on: PostToolUse for Bash(git push:*)

set -e

# Read JSON from stdin and extract command
TOOL_INPUT=$(cat)
COMMAND=$(echo "$TOOL_INPUT" | jq -r '.tool_input.command // empty')

# Only run for git push commands
if [[ ! "$COMMAND" =~ ^git\ push ]]; then
  exit 0
fi

# Extract the target ref from the push command
TARGET_REF="$COMMAND"

# Check if pushing to deploy branches
if [[ "$TARGET_REF" != *"develop"* ]] && [[ "$TARGET_REF" != *"main"* ]] && [[ "$TARGET_REF" != *"origin develop"* ]] && [[ "$TARGET_REF" != *"origin main"* ]]; then
  # Also check current branch if no explicit target
  CURRENT_BRANCH=$(git rev-parse --abbrev-ref HEAD 2>/dev/null || echo "")
  if [[ "$CURRENT_BRANCH" != "develop" ]] && [[ "$CURRENT_BRANCH" != "main" ]]; then
    exit 0
  fi
fi

echo "🔍 Pre-deployment verification for deploy branch..."
echo ""

# Track failures
FAILED=0

# 0. Vercel configuration validation (monorepo install command check)
echo "⚙️  Validating Vercel configurations..."
VERCEL_CONFIG_ERROR=0

for vercel_json in apps/*/vercel.json; do
  if [ -f "$vercel_json" ]; then
    # Check if installCommand navigates to root
    INSTALL_CMD=$(grep -o '"installCommand"[[:space:]]*:[[:space:]]*"[^"]*"' "$vercel_json" 2>/dev/null | head -1 || echo "")
    if [ -n "$INSTALL_CMD" ]; then
      if [[ ! "$INSTALL_CMD" =~ "cd ../.."|"cd ..\/.." ]]; then
        echo "⚠️  Warning: $vercel_json installCommand may not run from monorepo root"
        echo "   Current: $INSTALL_CMD"
        echo "   Expected: Should contain 'cd ../..'"
        VERCEL_CONFIG_ERROR=1
      fi
    fi
  fi
done

if [ $VERCEL_CONFIG_ERROR -eq 0 ]; then
  echo "✅ Vercel configurations valid"
else
  echo "⚠️  Vercel config warnings detected (non-blocking)"
fi
echo ""

# 1. Type check (fast, catches most issues)
echo "📝 Running type check..."
if ! npx turbo run type-check --filter='...[origin/main]' 2>/dev/null; then
  if ! npx turbo run type-check 2>/dev/null; then
    echo "❌ Type check failed"
    FAILED=1
  fi
fi

if [ $FAILED -eq 0 ]; then
  echo "✅ Type check passed"
fi

# 2. Build verification
echo ""
echo "🔨 Running build verification..."
if ! npx turbo run build --filter='...[origin/main]' 2>/dev/null; then
  if ! npx turbo run build 2>/dev/null; then
    echo "❌ Build failed"
    FAILED=1
  fi
fi

if [ $FAILED -eq 0 ]; then
  echo "✅ Build passed"
fi

# 3. Vercel build simulation (optional, only if vercel CLI is available)
if command -v vercel &> /dev/null; then
  echo ""
  echo "🚀 Running Vercel build simulation..."

  # Check if we're in a Vercel project
  if [ -f "apps/web-app/vercel.json" ]; then
    cd apps/web-app
    if ! npx vercel build --prod 2>&1; then
      echo "⚠️ Vercel build simulation failed (non-blocking)"
    else
      echo "✅ Vercel build simulation passed"

      # Check output sizes
      if [ -d ".vercel/output" ]; then
        OUTPUT_SIZE=$(du -sm .vercel/output 2>/dev/null | cut -f1)
        if [ "$OUTPUT_SIZE" -gt 250 ]; then
          echo "❌ Output size (${OUTPUT_SIZE}MB) exceeds Vercel limit (250MB)"
          FAILED=1
        else
          echo "✅ Output size: ${OUTPUT_SIZE}MB (limit: 250MB)"
        fi
      fi
    fi
    cd - > /dev/null
  fi
fi

echo ""
if [ $FAILED -eq 1 ]; then
  echo "❌ Pre-deployment checks FAILED"
  echo "   Fix the issues above before pushing to deploy branches."
  exit 1
else
  echo "✅ Pre-deployment checks PASSED"
  echo "   Ready to deploy!"
fi

exit 0
