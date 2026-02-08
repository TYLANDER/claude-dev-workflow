# Swift API Integration Generator Skill

Generates complete API integration layers from specifications.

## Quick Start

### Generate from OpenAPI spec
```bash
python service_generator.py --spec openapi.yaml --output Services/
```

### Generate models from JSON response
```bash
python model_generator.py --json response.json --name OrderResponse --output Models/API/
```

### Generate unit tests
```bash
python test_generator.py --service Services/OrderService.swift --output Tests/OrderServiceTests.swift
```

## Features

- **Service Generation** - Creates async/await service classes from OpenAPI
- **Model Generation** - Converts JSON to Swift Codable structs
- **Test Generation** - Creates unit tests with mocks
- **Error Handling** - Includes retry logic and proper error types
- **Caching Support** - Adds caching strategies where appropriate
- **Authentication** - Token management and refresh logic

## Generated Code Includes

### Services
- Async/await methods
- Combine publishers
- Error handling
- Retry logic
- Caching
- Mock implementations

### Models
- Codable conformance
- Custom CodingKeys
- Date handling
- Nested types
- Convenience extensions

### Tests
- Success cases
- Failure cases
- Mock services
- Mock responses
- Async test support

## Example Usage

1. **Start with API spec**
   ```yaml
   openapi: 3.0.0
   info:
     title: Orders API
   paths:
     /orders:
       post:
         operationId: createOrder
         requestBody:
           content:
             application/json:
               schema:
                 $ref: '#/components/schemas/CreateOrderRequest'
   ```

2. **Generate service**
   ```bash
   python service_generator.py --spec orders-api.yaml --output Services/
   ```

3. **Generate models from sample response**
   ```bash
   curl https://api.example.com/orders/123 | \
   python model_generator.py --json - --name Order --output Models/
   ```

4. **Generate tests**
   ```bash
   python test_generator.py --service Services/OrderService.swift
   ```

## Best Practices

1. Always generate from actual API responses for accuracy
2. Review generated code for customization needs
3. Add business logic in extensions, not generated files
4. Keep specs up to date with API changes
5. Use mock services for UI development
