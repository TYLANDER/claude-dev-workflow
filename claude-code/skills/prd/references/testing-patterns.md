# Testing Patterns for AI-Optimized PRDs

This reference provides testing specification patterns that LLM agents can
reliably implement and verify.

---

## The GIVEN-WHEN-THEN-VERIFY Pattern

Every testable requirement in the PRD should follow this structure:

```
GIVEN [a specific precondition or state setup]
WHEN [a specific action is performed]
THEN [a specific, observable, measurable outcome]
VERIFY: [the exact command that proves it]
EXPECTED: [what the passing output looks like]
```

### Why This Pattern Works for LLMs

- **GIVEN** eliminates ambiguity about starting state
- **WHEN** specifies exactly one action (agents struggle with compound actions)
- **THEN** defines success in measurable terms
- **VERIFY** gives the agent a concrete command to run
- **EXPECTED** tells the agent what "green" looks like

---

## Pattern Library by Test Type

### Unit Test Specifications

```
GIVEN the OrderService is instantiated with a mock IOrderRepository
WHEN CreateOrder is called with a valid OrderRequest
THEN the repository's Add method is called exactly once
AND the returned OrderId is a non-empty GUID
VERIFY: dotnet test --filter "FullyQualifiedName~OrderServiceTests.CreateOrder_ValidRequest"
EXPECTED: Test run passed. 1 test(s) passed.
```

```
GIVEN the PriceCalculator receives an order with 3 items
WHEN CalculateTotal is called
THEN the total equals the sum of (item.Price * item.Quantity) for all items
AND tax is applied at the configured rate
VERIFY: dotnet test --filter "FullyQualifiedName~PriceCalculatorTests"
EXPECTED: All tests in PriceCalculatorTests pass.
```

### API/Integration Test Specifications

```
GIVEN the API server is running and authenticated as role "StoreManager"
WHEN POST /api/v1/orders is called with body:
  { "storeId": "store-123", "items": [{ "productId": "prod-1", "quantity": 2 }] }
THEN response status is 201
AND response body contains "orderId" as non-empty string
AND response body contains "createdAt" as valid ISO 8601 datetime
VERIFY: dotnet test --filter "Category=Integration&FullyQualifiedName~OrdersApi.CreateOrder"
EXPECTED: Test passed.
```

```
GIVEN the API server is running and authenticated as role "Driver"
WHEN POST /api/v1/orders is called
THEN response status is 403
AND response body contains { "error": "Insufficient permissions" }
VERIFY: dotnet test --filter "Category=Integration&FullyQualifiedName~OrdersApi.CreateOrder_Unauthorized"
EXPECTED: Test passed.
```

### Validation Test Specifications

```
GIVEN an OrderRequest with storeId = null
WHEN validated by OrderRequestValidator
THEN validation fails with error "storeId is required"
VERIFY: dotnet test --filter "FullyQualifiedName~OrderRequestValidatorTests.StoreId_Null"
EXPECTED: Test passed.
```

```
GIVEN an OrderRequest with items = [] (empty array)
WHEN validated by OrderRequestValidator
THEN validation fails with error "At least one item is required"
VERIFY: dotnet test --filter "FullyQualifiedName~OrderRequestValidatorTests.Items_Empty"
EXPECTED: Test passed.
```

### Error Handling Test Specifications

```
GIVEN the OrderRepository throws a DbException on Add
WHEN OrderService.CreateOrder is called
THEN the service catches the exception
AND returns a Result.Failure with code "DATABASE_ERROR"
AND the exception is logged at Error level
AND no partial data is persisted (transaction rolled back)
VERIFY: dotnet test --filter "FullyQualifiedName~OrderServiceTests.CreateOrder_DbFailure"
EXPECTED: Test passed.
```

### UI/Frontend Test Specifications

```
GIVEN the OrderForm component is rendered
WHEN the user has not entered any data
THEN the "Submit" button is disabled
AND all required fields show no validation errors (pristine state)
VERIFY: npm test -- --testPathPattern="OrderForm" --testNamePattern="initial state"
EXPECTED: Tests passed.
```

```
GIVEN the OrderList component receives 50 orders
WHEN rendered
THEN only 20 orders are visible (pagination active)
AND a "Load More" button is visible
AND the total count displays "Showing 20 of 50"
VERIFY: npm test -- --testPathPattern="OrderList" --testNamePattern="pagination"
EXPECTED: Tests passed.
```

---

## Edge Case Specification Template

For each feature, explicitly call out these categories:

### Boundary Values

- Empty inputs (null, "", [], 0)
- Maximum values (max int, max string length, max items)
- Just above/below limits

### Authentication & Authorization

- Unauthenticated request
- Authenticated but unauthorized (wrong role)
- Expired token
- Valid token, valid role

### Concurrency

- Simultaneous requests to the same resource
- Stale data (another user modified since last read)
- Race conditions in shared state

### Data Integrity

- Duplicate submission
- Partial failure mid-transaction
- Foreign key violations
- Constraint violations

### Network/External Dependencies

- External service timeout
- External service returns error
- External service returns unexpected format

---

## Regression Test Specification

For every PRD, include a regression section:

```
## Regression Tests

The following existing tests MUST continue to pass after implementation.
These were verified passing on [DATE] before work began.

### Baseline (captured pre-implementation)

| Project | Command | Tests | Status |
|---------|---------|-------|--------|
| OrderService.Tests | `dotnet test src/OrderService.Tests` | 47 | ✅ All passing |
| SharedModels.Tests | `dotnet test src/SharedModels.Tests` | 23 | ✅ All passing |
| WebApi.Tests | `dotnet test src/WebApi.Tests` | 89 | ✅ All passing |

### Post-Implementation Verification

| Project | Command | Tests | Status | Delta |
|---------|---------|-------|--------|-------|
| OrderService.Tests | `dotnet test src/OrderService.Tests` | [count] | [status] | [+N new] |
| SharedModels.Tests | `dotnet test src/SharedModels.Tests` | [count] | [status] | [+N new] |
| WebApi.Tests | `dotnet test src/WebApi.Tests` | [count] | [status] | [+N new] |

**Regression rule**: If any baseline test fails, STOP and investigate.
```

---

## Success Criteria Anti-Patterns

These criteria are common in PRDs but **useless for AI agents**:

| ❌ Vague Criterion          | ✅ Machine-Verifiable Replacement                                                                   |
| --------------------------- | --------------------------------------------------------------------------------------------------- |
| "Fast response times"       | "P95 response time < 200ms under 100 concurrent requests"                                           |
| "Handles errors gracefully" | "All 4xx/5xx responses return `{ error: string, code: string }` — no stack traces"                  |
| "Secure authentication"     | "Endpoints without `[AllowAnonymous]` return 401 when called without Bearer token"                  |
| "Good test coverage"        | "All new public methods have at least one unit test. Line coverage for new files > 80%"             |
| "Works on all devices"      | "All pages render without horizontal scroll at 375px, 768px, and 1440px widths"                     |
| "User-friendly interface"   | "All interactive elements have aria-labels. Tab order follows visual flow. No orphaned focus traps" |
| "Scalable architecture"     | "Service handles 1000 req/s with < 1% error rate in load test"                                      |
| "Clean code"                | "Zero new warnings from `dotnet build --warnaserror`. All new code passes configured lint rules"    |
