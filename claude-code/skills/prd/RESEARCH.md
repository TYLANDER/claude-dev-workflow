# PRD Skill for Claude Code — Research & Strategy

## Executive Summary

This document synthesizes research from Anthropic's official documentation, Addy
Osmani's spec-writing framework, GitHub's analysis of 2,500+ agent configuration
files, David Haberlah's AI-optimized PRD methodology, and monorepo-specific
patterns from the Nx ecosystem. The goal: a `/prd` skill for Claude Code that
produces PRDs specifically optimized for LLM-driven development in large
monorepos.

---

## Key Insight: PRDs Now Serve Dual Audiences

Traditional PRDs optimized for human comprehension and stakeholder alignment. AI
coding agents require something fundamentally different: **dependency-ordered,
testable phases that spell out foundations before building upon them**.

The METR study (July 2025) found experienced developers were actually _slower_
when using AI tools on their own repositories — attributed to time spent
prompting, reviewing AI-generated code, and cognitive overhead. The solution is
better specifications upfront, not better prompting mid-flight.

As GitHub's engineering team declared: **"The specification becomes the source
of truth and determines what gets built."**

---

## The Six Core Areas (GitHub Study of 2,500+ Agent Files)

The most effective specs consistently cover:

1. **Commands** — Full executable commands with flags (`dotnet test`,
   `nx affected --target=test`, `npm run build`)
2. **Testing** — Framework, file locations, coverage expectations, how to run
3. **Project Structure** — Where source lives, where tests go, where docs belong
4. **Code Style** — One real snippet beats three paragraphs of description
5. **Git Workflow** — Branch naming, commit format, PR requirements
6. **Boundaries** — Three-tier system: ✅ Always do, ⚠️ Ask first, 🚫 Never do

---

## Machine-Verifiable Acceptance Criteria

The critical translation for AI agents:

| Traditional (Human)         | AI-Optimized (Machine-Verifiable)                                                              |
| --------------------------- | ---------------------------------------------------------------------------------------------- |
| "Page loads quickly"        | "Page TTI < 2s on 3G throttle"                                                                 |
| "Intuitive navigation"      | "All primary actions reachable in ≤2 clicks from dashboard"                                    |
| "Handles errors gracefully" | "Returns HTTP 4xx/5xx with `{ error: string, code: string }` body; never exposes stack traces" |
| "Works on mobile"           | "All views render without horizontal scroll at 375px width"                                    |

**Key principle:** If a human QA engineer would need judgment to verify it, the
AI agent will either skip it or implement it inconsistently.

---

## Monorepo Safety — The Critical Differentiator

For large monorepos like your-project-One, the PRD must address:

### Blast Radius Analysis

- Which projects/apps does this feature touch?
- What shared libraries are affected?
- What downstream consumers exist?

### Regression Prevention

- Run affected project tests, not the entire monorepo
- Identify dependency chains before implementation
- Use `nx affected` / equivalent to scope test runs
- Never modify shared utilities without running all consumers' tests

### Three-Tier Boundary System for Monorepos

- ✅ **Always**: Run `dotnet build` and `dotnet test` on affected projects
  before committing
- ✅ **Always**: Follow existing patterns in the target project
- ⚠️ **Ask first**: Modifying shared libraries, changing database schemas,
  adding new NuGet packages
- ⚠️ **Ask first**: Changes touching more than 3 projects
- 🚫 **Never**: Edit CI/CD pipeline files, modify environment configs, change
  authentication middleware
- 🚫 **Never**: Delete or rename existing public APIs without migration plan

### Pre-Implementation Checks (The "Do No Harm" Checklist)

1. List all files that will be created or modified
2. Identify all projects affected by those changes
3. Run existing tests on affected projects BEFORE writing any new code
4. Capture baseline test results
5. After implementation, compare test results — zero regressions allowed

---

## The Spec-Driven Development Workflow

Based on GitHub's Spec Kit and Addy Osmani's framework, the optimal flow is:

### Phase 1: RESEARCH (Plan Mode — No Code)

- Read relevant files, images, URLs
- Explore the codebase for existing patterns
- Map the dependency graph for affected areas
- Identify existing tests and coverage
- **Output**: Understanding of current state

### Phase 2: SPECIFY (What & Why)

- User journeys, not technical specs
- Success criteria in machine-verifiable format
- Business context and constraints
- **Output**: PRD document

### Phase 3: PLAN (How)

- Technical approach, architecture decisions
- File-by-file change plan with blast radius
- Testing strategy (what tests to write, what existing tests must pass)
- **Output**: Implementation plan

### Phase 4: TASKS (Decomposed Work)

- Break into small, testable, independently reviewable chunks
- Each task has acceptance criteria that can be verified by running a command
- Dependency-ordered (foundations first)
- **Output**: Task list with verification commands

### Phase 5: IMPLEMENT (One task at a time)

- Execute tasks sequentially
- Run verification after each task
- Stop and course-correct on any failure
- **Output**: Working code with passing tests

---

## Testing as First-Class PRD Citizen

### The Testing Pyramid in the PRD

Every PRD should explicitly define:

1. **Unit Tests** — What functions/methods need tests? What edge cases?
2. **Integration Tests** — What API contracts must hold? What services interact?
3. **Regression Tests** — What existing tests must continue to pass?
4. **Acceptance Tests** — What user-visible behavior validates the feature?

### Test-First Specification Pattern

```
GIVEN [precondition]
WHEN [action]
THEN [expected outcome]
VERIFY: [command to run]
```

Example:

```
GIVEN a user with role "StoreManager" is authenticated
WHEN they submit a new order via POST /api/orders
THEN the response status is 201
AND the order appears in GET /api/orders?storeId={storeId}
VERIFY: dotnet test --filter "Category=Orders&Type=Integration"
```

### Success Criteria Format

Each criterion should have:

- **Description**: What it means in human terms
- **Verification Command**: The exact command that proves it works
- **Expected Output**: What "pass" looks like
- **Blast Radius Check**: What else to verify didn't break

---

## Progressive Disclosure for the Skill

Following Anthropic's skill design principles:

1. **SKILL.md** (< 500 lines): Core workflow, PRD template structure, key
   instructions
2. **references/prd-template.md**: The full PRD template with all sections
3. **references/monorepo-safety.md**: Detailed monorepo safety checklist
4. **references/testing-patterns.md**: Testing specification patterns and
   examples
5. **references/acceptance-criteria.md**: Machine-verifiable criteria examples
6. **scripts/blast-radius.sh**: Helper script to identify affected projects

---

## How This Connects to CI/CD

This PRD skill is the **input side** of the same pipeline Tyler has been
building on the **output side** with CI/CD:

```
PRD (Input) → Implementation → PR → CI/CD Pipeline (Output)
  ↑ This skill                        ↑ Tyler's existing work
```

The PRD defines what tests need to pass. The CI/CD pipeline enforces that they
do.

By encoding test expectations and blast radius analysis directly in the PRD, the
AI agent produces code that's already aligned with what the pipeline will check.
No surprises at merge time.
