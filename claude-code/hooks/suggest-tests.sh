#!/bin/bash
# Suggest tests for newly created service/component files
# Reads file_path from stdin JSON (PostToolUse hook)

set -e

# Read JSON from stdin and extract file_path
file_path=$(jq -r '.tool_input.file_path // empty')

# Exit silently if no file path or file doesn't exist
[ -z "$file_path" ] && exit 0
[ ! -f "$file_path" ] && exit 0

# Only check for specific file patterns that should have tests
case "$file_path" in
  */services/*.ts|*/services/*.tsx|*/components/*.tsx|*/hooks/*.ts|*/utils/*.ts)
    ;;
  *)
    exit 0
    ;;
esac

# Skip if this is already a test file
case "$file_path" in
  *.test.ts|*.test.tsx|*.spec.ts|*.spec.tsx|*/__tests__/*)
    exit 0
    ;;
esac

# Determine the expected test file path
dir=$(dirname "$file_path")
filename=$(basename "$file_path")
name="${filename%.*}"
ext="${filename##*.}"

# Check for existing test file
test_file_1="${dir}/${name}.test.${ext}"
test_file_2="${dir}/__tests__/${name}.test.${ext}"
test_file_3="${dir}/${name}.spec.${ext}"

if [ -f "$test_file_1" ] || [ -f "$test_file_2" ] || [ -f "$test_file_3" ]; then
  exit 0
fi

# If this is a new file (created within last 5 minutes) without tests, suggest creating them
file_mod_time=$(stat -f %m "$file_path" 2>/dev/null || stat -c %Y "$file_path" 2>/dev/null)
current_time=$(date +%s)
age=$((current_time - file_mod_time))

if [ "$age" -lt 300 ]; then
  # Write suggestion to a marker file that Claude can check
  marker_dir="${CLAUDE_PROJECT_DIR:-.}/.claude/test-suggestions"
  mkdir -p "$marker_dir"

  echo "$file_path" >> "$marker_dir/pending.txt"

  # Keep only recent suggestions (last 100)
  if [ -f "$marker_dir/pending.txt" ]; then
    tail -100 "$marker_dir/pending.txt" > "$marker_dir/pending.txt.tmp" && \
      mv "$marker_dir/pending.txt.tmp" "$marker_dir/pending.txt"
  fi
fi

exit 0
