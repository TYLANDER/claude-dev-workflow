# PRD Skill (`/prd`)

> **Last Updated:** February 2026

Generate AI-optimized Product Requirements Documents for Claude Code development
tasks. Especially critical for monorepo development where blast radius analysis
and regression prevention are essential.

## What It Does

The `/prd` skill guides Claude Code through a structured process to produce a
PRD that an AI agent (or human developer) can implement reliably with zero
regressions. It:

1. **Gathers context** — Asks clarifying questions about what, why, and who
2. **Explores the codebase** — Reads CLAUDE.md files, finds existing patterns,
   maps dependencies
3. **Establishes a regression baseline** — Runs existing tests before any
   changes
4. **Drafts a PRD** — With machine-verifiable acceptance criteria, blast radius
   analysis, and dependency-ordered tasks
5. **Reviews with you** — Iterates until you approve
6. **Hands off** — Saves the final PRD for implementation

## When to Use It

| Scenario                                     | Use `/prd`? |
| -------------------------------------------- | ----------- |
| New feature touching multiple projects       | Yes         |
| Significant refactor or architectural change | Yes         |
| New API endpoint with tests                  | Yes         |
| Feature with unclear scope or edge cases     | Yes         |
| Bug fix in a single file                     | No          |
| Config change or typo fix                    | No          |
| Adding a single test                         | No          |

**Rule of thumb:** If the change touches more than 2-3 files or could break
something in another project, start with `/prd`.

## How to Use It

### Basic Usage

```
/prd
```

Claude Code will enter plan mode and ask you questions about the feature. Answer
them, review the generated PRD, and iterate until it's right.

### Typical Flow

```
1. /prd
2. Answer context questions (what, why, who, constraints)
3. Claude explores codebase and runs baseline tests
4. Review the generated PRD
5. Request changes or approve
6. PRD saved to docs/prd/FEATURE-NAME.md
7. Implement tasks sequentially, referencing the PRD
```

### Integration with Other Commands

```
/prd                    # Step 1: Plan the feature
# ... implement tasks from PRD ...
/test-fix               # Step 2: Verify tests pass after each task
/quick-check            # Step 3: Fast validation during development
/commit-push-pr         # Step 4: Submit when complete
```

## PRD Structure

Every generated PRD includes these sections:

| Section                   | Purpose                                           |
| ------------------------- | ------------------------------------------------- |
| **Overview**              | One paragraph — what, why, who                    |
| **Success Criteria**      | Machine-verifiable with VERIFY commands           |
| **Blast Radius Analysis** | Projects affected, shared code, downstream risks  |
| **Technical Approach**    | Architecture decisions, file changes, patterns    |
| **Boundaries**            | Always/Ask First/Never permission tiers           |
| **Tasks**                 | Dependency-ordered, each with acceptance criteria |
| **Testing Strategy**      | New tests to write, existing tests that must pass |
| **Regression Safeguards** | Pre/post implementation baselines                 |

## Key Concepts

### Machine-Verifiable Acceptance Criteria

Every criterion in the PRD has a verification command. No vague language.

**Bad:**

- "The page should load quickly"
- "Error handling should be robust"

**Good:**

- `GET /api/orders returns 200 with JSON array in < 500ms`
- `POST /api/orders with missing storeId returns 400 with { error: 'storeId is required' }`

Each criterion follows the pattern:

```
GIVEN [precondition]
WHEN [action]
THEN [expected outcome]
VERIFY: [exact command to run]
```

### Blast Radius Analysis

Before any implementation, the PRD maps:

- **Directly modified projects** — What files change and why
- **Shared code affected** — Which shared libraries are touched and who consumes
  them
- **Database/schema changes** — Migrations, rollback plans
- **API contract changes** — Breaking vs additive
- **Regression baseline** — Test results captured before work begins

### Three-Tier Boundary System

Every PRD defines what the implementing agent can do autonomously:

| Tier          | Meaning                          | Examples                                 |
| ------------- | -------------------------------- | ---------------------------------------- |
| **Always Do** | Agent proceeds autonomously      | Follow existing patterns, run tests      |
| **Ask First** | Pause and confirm with developer | Modify shared libs, add dependencies     |
| **Never Do**  | Hard stop — do not proceed       | Edit CI/CD, delete tests, commit secrets |

## Where PRDs Are Saved

PRDs are saved to `docs/prd/FEATURE-NAME.md` by default. You can specify a
different location when prompted.

## Skill Location

The PRD skill is defined at:

- **Project-level:** `.claude/skills/prd/` (shared with collaborators via git)
- **Global:** `~/.claude/skills/prd/` (available across all projects)

### Reference Files

The skill includes reference documents in `.claude/skills/prd/references/`:

| File                     | Contents                                          |
| ------------------------ | ------------------------------------------------- |
| `prd-template.md`        | Full PRD template with all sections               |
| `acceptance-criteria.md` | Examples of machine-verifiable criteria by domain |
| `monorepo-safety.md`     | Detailed monorepo safety checklists               |
| `testing-patterns.md`    | GIVEN-WHEN-THEN-VERIFY pattern library            |

## How It Connects to CI/CD

The PRD is the **input side** of the development pipeline:

```
/prd (defines what tests must pass)
  -> Implementation (writes code + tests)
    -> /commit-push-pr (submits changes)
      -> CI/CD Pipeline (enforces the same tests)
```

By encoding test expectations directly in the PRD, the agent produces code
already aligned with what CI will check. No surprises at merge time.

## Related Documentation

- [Developer Workflow Guide](../../deployment/developer-workflow.md) — Full
  development workflow with `/prd` integration
- [PRDs](../../PRDs/README.md) — Existing product requirements documents
- [Testing Guide](../testing/README.md) — Testing strategy and patterns
- [Monorepo Guide](../monorepo-guide.md) — Turborepo and shared packages

---

[Back to Development Tools](README.md) |
[Back to Documentation Hub](../../INDEX.md)
