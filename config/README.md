# Configuration Templates

Shared configuration files for code quality, security, and build tooling.
Copy these into your project root and customize as needed.

## Files

### `commitlint.config.js`

Conventional commit enforcement configuration. Works with the
`commitlint.yml` workflow and husky pre-commit hooks.

```bash
cp config/commitlint.config.js ./commitlint.config.js
npm install --save-dev @commitlint/cli @commitlint/config-conventional
```

### `.gitleaks.toml`

Secret detection configuration for gitleaks. Defines rules, allowlists,
and false-positive exclusions. Used by the `security-scan.yml` workflow
and the pre-commit hook in `automation-skills/install-git-hooks.sh`.

```bash
cp config/.gitleaks.toml ./.gitleaks.toml
```

### `.gitignore.example`

Comprehensive `.gitignore` covering Node.js, Swift/Xcode, .NET, Terraform,
environment files, IDE configs, and build artifacts. Suitable for monorepos
with mixed technology stacks.

```bash
cp config/.gitignore.example ./.gitignore
```

### `turbo.json.example`

Turborepo pipeline configuration template. Defines build, test, lint, and
type-check tasks with proper dependency ordering and caching.

```bash
cp config/turbo.json.example ./turbo.json
```

## How to Adopt

1. Copy the files you need to your project root (see commands above).
2. Remove the `.example` suffix where applicable.
3. Review and adjust settings for your project's structure and tooling.
4. Commit the configuration files to your repository.
