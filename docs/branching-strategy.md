# Git Branching Strategy

## Branch Structure

### Permanent Branches

#### `main`

- **Purpose**: Production-ready code only
- **Protection**: Never commit directly to main
- **Updates**: Only through pull requests from `develop` or `hotfix/*` branches
- **Deployment**: Automatically deploys to production
- **Tagging**: All releases are tagged here (v1.0.0, v1.1.0, etc.)

#### `develop`

- **Purpose**: Integration branch for features
- **Protection**: Main development branch
- **Updates**: Merge feature branches here
- **Deployment**: Automatically deploys to staging
- **Current Status**: ✅ **You should work from here**

### Temporary Branches

#### `feature/*`

- **Purpose**: New features and enhancements
- **Naming**: `feature/short-description` or `feature/TICKET-123-description`
- **Base**: Created from `develop`
- **Merge to**: `develop`
- **Example**:
  ```bash
  git checkout develop
  git pull origin develop
  git checkout -b feature/add-item-customization
  # ... do work ...
  git push -u origin feature/add-item-customization
  ```

#### `bugfix/*`

- **Purpose**: Bug fixes for issues in develop/staging
- **Naming**: `bugfix/short-description` or `bugfix/TICKET-123-description`
- **Base**: Created from `develop`
- **Merge to**: `develop`
- **Example**:
  ```bash
  git checkout develop
  git pull origin develop
  git checkout -b bugfix/fix-cart-calculation
  ```

#### `hotfix/*`

- **Purpose**: Critical bug fixes for production
- **Naming**: `hotfix/short-description` or `hotfix/TICKET-123-description`
- **Base**: Created from `main`
- **Merge to**: Both `main` AND `develop`
- **Example**:
  ```bash
  git checkout main
  git pull origin main
  git checkout -b hotfix/fix-payment-gateway
  # ... fix the issue ...
  # Merge to main first
  git checkout main
  git merge --no-ff hotfix/fix-payment-gateway
  git tag -a v1.0.1 -m "Hotfix: Payment gateway"
  git push origin main --tags
  # Then merge to develop
  git checkout develop
  git merge --no-ff hotfix/fix-payment-gateway
  git push origin develop
  ```

#### `release/*`

- **Purpose**: Prepare for a production release
- **Naming**: `release/v1.0.0`
- **Base**: Created from `develop`
- **Merge to**: Both `main` AND `develop`
- **Use**: Only for version bumps, documentation, and minor fixes
- **Example**:
  ```bash
  git checkout develop
  git checkout -b release/v1.0.0
  # Update version numbers, CHANGELOG, final testing
  # Merge to main
  git checkout main
  git merge --no-ff release/v1.0.0
  git tag -a v1.0.0 -m "Release version 1.0.0"
  git push origin main --tags
  # Merge back to develop
  git checkout develop
  git merge --no-ff release/v1.0.0
  git push origin develop
  ```

## Workflow Diagram

```
main     ──●────────────────●────────●──────────→ (production)
           │                │        │
           │     hotfix     │        │
           │    ╱           │        │
           │   ●            │        │
           │    ╲           │        │
           │     ╲          │        │
develop    ●──────●────●────●────●───●──────────→ (staging)
                  │    │         │
                  │    │         │
feature/A        ●────●          │
                                 │
feature/B                       ●────●
```

## Current Branch Setup

✅ **Active Branches:**

- `main` - Production branch (protected)
- `develop` - **← YOU ARE HERE** (active development)

## Daily Workflow

### Starting a New Feature

```bash
# Make sure you're on develop and it's up to date
git checkout develop
git pull origin develop

# Create and checkout your feature branch
git checkout -b feature/your-feature-name

# Work on your feature, commit often
git add .
git commit -m "feat: add feature description"

# Push your branch to GitHub
git push -u origin feature/your-feature-name

# When ready, create a Pull Request to develop
```

### Updating Your Branch

```bash
# Regularly sync with develop to avoid conflicts
git checkout develop
git pull origin develop
git checkout feature/your-feature-name
git merge develop

# Or use rebase for cleaner history
git rebase develop
```

### Completing a Feature

```bash
# Push final changes
git push origin feature/your-feature-name

# Create Pull Request on GitHub: feature/your-feature-name → develop
# After code review and approval, merge via GitHub
# Delete the feature branch after merging
```

## Branch Naming Conventions

### Good Examples ✅

- `feature/mobile-push-notifications`
- `feature/PROJ-123-loyalty-program`
- `bugfix/cart-total-calculation`
- `bugfix/PROJ-456-menu-loading`
- `hotfix/payment-processing-error`
- `release/v1.2.0`

### Bad Examples ❌

- `feature/stuff` (too vague)
- `johns-branch` (not descriptive)
- `test` (ambiguous)
- `feature-mobile-app` (use slashes, not hyphens)

## Commit Message Convention

Follow [Conventional Commits](https://www.conventionalcommits.org/):

```
<type>(<scope>): <subject>

<body>

<footer>
```

### Types:

- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code formatting (no code change)
- `refactor`: Code refactoring
- `test`: Adding tests
- `chore`: Maintenance tasks
- `perf`: Performance improvements

### Examples:

```bash
git commit -m "feat(mobile): add push notification support"
git commit -m "fix(api): resolve payment gateway timeout"
git commit -m "docs: update API documentation for order service"
git commit -m "refactor(kds): simplify order display logic"
```

## Pull Request Process

1. **Create PR** from your feature branch to `develop`
2. **Add Description**: What, why, and how
3. **Link Issues**: Reference ticket numbers
4. **Request Review**: Assign 1-2 reviewers
5. **CI/CD Passes**: Ensure all tests pass
6. **Code Review**: Address feedback
7. **Merge**: Use "Squash and merge" for clean history
8. **Delete Branch**: Remove feature branch after merge

## Deployment Flow

```
develop → staging environment (automatic)
   ↓
release/v1.x.x → final testing
   ↓
main → production (automatic)
   ↓
Tagged (v1.x.x)
```

## Quick Reference Commands

```bash
# Check current branch
git branch

# List all branches (local and remote)
git branch -a

# Switch branches
git checkout <branch-name>

# Create and switch to new branch
git checkout -b feature/new-feature

# Update your current branch with latest from develop
git pull origin develop

# Push your branch
git push -u origin <branch-name>

# Delete local branch
git branch -d feature/old-feature

# Delete remote branch
git push origin --delete feature/old-feature

# View branch status
git status
```

## Best Practices

1. **Always work on feature branches** - Never commit directly to `develop` or `main`
2. **Keep branches short-lived** - Merge within 1-2 days
3. **Pull from develop regularly** - Stay in sync to avoid conflicts
4. **Write meaningful commit messages** - Use conventional commits
5. **Small, focused PRs** - Easier to review and merge
6. **Test before pushing** - Ensure your code works
7. **Delete merged branches** - Keep the repository clean

## Current Status

**You are on**: `develop` ✅

**Ready to start development!**

To create your first feature:

```bash
git checkout -b feature/your-first-feature
# ... make changes ...
git add .
git commit -m "feat: add your feature"
git push -u origin feature/your-first-feature
```
