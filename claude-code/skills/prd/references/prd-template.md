# PRD Template for AI-Driven Development

Use this template when generating PRDs. Adapt sections to the feature's
complexity — simple changes don't need every section, but complex features
touching multiple projects need all of them.

---

## PRD: [Feature Name]

**Date**: YYYY-MM-DD  
**Author**: [Name]  
**Status**: Draft | In Review | Approved | In Progress | Complete  
**Target Projects**: [List of monorepo projects affected]

---

### 1. Overview

_One paragraph maximum. What is being built, why it matters, and who benefits._

**Problem**: [What pain point or gap exists today]  
**Solution**: [What we're building to address it]  
**User**: [Primary user/consumer of this feature]

---

### 2. Success Criteria

_Every criterion MUST be machine-verifiable. If you can't write a VERIFY
command, the criterion is too vague._

| ID   | Criterion     | Verification       | Expected Result        |
| ---- | ------------- | ------------------ | ---------------------- |
| SC-1 | [Description] | `[command to run]` | [What pass looks like] |
| SC-2 | [Description] | `[command to run]` | [What pass looks like] |
| SC-3 | [Description] | `[command to run]` | [What pass looks like] |

**Format for each criterion:**

```
GIVEN [precondition or state]
WHEN [action taken]
THEN [observable outcome]
VERIFY: [exact CLI command or test filter]
EXPECTED: [what success output looks like]
```

---

### 3. Blast Radius Analysis

_Map everything this change touches. This is your safety net._

**Directly Modified Projects:**

- [ ] `project-name` — [what changes and why]

**Shared Code Affected:**

- [ ] `shared-library-name` — [what changes]
  - Consumed by: [list all downstream projects]

**Database/Schema Changes:**

- [ ] [Table/collection] — [what changes]
  - Migration required: Yes/No
  - Rollback plan: [describe]

**API Contract Changes:**

- [ ] [Endpoint] — [what changes]
  - Breaking change: Yes/No
  - Versioning strategy: [describe if breaking]

**Configuration Changes:**

- [ ] [Config file] — [what changes]

**Regression Baseline:**

```bash
# Run BEFORE implementation and record results:
[command to run all affected project tests]

# Expected: All tests passing. Record exact count:
# Projects tested: X
# Tests passed: Y
# Tests failed: 0 (must be 0 before starting)
```

---

### 4. Technical Approach

_How the feature will be implemented. Reference existing patterns._

**Architecture Decision:** [Describe the approach — keep it focused on
decisions, not implementation details the agent can figure out]

**Existing Patterns to Follow:**

- [Reference existing file/pattern]: "Follow the same approach as [existing
  feature]"
- [Reference existing test pattern]: "Mirror the test structure in [existing
  test file]"

**File Changes Planned:**

| Action | File Path                  | Description              |
| ------ | -------------------------- | ------------------------ |
| CREATE | `path/to/new/file.cs`      | [What this file does]    |
| MODIFY | `path/to/existing/file.cs` | [What changes and why]   |
| CREATE | `path/to/new/test.cs`      | [Test coverage for what] |

**Dependencies & Prerequisites:**

- [Package/service] — [Why needed, version constraint]
- [Existing feature] — [Must be complete first because...]

---

### 5. Boundaries

_Three-tier permission system for this specific feature._

**✅ Always Do (Agent can proceed autonomously):**

- [Feature-specific always-do items]
- Run `[test command]` after every file change
- Follow naming patterns in `[reference directory]`
- Use existing `[utility/service]` for `[purpose]`

**⚠️ Ask First (Pause and confirm with developer):**

- [Feature-specific ask-first items]
- Any changes to `[shared library/path]`
- Adding new dependencies not listed in this PRD
- Modifying `[sensitive area]`

**🚫 Never Do (Hard stop — do not proceed):**

- [Feature-specific never-do items]
- Modify `[protected files/directories]`
- Change existing public API signatures
- Skip writing tests for new code

---

### 6. Tasks

_Dependency-ordered. Each task is independently verifiable. Complete Task N
before starting Task N+1._

#### Task 1: [Foundation/Setup]

**Description**: [What to do]  
**Files**:

- CREATE: `path/to/file`
- MODIFY: `path/to/file`

**Acceptance Criteria**:

```
GIVEN [precondition]
WHEN [action]
THEN [outcome]
VERIFY: [command]
```

**Depends On**: None (this is a foundation task)  
**Blast Radius**: [Projects affected by this task specifically]

---

#### Task 2: [Core Implementation]

**Description**: [What to do]  
**Files**:

- CREATE: `path/to/file`

**Acceptance Criteria**:

```
GIVEN Task 1 is complete
WHEN [action]
THEN [outcome]
VERIFY: [command]
```

**Depends On**: Task 1  
**Blast Radius**: [Projects affected]

---

#### Task N: [Final Integration/Polish]

...

---

### 7. Testing Strategy

_What tests to write, what tests must not break._

**New Tests Required:**

| Test Type   | Description     | Location       | Verification    |
| ----------- | --------------- | -------------- | --------------- |
| Unit        | [What it tests] | `path/to/test` | `[run command]` |
| Integration | [What it tests] | `path/to/test` | `[run command]` |
| E2E         | [What it tests] | `path/to/test` | `[run command]` |

**Existing Tests That Must Pass (Regression):**

| Project        | Test Command | Baseline Count    |
| -------------- | ------------ | ----------------- |
| `project-name` | `[command]`  | [X tests passing] |

**Edge Cases to Cover:**

1. [Edge case description] — [Expected behavior]
2. [Edge case description] — [Expected behavior]
3. [Edge case description] — [Expected behavior]

---

### 8. Regression Safeguards

_The "do no harm" protocol._

**Pre-Implementation Baseline:**

```bash
# Run and record BEFORE starting any implementation:
[full test command for all affected projects]

# Record:
# Timestamp:
# Total tests:
# Passing:
# Failing:
# Skipped:
```

**Post-Implementation Verification:**

```bash
# Run AFTER all tasks complete:
[same full test command]

# Compare against baseline:
# New tests added: [count]
# Previously passing tests still passing: [must match baseline]
# Previously failing tests: [must not increase]
```

**Rollback Trigger:** If any previously-passing test fails after implementation:

1. STOP implementation immediately
2. Identify which task introduced the regression
3. Revert that task's changes
4. Analyze the failure before proceeding

---

### 9. Open Questions

_Anything unresolved that needs human decision before or during implementation._

- [ ] [Question] — [Context, options being considered]
- [ ] [Question] — [Who needs to decide]

---

### Appendix: Related Resources

- [Link to design/mockup if applicable]
- [Link to API documentation]
- [Link to existing similar feature for reference]
- [Link to relevant CLAUDE.md sections]
