# Claude Code Configuration

Drop-in `.claude/` directory contents for any project using Claude Code. Copy
this entire directory as `.claude/` into your project root.

## Quick Setup

```bash
# Copy into your project
cp -R claude-code/ your-project/.claude/

# Create your project context file
cp your-project/.claude/CLAUDE.md.example your-project/.claude/CLAUDE.md

# Make hooks executable
chmod +x your-project/.claude/hooks/*.sh

# Run the onboarding script (optional)
bash your-project/.claude/setup-claude-code.sh
```

## Contents

### `CLAUDE.md.example`

Template for the project context file that Claude reads on every session. Copy
to `CLAUDE.md` and customize with your project's architecture, commands,
conventions, and verification steps. This is the single most impactful file
for Claude Code quality.

### `settings.json`

Permission configuration controlling which tools Claude can use without
prompting. The included config allows common safe operations (git, npm, file
operations) while requiring approval for destructive actions.

Customize the `permissions.allow` array to add tools your team uses regularly.

### `setup-claude-code.sh`

Onboarding script that sets up a developer's environment for Claude Code.
Run once when joining a project.

### `commands/`

Slash commands invoked with `/command-name` in Claude Code. Each `.md` file
defines a command with instructions for Claude to follow.

| Command          | Purpose                              |
| ---------------- | ------------------------------------ |
| `commit-push-pr` | Stage, commit, push, and create a PR |
| `precommit`      | Smart pre-commit validation          |
| `pre-push`       | Pre-push validation checks           |
| `quick-check`    | Fast smoke tests for rapid iteration |
| `test-fix`       | Run tests and auto-fix failures      |
| `lint-format`    | Lint and format changed files        |
| `validate`       | Full validation suite                |
| `verify`         | Comprehensive verification           |
| `deploy-dev`     | Build and deploy to dev              |
| `rollback`       | Rollback a deployment                |
| `doc-write`      | Generate documentation               |
| `ux-test`        | Test UX and accessibility            |
| `ios-build`      | Build iOS app                        |
| `ios-test`       | Run iOS tests                        |
| `xcode-sync`     | Sync Xcode project files             |

### `hooks/`

PostToolUse hooks that run automatically after Claude uses specific tools.
Configure which hooks run in `settings.json` under the `hooks` key.

| Hook                  | Trigger    | Purpose                             |
| --------------------- | ---------- | ----------------------------------- |
| `format-file.sh`      | Edit/Write | Auto-format edited files            |
| `suggest-tests.sh`    | Edit/Write | Suggest tests for new files         |
| `notify-on-stop.sh`   | Stop       | Desktop notification on stop        |
| `pre-deploy-check.sh` | git push   | Quality gate before deploy branches |
| `check-deployment.sh` | git push   | Monitor deployment status           |

### `skills/`

Multi-file skills providing complex capabilities:

- **`prd/`** — Product Requirements Document generator. Invoke with `/prd`.
  Explores the codebase, maps blast radius, and generates PRDs with
  machine-verifiable acceptance criteria.
