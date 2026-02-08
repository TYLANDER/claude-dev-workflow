# Monorepo Safety Checklist

This reference provides detailed safety protocols for AI-driven development in
monorepos. The core principle: **understand what exists before changing
anything, and verify nothing broke after every change.**

---

## Pre-Implementation Safety Protocol

### 1. Map the Blast Radius

Before writing any code, answer these questions:

**Direct Impact:**

- Which project(s) will have files created or modified?
- What is the primary project for this feature?

**Shared Code Impact:**

- Does this feature touch any shared libraries?
- If yes, list every project that consumes that shared library
- Run: `grep -r "using SharedLibrary" --include="*.cs" -l` or equivalent

**Dependency Chain:**

- What does the target project depend on?
- What depends on the target project?
- For NX: `nx graph --focus=project-name`
- For .NET: Check `.csproj` ProjectReference entries

**Cross-Project Side Effects:**

- Does this change any interfaces, DTOs, or contracts used by other projects?
- Does it modify any database tables accessed by multiple services?
- Does it change any message/event schemas?

### 2. Establish Regression Baseline

**Run ALL tests for affected projects BEFORE writing any code:**

```bash
# .NET monorepo example:
dotnet test path/to/AffectedProject.Tests --verbosity normal

# NX monorepo example:
nx affected --target=test --base=main

# Record the output:
# - Total test count
# - All passing (REQUIRED — do not proceed if tests are failing)
# - Timestamp
```

**If existing tests are already failing:**

- Document which tests are failing and why
- These are KNOWN failures — they must not increase
- Flag to the developer: "Found X pre-existing test failures"

### 3. Identify Existing Patterns

Before implementing, find how similar features were built:

```bash
# Find similar implementations:
grep -r "pattern-keyword" --include="*.cs" -l
find . -name "*SimilarFeature*" -type f

# Read existing tests for patterns:
find . -path "*/Tests/*SimilarFeature*" -name "*.cs"
```

Match the existing patterns for:

- File/folder naming and organization
- Test structure and naming
- Dependency injection registration
- API endpoint patterns
- Error handling approaches

---

## During Implementation

### Change Isolation Rules

1. **One project at a time**: Complete and verify changes in one project before
   moving to the next
2. **Shared code last**: Implement feature-specific code first, then modify
   shared code only if needed
3. **Test after every file**: Run affected tests after each meaningful code
   change, not just at the end

### Shared Library Modification Protocol

When you must modify shared code:

1. **Before modifying**: Run tests for ALL consumers of the shared library
2. **Make the change**: Keep it backward-compatible if possible
3. **After modifying**: Run tests for ALL consumers again
4. **Compare results**: Zero new failures allowed

```bash
# Example: Find all consumers of SharedLibrary
grep -r "SharedLibrary" --include="*.csproj" -l | while read proj; do
  echo "Testing consumer: $proj"
  dotnet test $(dirname "$proj") --verbosity normal
done
```

### Database/Schema Change Protocol

1. **Never modify existing columns** — add new ones
2. **Never delete tables** — deprecate and migrate
3. **Always create reversible migrations**
4. **Test migration up AND down**
5. **Verify no other service queries the affected tables directly**

### API Contract Change Protocol

1. **Additive changes only** — new endpoints, new optional fields
2. **Never remove or rename existing endpoints without versioning**
3. **Never change the type of an existing response field**
4. **If breaking change is unavoidable**: Document it, version the API, provide
   migration path

---

## Post-Implementation Verification

### Regression Check

```bash
# Run the EXACT same test command used for the baseline:
[baseline command here]

# Compare:
# - Previously passing tests: ALL must still pass
# - New tests: Should all pass
# - Test count: Should be >= baseline (new tests added)
```

### Verification Checklist

- [ ] All previously-passing tests still pass
- [ ] New tests written and passing for all new functionality
- [ ] No unintended file modifications (check `git diff --stat`)
- [ ] No new warnings introduced in build output
- [ ] Shared code changes verified against all consumers
- [ ] API contracts unchanged (or versioned if breaking)
- [ ] Database migrations tested up and down
- [ ] No hardcoded values, secrets, or environment-specific config

### Build Verification

```bash
# Build all affected projects:
dotnet build path/to/AffectedProject

# Check for warnings:
dotnet build path/to/AffectedProject --warnaserror
# (or your equivalent strict build command)
```

---

## Emergency Procedures

### Regression Detected

If a previously-passing test fails:

1. **STOP** — Do not continue implementation
2. **Identify** — Which task/change introduced the regression?
3. **Isolate** — Revert the specific change that caused it
4. **Analyze** — Why did this break? Is the approach wrong or is it a fixable
   issue?
5. **Report** — Tell the developer what happened and what you found
6. **Proceed only after** — The regression is understood and a fix plan exists

### Unexpected Scope Expansion

If during implementation you discover the feature requires changes to areas not
covered in the PRD:

1. **STOP** — Do not expand scope autonomously
2. **Document** — What additional changes are needed and why
3. **Update the PRD** — Add the new blast radius
4. **Get approval** — Before touching new areas
5. **Re-baseline** — Run tests on newly-affected projects

### Conflicting Patterns Found

If the codebase has multiple patterns for the same thing:

1. **Document both patterns** with file references
2. **Ask the developer** which pattern to follow
3. **Never mix patterns** within the same feature
4. **Default to the more recent pattern** if you must choose without input

---

## Monorepo-Specific Anti-Patterns

**DON'T:**

- ❌ Run `dotnet test` at the solution root for every change (too slow, too
  broad)
- ❌ Create new shared utilities when equivalent ones exist
- ❌ Copy code between projects instead of using shared libraries properly
- ❌ Add project references without understanding the dependency direction
- ❌ Modify `.sln` or workspace config files without explicit permission
- ❌ Create circular dependencies between projects
- ❌ Skip tests because "it's a small change"

**DO:**

- ✅ Scope test runs to affected projects
- ✅ Discover and reuse existing shared code
- ✅ Follow the established dependency direction
- ✅ Keep new code in the correct project boundary
- ✅ Add tests at the appropriate level (unit in the project, integration in the
  test project)
- ✅ Document any new cross-project dependency in the PRD
