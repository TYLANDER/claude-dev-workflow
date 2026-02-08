# UX Test

Test user experience and accessibility for changed UI components.

## Pre-computed Context

```bash
git diff --name-only origin/main...HEAD 2>/dev/null | grep -E '\.(tsx|jsx|swift)$' | head -20
```

## Instructions

1. **Identify UI changes** from the context above

2. **Web testing (if .tsx/.jsx files changed):**

   a. **Accessibility tests:**

   ```bash
   npx playwright test --grep accessibility
   ```

   b. **Manual checks:**
   - Keyboard navigation (Tab, Enter, Escape)
   - Screen reader compatibility (check aria-labels)
   - Color contrast (WCAG AA minimum)
   - Focus indicators visible

   c. **Responsive testing:**
   - Mobile (375px width)
   - Tablet (768px width)
   - Desktop (1280px width)

   d. **Interactive elements:**
   - Buttons have hover/active states
   - Forms show validation feedback
   - Loading states are indicated
   - Error states are clear

3. **iOS testing (if .swift files changed):**

   a. **Run UI tests:**

   ```bash
   cd apps/your-ios-app && xcodebuild test -scheme YourApp -destination 'platform=iOS Simulator,name=iPhone 15 Pro' -only-testing:YourAppUITests
   ```

   b. **Accessibility checks:**
   - VoiceOver labels present
   - Dynamic Type scaling works
   - Reduce Motion respected
   - Sufficient touch targets (44x44 minimum)

   c. **Visual verification:**
   - Light/Dark mode support
   - Safe area handling
   - Landscape orientation (if supported)

4. **Generate UX report:**

```
## UX Test Report

### Components Tested
- [list components]

### Accessibility
| Check | Status |
|-------|--------|
| Keyboard Navigation | PASS/FAIL |
| Screen Reader | PASS/FAIL |
| Color Contrast | PASS/FAIL |
| Focus Indicators | PASS/FAIL |

### Responsive (Web)
| Breakpoint | Status |
|------------|--------|
| Mobile | PASS/FAIL |
| Tablet | PASS/FAIL |
| Desktop | PASS/FAIL |

### iOS Specific
| Check | Status |
|-------|--------|
| VoiceOver | PASS/FAIL |
| Dynamic Type | PASS/FAIL |
| Reduce Motion | PASS/FAIL |

### Issues Found
- [severity] [description]

### Screenshots/Evidence
[Include if possible]
```
