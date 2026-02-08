#!/usr/bin/env python3
"""
Generate unit tests for Swift API services
"""

import re
import argparse
from pathlib import Path
from typing import List, Dict, Optional


class TestGenerator:
    def __init__(self, service_path: str):
        self.service_path = Path(service_path)
        self.service_name = self.service_path.stem
        self.methods = []
        
    def analyze_service(self):
        """Extract methods from service file"""
        with open(self.service_path, 'r') as f:
            content = f.read()
            
        # Find all public methods
        method_pattern = r'func\s+(\w+)\s*\((.*?)\).*?(?:async\s+)?(?:throws\s+)?(?:->\s*(.+?))?\s*\{'
        
        for match in re.finditer(method_pattern, content):
            method_name = match.group(1)
            parameters = match.group(2)
            return_type = match.group(3) or "Void"
            
            # Skip private methods
            if method_name.startswith('_'):
                continue
                
            self.methods.append({
                'name': method_name,
                'parameters': self._parse_parameters(parameters),
                'return_type': return_type.strip(),
                'is_async': 'async' in match.group(0),
                'throws': 'throws' in match.group(0)
            })
            
    def _parse_parameters(self, params_str: str) -> List[Dict]:
        """Parse method parameters"""
        if not params_str.strip():
            return []
            
        parameters = []
        # Simple parameter parsing
        param_parts = params_str.split(',')
        
        for part in param_parts:
            part = part.strip()
            if ':' in part:
                name_part, type_part = part.split(':', 1)
                name = name_part.strip().split()[-1]  # Get last word as name
                param_type = type_part.strip()
                
                parameters.append({
                    'name': name,
                    'type': param_type
                })
                
        return parameters
        
    def generate_tests(self) -> str:
        """Generate test file"""
        test_content = f'''//
//  {self.service_name}Tests.swift
//  Unit tests for {self.service_name}
//

import XCTest
@testable import YourApp

final class {self.service_name}Tests: XCTestCase {{
    
    private var sut: {self.service_name}!
    private var mockNetworkService: MockNetworkService!
    
    override func setUp() {{
        super.setUp()
        mockNetworkService = MockNetworkService()
        sut = {self.service_name}(networkService: mockNetworkService)
    }}
    
    override func tearDown() {{
        sut = nil
        mockNetworkService = nil
        super.tearDown()
    }}
'''
        
        # Generate test methods
        for method in self.methods:
            test_content += self._generate_test_method(method)
            
        test_content += "}\n"
        
        # Add mock network service
        test_content += self._generate_mock_network_service()
        
        return test_content
        
    def _generate_test_method(self, method: Dict) -> str:
        """Generate a test method"""
        test_name = f"test_{method['name']}_success"
        
        test = f"\n    func {test_name}() async throws {{\n"
        test += "        // Given\n"
        
        # Setup mock response
        if method['return_type'] not in ['Void', 'void', '()']:
            test += f"        let expectedResponse = {self._generate_mock_data(method['return_type'])}\n"
            test += f"        mockNetworkService.mockResponse = expectedResponse\n"
            
        # Setup parameters
        for param in method['parameters']:
            test += f"        let {param['name']} = {self._generate_mock_value(param['type'])}\n"
            
        test += "\n        // When\n"
        
        # Call method
        params_str = ", ".join(f"{p['name']}: {p['name']}" for p in method['parameters'])
        
        if method['is_async']:
            if method['return_type'] not in ['Void', 'void', '()']:
                test += f"        let result = try await sut.{method['name']}({params_str})\n"
            else:
                test += f"        try await sut.{method['name']}({params_str})\n"
        else:
            if method['return_type'] not in ['Void', 'void', '()']:
                test += f"        let result = sut.{method['name']}({params_str})\n"
            else:
                test += f"        sut.{method['name']}({params_str})\n"
                
        test += "\n        // Then\n"
        
        if method['return_type'] not in ['Void', 'void', '()']:
            test += "        XCTAssertEqual(result, expectedResponse)\n"
            
        test += "        XCTAssertTrue(mockNetworkService.requestCalled)\n"
        test += "    }\n"
        
        # Generate failure test
        test += self._generate_failure_test(method)
        
        return test
        
    def _generate_failure_test(self, method: Dict) -> str:
        """Generate a failure test method"""
        test_name = f"test_{method['name']}_failure"
        
        test = f"\n    func {test_name}() async {{\n"
        test += "        // Given\n"
        test += "        mockNetworkService.shouldFail = true\n"
        test += "        mockNetworkService.mockError = NetworkError.serverError(500)\n"
        
        # Setup parameters
        for param in method['parameters']:
            test += f"        let {param['name']} = {self._generate_mock_value(param['type'])}\n"
            
        test += "\n        // When/Then\n"
        
        params_str = ", ".join(f"{p['name']}: {p['name']}" for p in method['parameters'])
        
        test += "        do {\n"
        if method['is_async']:
            test += f"            _ = try await sut.{method['name']}({params_str})\n"
        else:
            test += f"            _ = try sut.{method['name']}({params_str})\n"
        test += "            XCTFail(\"Expected error but succeeded\")\n"
        test += "        } catch {\n"
        test += "            XCTAssertTrue(error is NetworkError)\n"
        test += "        }\n"
        test += "    }\n"
        
        return test
        
    def _generate_mock_data(self, type_str: str) -> str:
        """Generate mock data for a type"""
        # Handle array types
        if type_str.startswith('[') and type_str.endswith(']'):
            element_type = type_str[1:-1]
            return f"[{self._generate_mock_data(element_type)}]"
            
        # Handle specific types
        if 'Response' in type_str:
            return f"Mock{type_str}()"
        elif type_str == 'String':
            return '"test"'
        elif type_str == 'Int':
            return '42'
        elif type_str == 'Double':
            return '3.14'
        elif type_str == 'Bool':
            return 'true'
        elif type_str == 'Date':
            return 'Date()'
        else:
            return f"Mock{type_str}()"
            
    def _generate_mock_value(self, type_str: str) -> str:
        """Generate mock value for parameter"""
        if type_str == 'String':
            return '"test-id"'
        elif type_str == 'Int':
            return '1'
        elif type_str == 'Double':
            return '10.0'
        elif type_str == 'Bool':
            return 'true'
        elif 'Request' in type_str:
            return f"Mock{type_str}()"
        else:
            return f'Mock{type_str}()'
            
    def _generate_mock_network_service(self) -> str:
        """Generate mock network service"""
        return '''
// MARK: - Mock Network Service

class MockNetworkService: NetworkService {
    var requestCalled = false
    var lastRequest: NetworkRequest?
    var mockResponse: Any?
    var mockError: Error?
    var shouldFail = false
    
    override func request<T: Decodable>(_ request: NetworkRequest) async throws -> T {
        requestCalled = true
        lastRequest = request
        
        if shouldFail {
            throw mockError ?? NetworkError.unknown
        }
        
        guard let response = mockResponse as? T else {
            throw NetworkError.decodingError
        }
        
        return response
    }
}

// MARK: - Mock Response Types

'''
        
    def generate_mock_responses(self) -> str:
        """Generate mock response structs"""
        mocks = set()
        
        for method in self.methods:
            return_type = method['return_type']
            if 'Response' in return_type and return_type not in ['Void', 'void', '()']:
                # Clean array syntax
                if return_type.startswith('[') and return_type.endswith(']'):
                    return_type = return_type[1:-1]
                mocks.add(return_type)
                
        mock_code = ""
        for mock_type in sorted(mocks):
            mock_code += f"""struct Mock{mock_type}: Codable, Equatable {{
    let id = UUID().uuidString
    let success = true
    let timestamp = Date()
}}

"""
        
        return mock_code


def main():
    parser = argparse.ArgumentParser(description='Generate Swift unit tests')
    parser.add_argument('--service', required=True, help='Path to service file')
    parser.add_argument('--output', help='Output file path')
    
    args = parser.parse_args()
    
    generator = TestGenerator(args.service)
    generator.analyze_service()
    
    test_content = generator.generate_tests()
    test_content += generator.generate_mock_responses()
    
    if args.output:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, 'w') as f:
            f.write(test_content)
        print(f"✅ Generated: {output_path}")
    else:
        print(test_content)


if __name__ == "__main__":
    main()
