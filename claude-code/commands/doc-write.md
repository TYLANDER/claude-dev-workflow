# Write Documentation

Generate and update documentation for code changes.

## Pre-computed Context

```bash
git diff --name-only origin/main...HEAD 2>/dev/null | head -30
echo "---"
git log origin/main..HEAD --oneline 2>/dev/null | head -10
```

## Instructions

1. **Identify what changed** from the context above:
   - New features (need usage docs)
   - API changes (need API docs updates)
   - Configuration changes (need setup docs)
   - Breaking changes (need migration notes)

2. **For TypeScript/JavaScript changes:**
   - Add JSDoc comments to new public functions/classes
   - Update README if new features added
   - Update API docs in `docs/` if endpoints changed

3. **For Swift/iOS changes:**
   - Add DocC comments (`///`) to public interfaces
   - Update app documentation if user-facing changes
   - Document any new accessibility features

4. **For infrastructure changes:**
   - Update deployment docs
   - Document new environment variables
   - Update architecture diagrams if needed

5. **Documentation principles:**
   - Keep docs concise and developer-focused
   - Include code examples where helpful
   - Only document public interfaces
   - Avoid documenting obvious implementation details
   - Update existing docs rather than creating new files

6. **Generate summary:**

```
## Documentation Updates

### Files Updated
- [list files with doc changes]

### New Documentation
- [list any new docs created]

### Suggested Follow-ups
- [any docs that should be written separately]
```
