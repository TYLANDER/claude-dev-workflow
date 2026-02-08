#!/usr/bin/env python3
"""
Generate mock implementations from Swift protocols
"""

import re
import argparse
from pathlib import Path
from typing import List, Dict, Optional


class MockGenerator:
    def __init__(self, protocol_path: str):
        self.protocol_path = Path(protocol_path)
        self.protocol_name = ""
        self.methods = []
        self.properties = []
        self.associated_types = []
        
    def analyze_protocol(self):
        """Analyze Swift protocol to extract requirements"""
        with open(self.protocol_path, 'r') as f:
            content = f.read()
            
        # Extract protocol name
        protocol_match = re.search(r'protocol\s+(\w+)(?:\s*:\s*(.+?))?\s*\{', content)
        if protocol_match:
            self.protocol_name = protocol_match.group(1)
            
        # Extract the protocol body
        protocol_body = self._extract_protocol_body(content)
        
        if protocol_body:
            # Extract methods
            self._extract_methods(protocol_body)
            
            # Extract properties
            self._extract_properties(protocol_body)
            
            # Extract associated types
            self._extract_associated_types(protocol_body)
            
    def _extract_protocol_body(self, content: str) -> str:
        """Extract protocol body content"""
        # Find protocol definition
        start_match = re.search(r'protocol\s+\w+.*?\{', content)
        if not start_match:
            return ""
            
        start = start_match.end()
        
        # Find matching closing brace
        brace_count = 1
        pos = start
        
        while pos < len(content) and brace_count > 0:
            if content[pos] == '{':
                brace_count += 1
            elif content[pos] == '}':
                brace_count -= 1
            pos += 1
            
        return content[start:pos-1]
        
    def _extract_methods(self, protocol_body: str):
        """Extract protocol methods"""
        # Pattern for protocol methods
        method_pattern = r'func\s+(\w+)\s*\((.*?)\)(?:\s*async)?(?:\s*throws)?(?:\s*->\s*(.+?))?(?:\s|$)'
        
        for match in re.finditer(method_pattern, protocol_body):
            method_name = match.group(1)
            parameters = match.group(2) or ""
            return_type = match.group(3) or "Void"
            
            # Check modifiers
            method_line = protocol_body[match.start():match.end()]
            is_async = 'async' in method_line
            throws = 'throws' in method_line
            
            self.methods.append({
                'name': method_name,
                'parameters': self._parse_parameters(parameters),
                'return_type': return_type.strip(),
                'is_async': is_async,
                'throws': throws
            })
            
    def _extract_properties(self, protocol_body: str):
        """Extract protocol properties"""
        # Pattern for properties
        prop_pattern = r'var\s+(\w+)\s*:\s*(.+?)\s*\{\s*(\w+(?:\s+\w+)*)\s*\}'
        
        for match in re.finditer(prop_pattern, protocol_body):
            prop_name = match.group(1)
            prop_type = match.group(2).strip()
            accessors = match.group(3)
            
            is_get = 'get' in accessors
            is_set = 'set' in accessors
            
            self.properties.append({
                'name': prop_name,
                'type': prop_type,
                'get': is_get,
                'set': is_set
            })
            
    def _extract_associated_types(self, protocol_body: str):
        """Extract associated types"""
        assoc_pattern = r'associatedtype\s+(\w+)(?:\s*:\s*(.+?))?(?:\s|$)'
        
        for match in re.finditer(assoc_pattern, protocol_body):
            type_name = match.group(1)
            constraint = match.group(2) or ""
            
            self.associated_types.append({
                'name': type_name,
                'constraint': constraint.strip()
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
                # Handle parameter labels
                parts = part.split(':', 1)
                name_part = parts[0].strip()
                type_part = parts[1].strip()
                
                # Extract external and internal names
                name_words = name_part.split()
                if len(name_words) == 2:
                    external_name = name_words[0]
                    internal_name = name_words[1]
                elif len(name_words) == 1:
                    external_name = "_" if name_words[0] == "_" else name_words[0]
                    internal_name = name_words[0]
                else:
                    external_name = "_"
                    internal_name = "param"
                    
                parameters.append({
                    'external_name': external_name,
                    'internal_name': internal_name,
                    'type': type_part
                })
                
        return parameters
        
    def _split_parameters(self, params_str: str) -> List[str]:
        """Split parameters handling nested generics"""
        params = []
        current = ""
        depth = 0
        
        for char in params_str:
            if char == '<' or char == '(':
                depth += 1
            elif char == '>' or char == ')':
                depth -= 1
            elif char == ',' and depth == 0:
                params.append(current.strip())
                current = ""
                continue
                
            current += char
            
        if current.strip():
            params.append(current.strip())
            
        return params
        
    def generate_mock(self) -> str:
        """Generate mock implementation"""
        mock = self._generate_header()
        mock += self._generate_mock_class()
        mock += self._generate_convenience_extensions()
        
        return mock
        
    def _generate_header(self) -> str:
        """Generate file header"""
        return f'''//
//  Mock{self.protocol_name}.swift
//  Generated mock for {self.protocol_name}
//

import Foundation
@testable import YourApp

'''
        
    def _generate_mock_class(self) -> str:
        """Generate the mock class"""
        mock = f"class Mock{self.protocol_name}: {self.protocol_name} {{\n"
        
        # Add associated type implementations
        for assoc_type in self.associated_types:
            mock += f"    typealias {assoc_type['name']} = Any\n"
            
        mock += "\n    // MARK: - Mock Control Properties\n\n"
        
        # Add control properties
        mock += "    var shouldThrowError = false\n"
        mock += "    var errorToThrow: Error = MockError.generic\n"
        mock += "    var callCount = 0\n"
        mock += "    var calledMethods: [String] = []\n\n"
        
        # Add property storage
        if self.properties:
            mock += "    // MARK: - Properties\n\n"
            for prop in self.properties:
                if prop['set']:
                    mock += f"    var {prop['name']}: {prop['type']}"
                    # Add default value
                    default = self._get_default_value(prop['type'])
                    mock += f" = {default}\n"
                else:
                    # Read-only property
                    mock += f"    var _{prop['name']}: {prop['type']}"
                    default = self._get_default_value(prop['type'])
                    mock += f" = {default}\n"
                    mock += f"    var {prop['name']}: {prop['type']} {{ _{prop['name']} }}\n"
                    
        # Add method-specific properties
        if self.methods:
            mock += "\n    // MARK: - Method Stubs\n\n"
            
            for method in self.methods:
                # Add stub storage
                return_type = method['return_type']
                if return_type != 'Void':
                    stub_name = f"{method['name']}ReturnValue"
                    default = self._get_default_value(return_type)
                    mock += f"    var {stub_name}: {return_type} = {default}\n"
                    
                # Add parameter capture
                if method['parameters']:
                    mock += f"    var {method['name']}ReceivedArguments: ("
                    param_types = [f"{p['internal_name']}: {p['type']}" for p in method['parameters']]
                    mock += ", ".join(param_types)
                    mock += ")?\n"
                    
                # Add invocation tracking
                mock += f"    var {method['name']}CallCount = 0\n"
                mock += f"    var {method['name']}Called: Bool {{ {method['name']}CallCount > 0 }}\n\n"
                
        # Implement methods
        if self.methods:
            mock += "    // MARK: - Method Implementations\n\n"
            
            for method in self.methods:
                mock += self._generate_method_implementation(method)
                
        mock += "}\n"
        
        return mock
        
    def _generate_method_implementation(self, method: Dict) -> str:
        """Generate method implementation"""
        # Build method signature
        impl = f"    func {method['name']}("
        
        # Add parameters
        param_list = []
        for param in method['parameters']:
            if param['external_name'] == '_':
                param_list.append(f"_ {param['internal_name']}: {param['type']}")
            else:
                param_list.append(f"{param['external_name']} {param['internal_name']}: {param['type']}")
                
        impl += ", ".join(param_list)
        impl += ")"
        
        # Add modifiers
        if method['is_async']:
            impl += " async"
        if method['throws']:
            impl += " throws"
            
        # Add return type
        if method['return_type'] != 'Void':
            impl += f" -> {method['return_type']}"
            
        impl += " {\n"
        
        # Implementation body
        impl += "        callCount += 1\n"
        impl += f'        calledMethods.append("{method['name']}")\n'
        impl += f"        {method['name']}CallCount += 1\n"
        
        # Capture parameters
        if method['parameters']:
            impl += f"        {method['name']}ReceivedArguments = ("
            args = [p['internal_name'] for p in method['parameters']]
            impl += ", ".join(args)
            impl += ")\n"
            
        # Handle errors
        if method['throws']:
            impl += "\n        if shouldThrowError {\n"
            impl += "            throw errorToThrow\n"
            impl += "        }\n"
            
        # Return value
        if method['return_type'] != 'Void':
            impl += f"\n        return {method['name']}ReturnValue\n"
            
        impl += "    }\n\n"
        
        return impl
        
    def _get_default_value(self, type_str: str) -> str:
        """Get default value for a type"""
        # Handle optionals
        if type_str.endswith('?'):
            return 'nil'
            
        # Handle arrays
        if type_str.startswith('['):
            return '[]'
            
        # Handle dictionaries
        if type_str.startswith('[') and ':' in type_str:
            return '[:]'
            
        # Basic types
        defaults = {
            'String': '""',
            'Int': '0',
            'Double': '0.0',
            'Float': '0.0',
            'Bool': 'false',
            'Date': 'Date()',
            'UUID': 'UUID()',
            'URL': 'URL(string: "https://example.com")!',
            'Data': 'Data()'
        }
        
        return defaults.get(type_str, f"Mock{type_str}()")
        
    def _generate_convenience_extensions(self) -> str:
        """Generate convenience extensions"""
        ext = "\n// MARK: - Mock Helpers\n\n"
        
        # Add MockError
        ext += '''enum MockError: Error {
    case generic
    case notImplemented
}

'''
        
        # Add builder extension
        ext += f'''extension Mock{self.protocol_name} {{
    /// Reset all mock properties to default state
    func reset() {{
        shouldThrowError = false
        callCount = 0
        calledMethods.removeAll()
'''
        
        # Reset method-specific properties
        for method in self.methods:
            ext += f"        {method['name']}CallCount = 0\n"
            if method['parameters']:
                ext += f"        {method['name']}ReceivedArguments = nil\n"
                
        ext += '''    }
    
    /// Verify a method was called
    func verify(_ methodName: String, called: Bool = true) -> Bool {
        return called ? calledMethods.contains(methodName) : !calledMethods.contains(methodName)
    }
}
'''
        
        # Add stub builder
        if any(m['return_type'] != 'Void' for m in self.methods):
            ext += f'''\n// MARK: - Stub Builder

class {self.protocol_name}StubBuilder {{
    private let mock: Mock{self.protocol_name}
    
    init(mock: Mock{self.protocol_name}) {{
        self.mock = mock
    }}
'''
            
            for method in self.methods:
                if method['return_type'] != 'Void':
                    ext += f'''
    func stub{method['name'].capitalize()}(toReturn value: {method['return_type']}) -> Self {{
        mock.{method['name']}ReturnValue = value
        return self
    }}
'''
            
            ext += "}\n"
            
        return ext


def main():
    parser = argparse.ArgumentParser(description='Generate mock from Swift protocol')
    parser.add_argument('--protocol', dest='protocol_path', required=True,
                       help='Path to Swift protocol file')
    parser.add_argument('--output', help='Output directory')
    
    args = parser.parse_args()
    
    generator = MockGenerator(args.protocol_path)
    generator.analyze_protocol()
    
    mock_content = generator.generate_mock()
    
    # Save or print
    if args.output:
        output_dir = Path(args.output)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        mock_file = output_dir / f"Mock{generator.protocol_name}.swift"
        with open(mock_file, 'w') as f:
            f.write(mock_content)
            
        print(f"✅ Generated: {mock_file}")
    else:
        print(mock_content)


if __name__ == "__main__":
    main()
