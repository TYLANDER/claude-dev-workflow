#!/bin/bash
# Post-push deployment status check
# Monitors Vercel deployment status after pushing to deploy branches
# Triggered on: PostToolUse for Bash(git push:*)

set -e

# Read JSON from stdin and extract command
TOOL_INPUT=$(cat)
COMMAND=$(echo "$TOOL_INPUT" | jq -r '.tool_input.command // empty')

# Only run for git push commands
if [[ ! "$COMMAND" =~ ^git\ push ]]; then
  exit 0
fi

# Check if Vercel CLI is available
if ! command -v vercel &> /dev/null; then
  exit 0
fi

# Get current branch
CURRENT_BRANCH=$(git rev-parse --abbrev-ref HEAD 2>/dev/null || echo "")

# Only monitor for deploy branches
if [[ "$CURRENT_BRANCH" != "develop" ]] && [[ "$CURRENT_BRANCH" != "main" ]]; then
  # Check if pushing to deploy branches
  if [[ "$COMMAND" != *"develop"* ]] && [[ "$COMMAND" != *"main"* ]]; then
    exit 0
  fi
fi

echo ""
echo "📡 Monitoring Vercel deployment status..."
echo ""

# Wait a moment for Vercel to pick up the push
sleep 5

# Check deployment status
MAX_ATTEMPTS=12  # 2 minutes total (10 seconds each)
ATTEMPT=0

while [ $ATTEMPT -lt $MAX_ATTEMPTS ]; do
  # Get the latest deployment status
  STATUS=$(vercel list --scope your-org 2>/dev/null | head -3 | tail -1 || echo "")

  if [[ "$STATUS" == *"Ready"* ]]; then
    echo "✅ Deployment successful!"
    echo ""
    echo "   $(echo "$STATUS" | awk '{print $1}')"
    exit 0
  elif [[ "$STATUS" == *"Error"* ]] || [[ "$STATUS" == *"Failed"* ]]; then
    echo "❌ Deployment failed!"
    echo ""
    echo "   Check Vercel dashboard for details:"
    echo "   https://vercel.com/your-org"
    exit 1
  elif [[ "$STATUS" == *"Building"* ]] || [[ "$STATUS" == *"Queued"* ]]; then
    echo "⏳ Deployment in progress... (attempt $((ATTEMPT + 1))/$MAX_ATTEMPTS)"
  fi

  ATTEMPT=$((ATTEMPT + 1))
  sleep 10
done

echo ""
echo "⏱️  Deployment still in progress after 2 minutes."
echo "   Monitor status at: https://vercel.com/your-org"
echo ""

exit 0
