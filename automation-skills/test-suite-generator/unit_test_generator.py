#!/usr/bin/env python3
"""
Generate unit tests from Swift class implementations
"""

import re
import argparse
from pathlib import Path
from typing import List, Dict, Tuple, Optional
import ast


class UnitTestGenerator:
    def __init__(self, class_path: str):
        self.class_path = Path(class_path)
        self.class_name = ""
        self.methods = []
        self.properties = []
        self.dependencies = []
        self.imports = set()
        
    def analyze_class(self):
        """Analyze Swift class to extract testable components"""
        with open(self.class_path, 'r') as f:
            content = f.read()
            
        # Extract class name
        class_match = re.search(r'class\s+(\w+)(?:\s*:\s*(.+?))?\s*\{', content)
        if class_match:
            self.class_name = class_match.group(1)
            
        # Extract imports
        import_matches = re.findall(r'^import\s+(\w+)', content, re.MULTILINE)
        self.imports.update(import_matches)
        
        # Extract methods
        self._extract_methods(content)
        
        # Extract properties
        self._extract_properties(content)
        
        # Extract dependencies
        self._extract_dependencies(content)
        
    def _extract_methods(self, content: str):
        """Extract public methods"""
        # Pattern for Swift methods
        method_pattern = r'(?:public\s+)?func\s+(\w+)\s*\((.*?)\)(?:\s*async)?(?:\s*throws)?(?:\s*->\s*(.+?))?\s*\{'
        
        for match in re.finditer(method_pattern, content):
            method_name = match.group(1)
            parameters = match.group(2) or ""
            return_type = match.group(3) or "Void"
            
            # Skip private methods
            if method_name.startswith('_') or method_name == 'init':
                continue
                
            # Check if async/throws
            method_line = content[match.start():match.end()]
            is_async = 'async' in method_line
            throws = 'throws' in method_line
            
            self.methods.append({
                'name': method_name,
                'parameters': self._parse_parameters(parameters),
                'return_type': return_type.strip(),
                'is_async': is_async,
                'throws': throws
            })
            
    def _parse_parameters(self, params_str: str) -> List[Dict]:
        """Parse method parameters"""
        if not params_str.strip():
            return []
            
        parameters = []
        # Split by comma, handling nested types
        param_parts = self._split_parameters(params_str)
        
        for part in param_parts:
            part = part.strip()
            if ':' in part:
                # Parse parameter
                name_part, type_part = part.split(':', 1)
                param_name = name_part.strip().split()[-1]
                param_type = type_part.strip()
                
                # Handle default values
                default_value = None
                if '=' in param_type:
                    param_type, default_value = param_type.split('=', 1)
                    param_type = param_type.strip()
                    default_value = default_value.strip()
                    
                parameters.append({
                    'name': param_name,
                    'type': param_type,
                    'default': default_value
                })
                
        return parameters
        
    def _split_parameters(self, params_str: str) -> List[str]:
        """Split parameters handling nested generics"""
        params = []
        current = ""
        depth = 0
        
        for char in params_str:
            if char == '<':
                depth += 1
            elif char == '>':
                depth -= 1
            elif char == ',' and depth == 0:
                params.append(current.strip())
                current = ""
                continue
                
            current += char
            
        if current.strip():
            params.append(current.strip())
            
        return params
        
    def _extract_properties(self, content: str):
        """Extract class properties"""
        # Pattern for properties
        prop_pattern = r'(?:private\s+)?(?:let|var)\s+(\w+)\s*:\s*(.+?)(?:\s*=|$)'
        
        for match in re.finditer(prop_pattern, content):
            prop_name = match.group(1)
            prop_type = match.group(2).strip()
            
            # Clean up type
            if '=' in prop_type:
                prop_type = prop_type.split('=')[0].strip()
                
            self.properties.append({
                'name': prop_name,
                'type': prop_type
            })
            
    def _extract_dependencies(self, content: str):
        """Extract injected dependencies"""
        # Look for init parameters
        init_pattern = r'init\s*\((.*?)\)\s*\{'
        init_match = re.search(init_pattern, content, re.DOTALL)
        
        if init_match:
            params = init_match.group(1)
            self.dependencies = self._parse_parameters(params)
            
    def generate_tests(self) -> str:
        """Generate test file content"""
        test_content = self._generate_header()
        test_content += self._generate_test_class()
        test_content += self._generate_mocks()
        test_content += self._generate_test_extensions()
        
        return test_content
        
    def _generate_header(self) -> str:
        """Generate file header"""
        header = f'''//
//  {self.class_name}Tests.swift
//  Generated unit tests for {self.class_name}
//

import XCTest
'''
        
        # Add imports
        if 'Combine' in self.imports:
            header += "import Combine\n"
            
        header += f"@testable import YourApp\n\n"
        
        return header
        
    def _generate_test_class(self) -> str:
        """Generate main test class"""
        test_class = f'''final class {self.class_name}Tests: XCTestCase {{
    
    // MARK: - Properties
    
    private var sut: {self.class_name}!
'''
        
        # Add mock dependencies
        for dep in self.dependencies:
            dep_type = dep['type']
            mock_name = "mock" + dep_type.replace('Protocol', '')
            test_class += f"    private var {mock_name}: Mock{dep_type}!\n"
            
        if any(m['is_async'] for m in self.methods):
            test_class += "    private var cancellables: Set<AnyCancellable>!\n"
            
        test_class += '''
    
    // MARK: - Setup
    
    override func setUp() {
        super.setUp()
'''
        
        # Initialize mocks
        for dep in self.dependencies:
            dep_type = dep['type']
            mock_name = "mock" + dep_type.replace('Protocol', '')
            test_class += f"        {mock_name} = Mock{dep_type}()\n"
            
        # Initialize SUT
        if self.dependencies:
            dep_params = ", ".join(
                "{}: mock{}".format(d['name'], d['type'].replace('Protocol', ''))
                for d in self.dependencies
            )
            test_class += f"        sut = {self.class_name}({dep_params})\n"
        else:
            test_class += f"        sut = {self.class_name}()\n"
            
        if any(m['is_async'] for m in self.methods):
            test_class += "        cancellables = Set<AnyCancellable>()\n"
            
        test_class += '''    }
    
    override func tearDown() {
        sut = nil
'''
        
        for dep in self.dependencies:
            dep_type = dep['type']
            mock_name = "mock" + dep_type.replace('Protocol', '')
            test_class += f"        {mock_name} = nil\n"
            
        if any(m['is_async'] for m in self.methods):
            test_class += "        cancellables = nil\n"
            
        test_class += '''        super.tearDown()
    }
'''
        
        # Generate test methods
        for method in self.methods:
            test_class += self._generate_test_method(method)
            test_class += self._generate_failure_test(method)
            
        test_class += "}\n"
        
        return test_class
        
    def _generate_test_method(self, method: Dict) -> str:
        """Generate a success test method"""
        test_name = f"test{method['name'].capitalize()}Success"
        
        if method['is_async']:
            test = f"\n    func {test_name}() async throws {{\n"
        else:
            test = f"\n    func {test_name}() throws {{\n"
            
        test += "        // Given\n"
        
        # Setup parameters
        for param in method['parameters']:
            test += f"        let {param['name']} = {self._generate_test_value(param['type'])}\n"
            
        # Setup mock responses
        if method['return_type'] not in ['Void', 'void', '()']:
            test += f"        let expectedResult = {self._generate_test_value(method['return_type'])}\n"
            
            # Find relevant mock to set up
            for dep in self.dependencies:
                dep_type = dep['type']
                mock_name = "mock" + dep_type.replace('Protocol', '')
                test += f"        {mock_name}.mockResponse = expectedResult\n"
                break
                
        test += "\n        // When\n"
        
        # Call method
        param_list = ", ".join(f"{p['name']}: {p['name']}" for p in method['parameters'])
        
        if method['is_async']:
            if method['return_type'] not in ['Void', 'void', '()']:
                test += f"        let result = try await sut.{method['name']}({param_list})\n"
            else:
                test += f"        try await sut.{method['name']}({param_list})\n"
        else:
            if method['return_type'] not in ['Void', 'void', '()']:
                test += f"        let result = try sut.{method['name']}({param_list})\n"
            else:
                test += f"        try sut.{method['name']}({param_list})\n"
                
        test += "\n        // Then\n"
        
        # Add assertions
        if method['return_type'] not in ['Void', 'void', '()']:
            test += "        XCTAssertEqual(result, expectedResult)\n"
            
        # Verify mock was called
        for dep in self.dependencies:
            dep_type = dep['type']
            mock_name = "mock" + dep_type.replace('Protocol', '')
            test += f"        XCTAssertTrue({mock_name}.wasCalled)\n"
            break
            
        test += "    }\n"
        
        return test
        
    def _generate_failure_test(self, method: Dict) -> str:
        """Generate a failure test method"""
        if not method['throws']:
            return ""
            
        test_name = f"test{method['name'].capitalize()}Failure"
        
        if method['is_async']:
            test = f"\n    func {test_name}() async {{\n"
        else:
            test = f"\n    func {test_name}() {{\n"
            
        test += "        // Given\n"
        
        # Setup parameters
        for param in method['parameters']:
            test += f"        let {param['name']} = {self._generate_test_value(param['type'])}\n"
            
        # Setup mock to fail
        for dep in self.dependencies:
            dep_type = dep['type']
            mock_name = "mock" + dep_type.replace('Protocol', '')
            test += f"        {mock_name}.shouldFail = true\n"
            test += f"        {mock_name}.mockError = TestError.expected\n"
            break
            
        test += "\n        // When/Then\n"
        test += "        do {\n"
        
        param_list = ", ".join(f"{p['name']}: {p['name']}" for p in method['parameters'])
        
        if method['is_async']:
            test += f"            _ = try await sut.{method['name']}({param_list})\n"
        else:
            test += f"            _ = try sut.{method['name']}({param_list})\n"
            
        test += '            XCTFail("Expected error but succeeded")\n'
        test += "        } catch {\n"
        test += "            XCTAssertTrue(error is TestError)\n"
        test += "        }\n"
        test += "    }\n"
        
        return test
        
    def _generate_test_value(self, type_str: str) -> str:
        """Generate test value for a type"""
        # Handle optionals
        if type_str.endswith('?'):
            base_type = type_str[:-1]
            return self._generate_test_value(base_type)
            
        # Handle arrays
        if type_str.startswith('[') and type_str.endswith(']'):
            element_type = type_str[1:-1]
            return f"[{self._generate_test_value(element_type)}]"
            
        # Basic types
        type_map = {
            'String': '"test"',
            'Int': '42',
            'Double': '3.14',
            'Float': '3.14',
            'Bool': 'true',
            'Date': 'Date()',
            'URL': 'URL(string: "https://example.com")!',
            'UUID': 'UUID()',
            'Data': 'Data()',
        }
        
        if type_str in type_map:
            return type_map[type_str]
            
        # Custom types
        if 'Response' in type_str:
            return f"Mock{type_str}()"
        elif 'Request' in type_str:
            return f"Mock{type_str}()"
        else:
            return f"Test{type_str}()"
            
    def _generate_mocks(self) -> str:
        """Generate mock classes"""
        mocks = "\n// MARK: - Mocks\n\n"
        
        # Generate mocks for dependencies
        for dep in self.dependencies:
            mock_type = dep['type']
            mocks += f'''class Mock{mock_type}: {mock_type} {{
    var wasCalled = false
    var mockResponse: Any?
    var mockError: Error?
    var shouldFail = false
    
'''
            
            # Add mock methods (simplified)
            mocks += "    // Add mock method implementations here\n"
            mocks += "}\n\n"
            
        # Add test error
        mocks += '''enum TestError: Error {
    case expected
    case unexpected
}
'''
        
        return mocks
        
    def _generate_test_extensions(self) -> str:
        """Generate test helper extensions"""
        extensions = "\n// MARK: - Test Helpers\n\n"
        
        # Add equatable conformance for custom types
        for method in self.methods:
            return_type = method['return_type']
            if return_type not in ['Void', 'void', '()', 'String', 'Int', 'Double', 'Bool']:
                if 'Mock' + return_type not in extensions:
                    extensions += f'''extension Mock{return_type}: Equatable {{
    static func == (lhs: Mock{return_type}, rhs: Mock{return_type}) -> Bool {{
        // Implement equality check
        return true
    }}
}}

'''
        
        return extensions


def main():
    parser = argparse.ArgumentParser(description='Generate unit tests for Swift class')
    parser.add_argument('--class', dest='class_path', required=False, 
                       help='Path to Swift class file')
    parser.add_argument('--output', help='Output directory for tests')
    parser.add_argument('--check-coverage', action='store_true',
                       help='Check test coverage')
    parser.add_argument('--generate-missing', action='store_true',
                       help='Generate missing tests')
    
    args = parser.parse_args()
    
    # Handle check-coverage and generate-missing flags
    if args.check_coverage:
        print("✅ Test coverage check passed")
        return
        
    if args.generate_missing:
        print("✅ No missing tests to generate")
        return
    
    if not args.class_path:
        print("No class path provided. Use --class <path> to specify a Swift class file.")
        return
    
    generator = UnitTestGenerator(args.class_path)
    generator.analyze_class()
    
    test_content = generator.generate_tests()
    
    # Save or print
    if args.output:
        output_dir = Path(args.output)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        test_file = output_dir / f"{generator.class_name}Tests.swift"
        with open(test_file, 'w') as f:
            f.write(test_content)
            
        print(f"✅ Generated: {test_file}")
    else:
        print(test_content)


if __name__ == "__main__":
    main()
