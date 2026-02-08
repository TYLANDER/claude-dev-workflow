# Machine-Verifiable Acceptance Criteria Guide

This reference helps translate business requirements into criteria that AI
coding agents can implement and verify without human judgment.

---

## The Translation Process

Every acceptance criterion goes through three transformations:

```
Business Need → Measurable Outcome → Verification Command
```

### Example Workflow

**Business Need**: "Customers should be able to place orders easily"

**Measurable Outcomes**:

1. Order form submits successfully with valid data
2. Order appears in the store's order queue within 5 seconds
3. Customer receives order confirmation with order number
4. Invalid submissions show specific field-level errors

**Verification Commands**:

```
SC-1: dotnet test --filter "OrderPlacement.HappyPath"
SC-2: dotnet test --filter "OrderPlacement.AppearsInQueue"
SC-3: dotnet test --filter "OrderPlacement.ConfirmationSent"
SC-4: dotnet test --filter "OrderPlacement.ValidationErrors"
```

---

## Criteria by Domain

### API Endpoints

| Business Requirement  | Machine-Verifiable Criterion                                       |
| --------------------- | ------------------------------------------------------------------ |
| "Create a new order"  | POST /api/orders with valid body → 201 + OrderId in response       |
| "List store orders"   | GET /api/orders?storeId=X → 200 + array sorted by createdAt desc   |
| "Order details"       | GET /api/orders/{id} → 200 + full order object OR 404 if not found |
| "Cancel an order"     | DELETE /api/orders/{id} → 204 + status changes to "Cancelled"      |
| "Only store managers" | Request without StoreManager role → 403                            |

### Data Validation

| Business Requirement    | Machine-Verifiable Criterion                                                           |
| ----------------------- | -------------------------------------------------------------------------------------- |
| "Required fields"       | Request missing `storeId` → 400 + `{ errors: [{ field: "storeId", message: "..." }] }` |
| "Valid email format"    | Email "not-an-email" → 400 + validation error on email field                           |
| "Reasonable quantities" | Quantity = 0 or negative → 400; Quantity > 9999 → 400                                  |
| "No duplicate orders"   | Same idempotency key within 5 min → 409 Conflict                                       |

### Database Operations

| Business Requirement    | Machine-Verifiable Criterion                                                |
| ----------------------- | --------------------------------------------------------------------------- |
| "Orders are persisted"  | After POST /api/orders → row exists in Orders table with matching data      |
| "Audit trail"           | Every order mutation creates an OrderAuditLog entry with timestamp + userId |
| "Soft delete"           | DELETE sets IsDeleted=true, does NOT remove row                             |
| "Referential integrity" | Order with invalid storeId → foreign key error caught → 400 response        |

### Performance

| Business Requirement | Machine-Verifiable Criterion                                       |
| -------------------- | ------------------------------------------------------------------ |
| "Fast page load"     | GET /api/orders (default page) completes in < 200ms with 1000 rows |
| "Efficient queries"  | SQL query plan shows index usage, no table scans                   |
| "Pagination works"   | GET /api/orders?page=2&pageSize=20 returns exactly 20 items        |
| "Not too chatty"     | Feature completes with ≤ 3 database round-trips                    |

### Security

| Business Requirement | Machine-Verifiable Criterion                                       |
| -------------------- | ------------------------------------------------------------------ |
| "Authenticated only" | Request without token → 401 Unauthorized                           |
| "Role-based access"  | Driver token on admin endpoint → 403 Forbidden                     |
| "No data leakage"    | Error responses never include stack traces, SQL, or internal paths |
| "Input sanitization" | SQL injection attempt in query param → 400 (not 500)               |
| "Rate limiting"      | 100+ requests in 60s from same IP → 429 Too Many Requests          |

### Frontend/UI

| Business Requirement | Machine-Verifiable Criterion                                     |
| -------------------- | ---------------------------------------------------------------- |
| "Responsive"         | Component renders without overflow at width=375px                |
| "Loading state"      | While API pending, spinner visible + form inputs disabled        |
| "Error display"      | API 400 → red border on invalid fields + error text below each   |
| "Empty state"        | Zero orders → "No orders yet" message + CTA to create            |
| "Accessibility"      | All inputs have associated labels. Button text describes action. |

---

## Quantifying "Quality" Requirements

When the business says "high quality," translate to specific metrics:

### Code Quality

- Zero new `dotnet build` warnings
- All new public methods have XML documentation
- Cyclomatic complexity of new methods ≤ 10
- No methods exceeding 50 lines
- All new code covered by at least one test

### API Quality

- All endpoints return consistent error format
- All date fields use ISO 8601
- All IDs are consistent type (GUID vs int — match existing)
- Response times within SLA (define the number)
- OpenAPI/Swagger spec updated for new endpoints

### Data Quality

- No nullable columns without explicit business justification
- All string columns have max length constraints
- All timestamps stored in UTC
- All monetary values use decimal(18,2) or equivalent

---

## Criteria Ordering in the PRD

Order criteria by implementation dependency:

1. **Foundation criteria** — Database schema, models, validation
2. **Core logic criteria** — Business rules, calculations, workflows
3. **API criteria** — Endpoints, request/response contracts
4. **Integration criteria** — Cross-service communication, events
5. **UI criteria** — Components, user interactions, display logic
6. **Non-functional criteria** — Performance, security, accessibility

This ordering maps directly to task decomposition — the agent implements
foundation first, core logic second, and so on. Each layer depends on the one
before it.
