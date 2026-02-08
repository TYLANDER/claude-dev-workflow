# Developer Workflow Guide

> For internal your-project developers | Last Updated: January 2026

A comprehensive guide for contributing code to the your-project platform using
Claude Code and the CI/CD pipeline.

## Table of Contents

1. [Quick Start](#quick-start)
2. [Setting Up Claude Code](#setting-up-claude-code)
3. [Development Loop](#development-loop)
4. [Slash Commands Reference](#slash-commands-reference)
5. [What Happens When You Push](#what-happens-when-you-push)
6. [CI/CD Pipeline Details](#cicd-pipeline-details)
7. [Preview Environments](#preview-environments)
8. [Production Deployment](#production-deployment)
9. [Troubleshooting](#troubleshooting)

---

## Quick Start

The recommended workflow for contributing code:

1. Create a feature branch: `git checkout -b feature/your-feature`
2. **For new features**: Run `/prd` to generate a Product Requirements Document
3. Implement changes (following the PRD tasks if you created one)
4. Run `/commit-push-pr`
5. Wait for CI checks and code review
6. Merge when approved

For trivial changes (typos, config tweaks), skip step 2. For anything that
touches multiple files or projects, the PRD step prevents regressions and keeps
implementation focused.

---

## Setting Up Claude Code

### Prerequisites

- **Claude Code CLI** installed: `npm install -g @anthropic-ai/claude-code`
- **GitHub CLI** authenticated: `gh auth login`
- **Node.js 22+** installed

### Quick Setup (Recommended)

Run the setup script from the repo root:

```bash
.claude/setup-claude-code.sh
```

This configures:

- Global Claude Code settings (if not already present)
- Terminal notifications for task completion
- File permissions for hook scripts

### Manual Setup

If you prefer manual configuration:

1. **Clone the repo** - The `.claude/` directory is included automatically
2. **Create global settings** (optional) at `~/.claude/settings.json`:

```json
{
  "permissions": {
    "allow": ["WebSearch", "WebFetch"],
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
    ]
  }
}
```

3. **Install recommended plugins** (optional):

```bash
claude plugin install typescript-lsp
claude plugin install swift-lsp
claude plugin install context7
```

### Verify Setup

```bash
claude
/quick-check  # Should run lint + type-check
```

### Configuration Philosophy

| Location     | Purpose                                    | Examples                         |
| ------------ | ------------------------------------------ | -------------------------------- |
| `~/.claude/` | **User preferences** - Personal settings   | Notifications, plugins, themes   |
| `.claude/`   | **Project standards** - Team-wide settings | Hooks, commands, agents, context |

Project settings in `.claude/` are the source of truth and should be committed
to the repository. Global settings in `~/.claude/` are for personal preferences.

---

## Development Loop

### With Claude Code (Recommended)

**Starting a new feature:**

```
/prd -> review PRD -> implement tasks -> /quick-check -> iterate -> repeat
```

The `/prd` command explores the codebase, maps blast radius, and generates a PRD
with machine-verifiable acceptance criteria and dependency-ordered tasks. See
the [PRD Skill Guide](../development/tools/prd-skill.md) for details.

**During active development:**

```
Make changes -> /quick-check -> iterate -> repeat
```

The `/quick-check` command runs in ~30 seconds and catches lint, type, and basic
issues early.

**When ready to commit:**

1. Run `/pre-push` for full validation (optional but recommended for larger
   changes)
2. Run `/commit-push-pr` to submit your changes

### Without Claude Code

Standard npm commands work if you prefer manual control:

```bash
# Validate
npm run lint
npm run test
npm run build

# Commit and push
git add .
git commit -m "feat: your descriptive message"
git push -u origin feature/your-feature

# Create PR
gh pr create --title "feat: your feature" --body "Description..."
```

---

## Slash Commands Reference

### Planning Commands

| Command | Purpose                                   | Duration | When to Use                     |
| ------- | ----------------------------------------- | -------- | ------------------------------- |
| `/prd`  | Generate a PRD with blast radius analysis | ~5 min   | Before starting any new feature |

See the [PRD Skill Guide](../development/tools/prd-skill.md) for full
documentation.

### Core Development Commands

| Command           | Purpose                         | Duration | When to Use               |
| ----------------- | ------------------------------- | -------- | ------------------------- |
| `/commit-push-pr` | Complete PR workflow            | ~2 min   | Ready to submit changes   |
| `/pre-push`       | Full validation before pushing  | ~1 min   | Before any git push       |
| `/test-fix`       | Run tests and auto-fix failures | Varies   | When tests break          |
| `/validate`       | Full CI suite locally           | ~5 min   | Before important PRs      |
| `/quick-check`    | Fast smoke test                 | ~30 sec  | During active development |
| `/lint-format`    | Auto-fix formatting             | ~10 sec  | After making changes      |

### iOS-Specific Commands

| Command       | Purpose                           |
| ------------- | --------------------------------- |
| `/ios-build`  | Build the iOS app in Xcode        |
| `/ios-test`   | Run iOS unit tests                |
| `/xcode-sync` | Sync Swift files to Xcode project |

### Deployment Commands

| Command           | Purpose                           |
| ----------------- | --------------------------------- |
| `/deploy-dev`     | Deploy to development environment |
| `/preview-url`    | Get preview environment URLs      |
| `/rollback`       | Rollback a deployment             |
| `/pre-deploy`     | Pre-deployment validation         |
| `/trigger-deploy` | Trigger deployment pipeline       |

### Precommit Validation Commands

| Command               | Purpose                                  |
| --------------------- | ---------------------------------------- |
| `/precommit-fast`     | Quick validation (lint + types only)     |
| `/precommit-balanced` | Standard validation (lint, types, tests) |
| `/precommit-thorough` | Full validation with security scanning   |

### What `/commit-push-pr` Does

The **ONE command** developers need to submit their work. This comprehensive
command runs 11 steps automatically:

| Step | What It Does                                         |
| ---- | ---------------------------------------------------- |
| 1    | **Format** - Runs prettier, eslint, swift-format     |
| 2    | **Validate** - Lint and type-check changed packages  |
| 3    | **Test** - Runs unit tests for changed code          |
| 4    | **Build** - Verifies the build succeeds              |
| 5    | **Security** - Scans for secrets (CRITICAL - blocks) |
| 6    | **Commit** - Creates conventional commit             |
| 7    | **Docs** - Prompts to update documentation           |
| 8    | **Push** - Pushes to remote                          |
| 9    | **PR** - Creates or updates pull request             |
| 10   | **Preview** - Gets Vercel preview URLs               |
| 11   | **Summary** - Reports validation and CI status       |

**Flags:**

| Flag         | Effect                                                         |
| ------------ | -------------------------------------------------------------- |
| `--quick`    | Skip tests and build (Steps 3-4), keep formatting and security |
| `--thorough` | Add OWASP security scan + code quality suggestions             |
| `--no-docs`  | Skip documentation prompt (Step 7)                             |

**Typical usage:**

```bash
# Make your changes, then:
/commit-push-pr

# Quick mode (skip tests/build for trivial changes):
/commit-push-pr --quick

# Thorough mode (add security scan for sensitive changes):
/commit-push-pr --thorough
```

**Error handling:**

- **Validation fails** - Offers auto-fix or manual fix
- **Tests fail** - Stops, suggests `/test-fix`
- **Build fails** - Stops, shows errors
- **Secrets detected** - STOPS immediately, never proceeds
- **Push fails (behind remote)** - Offers to pull/rebase

---

## What Happens When You Push

### Path-Based CI Filtering

The CI pipeline intelligently runs only relevant jobs based on what files
changed:

| Changed Path                  | Jobs That Run                          |
| ----------------------------- | -------------------------------------- |
| `apps/web-app/**`             | lint, test-node, build-node, e2e-tests |
| `apps/your-ios-app/**`        | lint, build-ios                        |
| `apps/admin-app/**`           | lint, test-node, build-node            |
| `services/**`                 | lint, test-node, build-node, docker    |
| `packages/**`                 | lint, test-node, build-node            |
| `services/backend-service/**` | build-dotnet                           |

This means iOS builds won't run if you only changed web code, saving CI time.

### Automated Actions on PR

When you open or update a PR:

1. **CI Checks** - Full validation pipeline runs
2. **AI Code Review** - Claude analyzes changes and posts suggestions
3. **Preview Environments** - Vercel deploys web apps automatically
4. **DORA Metrics** - Lead time tracking starts

---

## CI/CD Pipeline Details

### CI Jobs (~8 minutes total for full run)

| Job             | Duration | Purpose                                                   |
| --------------- | -------- | --------------------------------------------------------- |
| `changes`       | 15s      | Detect which paths changed                                |
| `lint`          | 45s      | ESLint + TypeScript type-check                            |
| `test-node`     | 2m       | Unit + integration tests (with Postgres/Redis containers) |
| `build-node`    | 1.5m     | Turborepo build for all TS/JS packages                    |
| `security`      | 1m       | npm audit + Trivy vulnerability scan                      |
| `e2e-tests`     | 4m       | Playwright browser tests                                  |
| `accessibility` | 2m       | WCAG 2.2 AA compliance checks                             |
| `build-ios`     | 5m       | Xcode build + tests (if iOS changed)                      |
| `build-dotnet`  | 3m       | .NET build + tests (if backend-service changed)           |
| `docker`        | 2m       | Build Docker images (on main/develop only)                |
| `dora-metrics`  | 30s      | Track deployment frequency and lead time                  |

### AI Code Review

Every PR automatically receives an AI-powered code review that includes:

- **Change Summary** - Counts of files modified by type (TypeScript, tests,
  config)
- **Issue Detection** - Potential bugs, missing tests, security concerns
- **Suggestions** - Recommendations for improvements
- **CLAUDE.md Compliance** - Checks adherence to project conventions

### Merge Queue

The repository uses GitHub Merge Queue to prevent merge race conditions. When
you merge:

1. PR enters the merge queue
2. CI runs against the latest main + your changes
3. If passes, merge completes automatically
4. If fails, you're notified to fix issues

---

## Preview Environments

### Web Apps (Vercel)

Every PR automatically gets Vercel preview deployments:

- **web-app** - Customer ordering site preview
- **admin-app** - Staff dashboard preview
- **dashboard-app** - Kitchen display preview

Preview URLs are posted as PR comments by the Vercel bot. They update
automatically on each push.

### Backend Services

For PRs that modify `services/**`:

- Isolated container revision is created (customize for your deployment target)
- Preview URL is posted to the PR
- Services auto-scale to 0 when idle (cost-efficient)
- Automatically cleaned up when PR closes

### Getting Preview URLs

Run `/preview-url` to get the current preview environment URLs for your PR.

---

## Production Deployment

### Staging (develop branch)

Merging to `develop` automatically:

1. Builds and pushes Docker images to the container registry
2. Deploys web apps to the staging environment
3. Deploys services to the staging container platform
4. Runs smoke tests
5. Sends Slack notification

### Production (main branch)

Merging to `main` triggers a **progressive canary rollout**:

```
Stage 1: Canary (10% traffic)
    -> Deploy new revision with 10% traffic weight
    -> Wait 30 seconds for stability
    -> Run health probes

Stage 2: 50/50 Split
    -> Increase traffic to 50%
    -> Monitor error rates via your observability platform
    -> Verify error rate < 2% threshold

Stage 3: Full Rollout (100%)
    -> Route all traffic to new revision
    -> Run smoke tests with exponential backoff

Stage 4: Cleanup
    -> Deactivate old revisions
    -> Create GitHub release with changelog
    -> Send Slack notification
```

### Automatic Rollback

If health checks fail during any canary stage:

- Traffic automatically reverts to the previous stable revision
- Slack notification is sent with failure details
- Failure is logged in GitHub Actions

### Manual Rollback

To manually rollback a deployment:

1. Go to GitHub Actions > deploy-production workflow
2. Find the last successful run
3. Click "Re-run jobs" to redeploy the previous version

Or use the `/rollback` command in Claude Code.

---

## Troubleshooting

### Common CI Failures

| Error                 | Cause                       | Quick Fix                        |
| --------------------- | --------------------------- | -------------------------------- |
| **Lint failed**       | ESLint errors               | Run `/lint-format`               |
| **Type check failed** | TypeScript errors           | Check error messages, fix types  |
| **Tests failed**      | Test or code bugs           | Run `/test-fix` to auto-diagnose |
| **Build failed**      | Import errors, missing deps | Run `npm ci`, check imports      |
| **Secret detected**   | Credentials in code         | Remove secrets, use env vars     |
| **E2E tests failed**  | UI or integration issues    | Check Playwright report artifact |

### CI Failure Auto-Diagnosis

When CI fails on a PR, an automated comment is posted with:

- Which job failed
- Likely causes
- Suggested fix commands to run

### Getting Help

1. **Check CI logs** - Click the failing job to see detailed output
2. **Check artifacts** - Download test reports and screenshots
3. **Run locally** - Use `/test-fix` to reproduce and fix issues
4. **Ask for help** - Post in #dev-help on Slack

### Debugging Specific Issues

**iOS Build Failures:**

```bash
/ios-build  # Rebuild to see errors
# or run Build Doctor skill for auto-diagnosis
```

**Integration Test Failures:**

```bash
# Make sure Docker is running
docker compose -f docker-compose.dev.yml up -d
npm run test:integration
```

**E2E Test Failures:**

```bash
# Run Playwright locally with UI
npx playwright test --ui
```

---

## Hooks and Automation

### Automatic Formatting (PostToolUse Hook)

When Claude Code edits files, automatic formatting runs:

- **Prettier** for TypeScript, JavaScript, JSON, Markdown
- **swift-format** for Swift files
- **dotnet format** for C# files

### Pre-commit Hook (Husky + lint-staged)

On every `git commit`:

- ESLint runs on staged `.ts/.tsx/.js/.jsx` files
- Prettier runs on all staged files
- Commit is blocked if errors are found

Use `git commit --no-verify` to skip (not recommended).

### Pre-push Validation (Optional)

Install the pre-push hook for automatic validation:

```bash
.claude-skills/install-git-hooks.sh
```

This runs `/pre-push` validation before every `git push`.

---

## Related Documentation

- [CI/CD Technical Details](ci-cd.md) - Deep dive into GitHub Actions workflows
- [Deployment Overview](README.md) - Environment information and architecture
- [Production Checklist](production-checklist.md) - Pre-launch verification
  steps
- [Branching Strategy](../development/branching-strategy.md) - Git workflow
  conventions

---

[Back to Deployment Guide](README.md) | [Back to Documentation Hub](../INDEX.md)
