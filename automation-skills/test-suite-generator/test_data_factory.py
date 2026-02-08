#!/usr/bin/env python3
"""
Generate test data factories for Swift models
"""

import re
import json
import argparse
from pathlib import Path
from typing import Dict, List, Any
from datetime import datetime


class TestDataFactory:
    def __init__(self, model_path: str):
        self.model_path = Path(model_path)
        self.model_name = ""
        self.properties = []
        self.nested_types = []
        
    def analyze_model(self):
        """Analyze Swift model to extract properties"""
        with open(self.model_path, 'r') as f:
            content = f.read()
            
        # Extract struct/class name
        model_match = re.search(r'(?:struct|class)\s+(\w+)(?:\s*:\s*(.+?))?\s*\{', content)
        if model_match:
            self.model_name = model_match.group(1)
            
        # Extract properties
        self._extract_properties(content)
        
        # Extract nested types
        self._extract_nested_types(content)
        
    def _extract_properties(self, content: str):
        """Extract model properties"""
        # Pattern for properties
        prop_pattern = r'(?:let|var)\s+(\w+)\s*:\s*([^=\n{]+?)(?:\s*=|$)'
        
        for match in re.finditer(prop_pattern, content):
            prop_name = match.group(1)
            prop_type = match.group(2).strip()
            
            # Check if optional
            is_optional = prop_type.endswith('?')
            if is_optional:
                prop_type = prop_type[:-1].strip()
                
            self.properties.append({
                'name': prop_name,
                'type': prop_type,
                'optional': is_optional
            })
            
    def _extract_nested_types(self, content: str):
        """Extract nested type definitions"""
        # Look for nested structs/enums
        nested_pattern = r'(?:struct|enum)\s+(\w+)\s*(?::\s*(.+?))?\s*\{'
        
        # Find model body first
        model_start = content.find(f'{self.model_name}')
        if model_start > 0:
            model_body = content[model_start:]
            
            for match in re.finditer(nested_pattern, model_body):
                if match.group(1) != self.model_name:
                    self.nested_types.append(match.group(1))
                    
    def generate_factory(self) -> str:
        """Generate test data factory"""
        factory = self._generate_header()
        factory += self._generate_factory_class()
        factory += self._generate_builder_class()
        factory += self._generate_fixtures()
        
        return factory
        
    def _generate_header(self) -> str:
        """Generate file header"""
        return f'''//
//  {self.model_name}Factory.swift
//  Test data factory for {self.model_name}
//

import Foundation
@testable import YourApp

'''
        
    def _generate_factory_class(self) -> str:
        """Generate main factory class"""
        factory = f'''/// Factory for creating {self.model_name} test instances
class {self.model_name}Factory {{
    
    // MARK: - Default Values
    
'''
        
        # Add default value methods
        for prop in self.properties:
            default_method = f"    static func default{prop['name'].capitalize()}() -> {prop['type']} {{\n"
            default_method += f"        return {self._get_default_value(prop)}\n"
            default_method += "    }\n\n"
            factory += default_method
            
        # Add create method
        factory += f'''    // MARK: - Factory Methods
    
    /// Create a {self.model_name} with default values
    static func create(
'''
        
        # Add parameters
        for i, prop in enumerate(self.properties):
            param_type = prop['type']
            if prop['optional']:
                param_type += '?'
            factory += f"        {prop['name']}: {param_type} = default{prop['name'].capitalize()}()"
            if i < len(self.properties) - 1:
                factory += ","
            factory += "\n"
            
        factory += f"    ) -> {self.model_name} {{\n"
        factory += f"        return {self.model_name}(\n"
        
        # Initialize properties
        for i, prop in enumerate(self.properties):
            factory += f"            {prop['name']}: {prop['name']}"
            if i < len(self.properties) - 1:
                factory += ","
            factory += "\n"
            
        factory += "        )\n"
        factory += "    }\n"
        
        # Add batch creation
        factory += f'''
    /// Create multiple {self.model_name} instances
    static func createBatch(_ count: Int) -> [{self.model_name}] {{
        return (0..<count).map {{ index in
            create(
'''
        
        # Vary some properties for batch
        for i, prop in enumerate(self.properties):
            if prop['type'] == 'String' and prop['name'].lower() in ['id', 'identifier', 'name']:
                factory += f'                {prop["name"]}: "{prop["name"]}_\\(index)"'
            elif prop['type'] == 'Int' and 'id' in prop['name'].lower():
                factory += f'                {prop["name"]}: index'
            else:
                factory += f'                {prop["name"]}: default{prop["name"].capitalize()}()'
                
            if i < len(self.properties) - 1:
                factory += ","
            factory += "\n"
            
        factory += '''            )
        }
    }
'''
        
        # Add random creation
        factory += f'''
    /// Create a {self.model_name} with random values
    static func random() -> {self.model_name} {{
        return create(
'''
        
        for i, prop in enumerate(self.properties):
            factory += f"            {prop['name']}: {self._get_random_value(prop)}"
            if i < len(self.properties) - 1:
                factory += ","
            factory += "\n"
            
        factory += '''        )
    }
}

'''
        
        return factory
        
    def _generate_builder_class(self) -> str:
        """Generate builder pattern class"""
        builder = f'''// MARK: - Builder

/// Builder pattern for {self.model_name}
class {self.model_name}Builder {{
    private var model: {self.model_name}
    
    init() {{
        self.model = {self.model_name}Factory.create()
    }}
    
    init(from model: {self.model_name}) {{
        self.model = model
    }}
'''
        
        # Add setter methods
        for prop in self.properties:
            param_type = prop['type']
            if prop['optional']:
                param_type += '?'
                
            builder += f'''
    func with{prop['name'].capitalize()}(_ value: {param_type}) -> Self {{
        var copy = model
        copy.{prop['name']} = value
        model = copy
        return self
    }}
'''
        
        # Add build method
        builder += f'''
    func build() -> {self.model_name} {{
        return model
    }}
}}

'''
        
        return builder
        
    def _generate_fixtures(self) -> str:
        """Generate common test fixtures"""
        fixtures = f'''// MARK: - Fixtures

extension {self.model_name} {{
    /// Empty {self.model_name} for testing
    static var empty: {self.model_name} {{
        return {self.model_name}Factory.create()
    }}
    
    /// Valid {self.model_name} with all fields populated
    static var valid: {self.model_name} {{
        return {self.model_name}Factory.create(
'''
        
        # Set all properties to non-nil values
        for i, prop in enumerate(self.properties):
            if prop['optional']:
                fixtures += f"            {prop['name']}: {self._get_default_value(prop, force_non_nil=True)}"
            else:
                fixtures += f"            {prop['name']}: {self.model_name}Factory.default{prop['name'].capitalize()}()"
                
            if i < len(self.properties) - 1:
                fixtures += ","
            fixtures += "\n"
            
        fixtures += '''        )
    }
'''
        
        # Add specific fixtures based on common patterns
        if any(p['name'].lower() in ['id', 'identifier'] for p in self.properties):
            fixtures += f'''
    /// {self.model_name} with specific ID for testing
    static func withId(_ id: String) -> {self.model_name} {{
        return {self.model_name}Builder()
            .withId(id)
            .build()
    }}
'''
        
        # Add mock data
        fixtures += f'''
    /// Mock {self.model_name} for UI previews
    static var mock: {self.model_name} {{
        return {self.model_name}Factory.create(
'''
        
        for i, prop in enumerate(self.properties):
            fixtures += f"            {prop['name']}: {self._get_mock_value(prop)}"
            if i < len(self.properties) - 1:
                fixtures += ","
            fixtures += "\n"
            
        fixtures += '''        )
    }
}

'''
        
        # Add array extension
        fixtures += f'''// MARK: - Array Extensions

extension Array where Element == {self.model_name} {{
    /// Create mock array for testing
    static func mock(count: Int = 3) -> [{self.model_name}] {{
        return {self.model_name}Factory.createBatch(count)
    }}
}}
'''
        
        return fixtures
        
    def _get_default_value(self, prop: Dict, force_non_nil: bool = False) -> str:
        """Get default value for property"""
        prop_type = prop['type']
        prop_name = prop['name'].lower()
        
        # Handle optionals
        if prop['optional'] and not force_non_nil:
            return 'nil'
            
        # Smart defaults based on property name
        if 'id' in prop_name or 'identifier' in prop_name:
            if prop_type == 'String':
                return 'UUID().uuidString'
            elif prop_type == 'Int':
                return '1'
                
        if 'name' in prop_name or 'title' in prop_name:
            return f'"Test {self.model_name}"'
            
        if 'description' in prop_name:
            return '"Test description"'
            
        if 'email' in prop_name:
            return '"test@example.com"'
            
        if 'phone' in prop_name:
            return '"555-1234"'
            
        if 'date' in prop_name or 'time' in prop_name:
            return 'Date()'
            
        if 'price' in prop_name or 'amount' in prop_name or 'cost' in prop_name:
            if 'Decimal' in prop_type:
                return 'Decimal(9.99)'
            else:
                return '9.99'
                
        # Type-based defaults
        type_defaults = {
            'String': '""',
            'Int': '0',
            'Double': '0.0',
            'Float': '0.0',
            'Bool': 'false',
            'Date': 'Date()',
            'UUID': 'UUID()',
            'URL': 'URL(string: "https://example.com")!',
            'Data': 'Data()',
            'Decimal': 'Decimal(0)'
        }
        
        if prop_type in type_defaults:
            return type_defaults[prop_type]
            
        # Arrays and dictionaries
        if prop_type.startswith('['):
            return '[]'
        if prop_type.startswith('[') and ':' in prop_type:
            return '[:]'
            
        # Custom types
        return f'{prop_type}Factory.create()'
        
    def _get_random_value(self, prop: Dict) -> str:
        """Get random value for property"""
        prop_type = prop['type']
        
        if prop['optional']:
            return 'Bool.random() ? nil : ' + self._get_random_value({**prop, 'optional': False})
            
        random_values = {
            'String': 'UUID().uuidString',
            'Int': 'Int.random(in: 1...100)',
            'Double': 'Double.random(in: 0...100)',
            'Float': 'Float.random(in: 0...100)',
            'Bool': 'Bool.random()',
            'Date': 'Date(timeIntervalSinceNow: Double.random(in: -86400...86400))',
            'UUID': 'UUID()',
            'Decimal': 'Decimal(Double.random(in: 0...100))'
        }
        
        return random_values.get(prop_type, self._get_default_value(prop))
        
    def _get_mock_value(self, prop: Dict) -> str:
        """Get mock value for UI previews"""
        prop_name = prop['name'].lower()
        prop_type = prop['type']
        
        # Context-aware mock data
        if 'name' in prop_name:
            if 'first' in prop_name:
                return '"John"'
            elif 'last' in prop_name:
                return '"Doe"'
            else:
                return '"Example Corp"'
                
        if 'email' in prop_name:
            return '"john.doe@example.com"'
            
        if 'phone' in prop_name:
            return '"(555) 123-4567"'
            
        if 'address' in prop_name:
            return '"123 Main St, City, State 12345"'
            
        if 'price' in prop_name:
            return 'Decimal(19.99)'
            
        if 'quantity' in prop_name:
            return '2'
            
        if 'description' in prop_name:
            return '"A delicious item with fresh ingredients"'
            
        # Default to regular default
        return self._get_default_value(prop, force_non_nil=True)


def main():
    parser = argparse.ArgumentParser(description='Generate test data factory')
    parser.add_argument('--model', required=True, help='Path to Swift model file')
    parser.add_argument('--output', help='Output directory')
    
    args = parser.parse_args()
    
    generator = TestDataFactory(args.model)
    generator.analyze_model()
    
    factory_content = generator.generate_factory()
    
    # Save or print
    if args.output:
        output_dir = Path(args.output)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        factory_file = output_dir / f"{generator.model_name}Factory.swift"
        with open(factory_file, 'w') as f:
            f.write(factory_content)
            
        print(f"✅ Generated: {factory_file}")
    else:
        print(factory_content)


if __name__ == "__main__":
    main()
