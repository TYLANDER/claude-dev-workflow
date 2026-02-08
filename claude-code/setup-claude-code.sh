#!/bin/bash
# Setup Claude Code for your-project development
# Run this script after cloning the repo to configure your environment

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

echo "========================================"
echo "  Claude Code Setup for your-project"
echo "========================================"
echo ""

# Check if Claude Code is installed
if ! command -v claude &>/dev/null && ! command -v claude-code &>/dev/null; then
    echo "Claude Code is not installed."
    echo ""
    echo "Install it with:"
    echo "  npm install -g @anthropic-ai/claude-code"
    echo ""
    echo "Then run this script again."
    exit 1
fi

echo "Checking prerequisites..."

# Check Node.js version
if command -v node &>/dev/null; then
    NODE_VERSION=$(node --version | cut -d'v' -f2 | cut -d'.' -f1)
    if [ "$NODE_VERSION" -ge 22 ]; then
        echo "  Node.js v$(node --version | cut -d'v' -f2)"
    else
        echo "  Node.js $(node --version) (recommend v22+)"
    fi
else
    echo "  Node.js not found - please install Node.js 22+"
fi

# Check GitHub CLI
if command -v gh &>/dev/null; then
    if gh auth status &>/dev/null 2>&1; then
        echo "  GitHub CLI authenticated"
    else
        echo "  GitHub CLI installed but not authenticated"
        echo "    Run: gh auth login"
    fi
else
    echo "  GitHub CLI not found - install with: brew install gh"
fi

# Check optional tools
echo ""
echo "Optional tools:"

if command -v swift-format &>/dev/null; then
    echo "  swift-format installed"
else
    echo "  swift-format not found (install for Swift formatting)"
fi

if command -v gitleaks &>/dev/null; then
    echo "  gitleaks installed"
else
    echo "  gitleaks not found (install for better secret scanning)"
fi

if command -v terminal-notifier &>/dev/null; then
    echo "  terminal-notifier installed"
else
    echo "  terminal-notifier not found (install for desktop notifications)"
    echo "    brew install terminal-notifier"
fi

# Create global Claude directory if needed
echo ""
echo "Setting up global Claude Code configuration..."
mkdir -p ~/.claude/hooks

# Check if global settings exist
if [[ ! -f ~/.claude/settings.json ]]; then
    echo "Creating global settings..."
    cat > ~/.claude/settings.json << 'SETTINGS_EOF'
{
  "permissions": {
    "allow": [
      "WebSearch",
      "WebFetch"
    ],
    "deny": []
  },
  "hooks": {
    "Stop": [
      {
        "matcher": "",
        "hooks": [
          {
            "type": "command",
            "command": "terminal-notifier -title 'Claude Code' -message 'Task completed' -sound default -group claude 2>/dev/null || true"
          }
        ]
      }
    ],
    "Notification": [
      {
        "matcher": "",
        "hooks": [
          {
            "type": "command",
            "command": "terminal-notifier -title 'Claude Code' -message 'Needs your input' -sound Basso -group claude 2>/dev/null || true"
          }
        ]
      }
    ]
  }
}
SETTINGS_EOF
    echo "  Created ~/.claude/settings.json"
else
    echo "  Global settings already exist (not modified)"
fi

# Make hook scripts executable
echo ""
echo "Setting file permissions..."
chmod +x "$SCRIPT_DIR/hooks"/*.sh 2>/dev/null || true
chmod +x "$SCRIPT_DIR/setup-claude-code.sh" 2>/dev/null || true
echo "  Hook scripts are executable"

# Show recommended plugins
echo ""
echo "========================================"
echo "  Recommended Plugins"
echo "========================================"
echo ""
echo "Install these for better experience:"
echo ""
echo "  # TypeScript/JavaScript support"
echo "  claude plugin install typescript-lsp"
echo ""
echo "  # Swift/iOS support"
echo "  claude plugin install swift-lsp"
echo ""
echo "  # Documentation lookup"
echo "  claude plugin install context7"
echo ""

# Show quick start
echo "========================================"
echo "  Setup Complete!"
echo "========================================"
echo ""
echo "Quick Start:"
echo ""
echo "  1. cd to project root:"
echo "     cd $PROJECT_ROOT"
echo ""
echo "  2. Start Claude Code:"
echo "     claude"
echo ""
echo "  3. Use the ONE command to submit your work:"
echo "     /commit-push-pr"
echo ""
echo "For more info, see:"
echo "  - .claude/README.md"
echo "  - docs/deployment/developer-workflow.md"
echo ""
