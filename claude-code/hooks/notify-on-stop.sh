#!/bin/bash
# Notify when Claude stops and needs input
# Useful for parallel session workflows

# Only notify if not running in a script/CI environment
[[ -n "$CI" || -n "$GITHUB_ACTIONS" ]] && exit 0

# macOS: Use terminal-notifier if available, fall back to osascript
if [[ "$(uname)" == "Darwin" ]]; then
    if command -v terminal-notifier &>/dev/null; then
        terminal-notifier -title "Claude Code" -message "Needs input" -sound default -group "claude-code"
    else
        osascript -e 'display notification "Claude needs input" with title "Claude Code" sound name "default"' 2>/dev/null || true
    fi
# Linux: Use notify-send if available
elif command -v notify-send &>/dev/null; then
    notify-send "Claude Code" "Needs input" --urgency=normal
fi

exit 0
