# Test Suite Generator Skill

Automatically generates comprehensive test suites for iOS applications.

## Quick Start

### Generate unit tests from a class
```bash
python unit_test_generator.py --class Services/OrderService.swift --output Tests/
```

### Generate mocks from a protocol
```bash
python mock_generator.py --protocol Protocols/NetworkServiceProtocol.swift --output Mocks/
```

### Generate test data factory
```bash
python test_data_factory.py --model Models/Order.swift --output TestData/
```

## Features

- **Unit Test Generation** - Creates tests from service implementations
- **Mock Generation** - Protocol-based mock objects with full control
- **Test Data Factories** - Consistent test data with builder pattern
- **UI Test Generation** - User flow and screen tests
- **Performance Tests** - Benchmarks with baselines
- **Snapshot Tests** - UI component verification

## Generated Test Structure

### Unit Tests
```swift
class OrderServiceTests: XCTestCase {
    var sut: OrderService!
    var mockNetworkService: MockNetworkService!
    
    func testPlaceOrderSuccess() async throws {
        // Given
        let order = OrderFactory.create()
        mockNetworkService.mockResponse = OrderResponse.mock
        
        // When
        let result = try await sut.placeOrder(order)
        
        // Then
        XCTAssertEqual(result.id, OrderResponse.mock.id)
        XCTAssertTrue(mockNetworkService.placeOrderCalled)
    }
}
```

### Mocks
```swift
class MockOrderService: OrderServiceProtocol {
    var placeOrderCallCount = 0
    var placeOrderReceivedOrder: Order?
    var placeOrderReturnValue = OrderResponse.mock
    
    func placeOrder(_ order: Order) async throws -> OrderResponse {
        placeOrderCallCount += 1
        placeOrderReceivedOrder = order
        
        if shouldThrowError {
            throw errorToThrow
        }
        
        return placeOrderReturnValue
    }
}
```

### Test Data Factories
```swift
class OrderFactory {
    static func create(
        id: String = UUID().uuidString,
        items: [OrderItem] = []
    ) -> Order {
        return Order(id: id, items: items)
    }
    
    static func createBatch(_ count: Int) -> [Order] {
        return (0..<count).map { index in
            create(id: "order_\(index)")
        }
    }
}
```

## Test Types

### Unit Tests
- Service methods
- Model validation
- Business logic
- Error handling

### Integration Tests
- API communication
- Database operations
- Service interactions

### UI Tests
- User flows
- Screen navigation
- Form validation
- Accessibility

### Performance Tests
- Method execution time
- Memory usage
- UI responsiveness

## Best Practices

1. **Descriptive Names** - Test methods should describe what they test
2. **AAA Pattern** - Arrange, Act, Assert structure
3. **Independent Tests** - No test should depend on another
4. **Mock Dependencies** - Isolate units under test
5. **Use Factories** - Consistent, maintainable test data
6. **Test Edge Cases** - Not just happy paths
