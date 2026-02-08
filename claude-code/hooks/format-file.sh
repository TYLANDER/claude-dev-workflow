#!/bin/bash
# Auto-format files after Claude edits
# Reads file_path from stdin JSON (PostToolUse hook)

set -e

# Read JSON from stdin and extract file_path
file_path=$(jq -r '.tool_input.file_path // empty')

# Exit silently if no file path or file doesn't exist
[ -z "$file_path" ] && exit 0
[ ! -f "$file_path" ] && exit 0

# Format based on file extension
case "$file_path" in
  *.ts|*.tsx|*.js|*.jsx|*.json|*.md)
    npx prettier --write "$file_path" 2>/dev/null || true
    ;;
esac

case "$file_path" in
  *.ts|*.tsx|*.js|*.jsx)
    npx eslint --fix "$file_path" 2>/dev/null || true
    ;;
esac

case "$file_path" in
  *.swift)
    swift-format -i "$file_path" 2>/dev/null || true
    ;;
esac

case "$file_path" in
  *.cs)
    dotnet format --include "$file_path" 2>/dev/null || true
    ;;
esac

exit 0
