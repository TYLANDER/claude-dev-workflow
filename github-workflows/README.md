# GitHub Workflow Templates

Reusable GitHub Actions workflow files for CI/CD, security, code quality,
and AI-assisted development. Copy individual files into your project's
`.github/workflows/` directory and customize as needed.

## Workflow Files

| File                     | Purpose                                      |
| ------------------------ | -------------------------------------------- |
| `ci.yml`                 | Main CI pipeline: lint, test, build, scan    |
| `quality-gates.yml`      | Integration tests, coverage thresholds       |
| `security-scan.yml`      | CodeQL, Trivy, and gitleaks scanning         |
| `commitlint.yml`         | Conventional commit message enforcement      |
| `ai-review.yml`          | AI-powered code review on pull requests      |
| `ai-test-generation.yml` | AI-generated test suggestions for new code   |
| `todo-issues.yml`        | Auto-create GitHub issues from TODO comments |

## How to Adopt

1. Copy the workflows you want into `.github/workflows/`:
   ```bash
   cp github-workflows/ci.yml .github/workflows/
   cp github-workflows/security-scan.yml .github/workflows/
   ```
2. Review each file and update trigger branches, paths, and job
   configurations to match your project structure.
3. Add the required secrets and variables (see below).
4. Commit and push. Workflows activate on their configured triggers.

## Required Secrets and Variables

Configure these in your repository's Settings > Secrets and Variables:

| Secret / Variable    | Used By                                   | Purpose                |
| -------------------- | ----------------------------------------- | ---------------------- |
| `GITHUB_TOKEN`       | All workflows                             | Provided automatically |
| `ANTHROPIC_API_KEY`  | `ai-review.yml`, `ai-test-generation.yml` | Claude API access      |
| `CODECOV_TOKEN`      | `quality-gates.yml`                       | Coverage reporting     |
| `CONTAINER_REGISTRY` | `ci.yml` (Docker job)                     | Container registry URL |
| `REGISTRY_USERNAME`  | `ci.yml` (Docker job)                     | Registry credentials   |
| `REGISTRY_PASSWORD`  | `ci.yml` (Docker job)                     | Registry credentials   |

Not all secrets are needed -- only configure what the workflows you adopt
require.

## Workflow Details

### `ci.yml`

Comprehensive CI pipeline with change detection, tiered builds (Node.js,
.NET, iOS), Docker image builds, E2E tests, accessibility checks, DORA
metrics, and automated failure diagnosis. Supports Turborepo caching.

### `quality-gates.yml`

Enforces minimum coverage thresholds, runs integration tests with real
databases (PostgreSQL, Redis via containers), and gates merges on quality.

### `security-scan.yml`

Runs CodeQL for static analysis, Trivy for container/filesystem
vulnerabilities, and gitleaks for secret detection. Triggers on push/PR
and weekly schedule.

### `commitlint.yml`

Validates PR commit messages against conventional commit format. Requires
the `commitlint.config.js` from the `config/` directory.

### `ai-review.yml`

Uses Claude to review pull request diffs and post suggestions as comments.
Requires `ANTHROPIC_API_KEY`.

### `ai-test-generation.yml`

Analyzes new or changed code and generates test file suggestions. Posts
results as PR comments. Requires `ANTHROPIC_API_KEY`.

### `todo-issues.yml`

Scans merged code for `TODO` and `FIXME` comments and automatically opens
GitHub issues to track them.

## Customization

- Adjust trigger branches in the `on:` section of each workflow
- Modify test commands to match your project's tooling
- Add or remove jobs based on your stack (e.g., remove iOS jobs if not needed)
- Update Node.js / .NET version matrices as required
- Customize the Docker registry login for your provider (ACR, ECR, GHCR, etc.)
