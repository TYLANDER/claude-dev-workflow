#!/usr/bin/env python3
"""
Generate Swift Codable models from JSON responses
"""

import json
import argparse
from pathlib import Path
from typing import Any, Dict, List, Set
from datetime import datetime


class ModelGenerator:
    def __init__(self):
        self.models = {}
        self.imports = set(['Foundation'])
        
    def generate_from_json(self, json_data: Dict, model_name: str) -> str:
        """Generate Swift model from JSON data"""
        self.models = {}
        self._analyze_structure(json_data, model_name)
        
        # Generate all models
        output = self._generate_header(model_name)
        
        # Sort models to put nested ones first
        sorted_models = sorted(self.models.items(), key=lambda x: x[0].count('.'))
        
        for name, properties in sorted_models:
            clean_name = name.split('.')[-1]  # Remove nesting prefix
            output += self._generate_model(clean_name, properties)
            output += "\n"
            
        return output
        
    def _analyze_structure(self, data: Any, model_name: str, parent_path: str = ""):
        """Recursively analyze JSON structure"""
        if isinstance(data, dict):
            properties = {}
            
            for key, value in data.items():
                swift_key = self._to_swift_property(key)
                swift_type, is_optional = self._infer_type(value, key)
                
                # Handle nested objects
                if isinstance(value, dict) and value:
                    nested_name = f"{model_name}{key.title()}"
                    self._analyze_structure(value, nested_name, f"{parent_path}.{key}")
                    swift_type = nested_name
                elif isinstance(value, list) and value and isinstance(value[0], dict):
                    # Array of objects
                    nested_name = f"{model_name}{key.title()}Item"
                    self._analyze_structure(value[0], nested_name, f"{parent_path}.{key}[0]")
                    swift_type = f"[{nested_name}]"
                    
                properties[swift_key] = {
                    'type': swift_type,
                    'optional': is_optional,
                    'original_key': key
                }
                
            self.models[model_name] = properties
            
    def _infer_type(self, value: Any, key: str) -> tuple[str, bool]:
        """Infer Swift type from JSON value"""
        is_optional = False
        
        if value is None:
            is_optional = True
            return "String", is_optional  # Default to String for null
            
        if isinstance(value, bool):
            return "Bool", is_optional
        elif isinstance(value, int):
            return "Int", is_optional
        elif isinstance(value, float):
            return "Double", is_optional
        elif isinstance(value, str):
            # Check for common patterns
            if self._is_date_string(value):
                self.imports.add('Foundation')
                return "Date", is_optional
            elif self._is_url_string(value):
                self.imports.add('Foundation')
                return "URL", is_optional
            return "String", is_optional
        elif isinstance(value, list):
            if not value:
                return "[Any]", is_optional
            # Infer from first element
            element_type, _ = self._infer_type(value[0], key)
            return f"[{element_type}]", is_optional
        elif isinstance(value, dict):
            if not value:
                return "[String: Any]", is_optional
            return "Any", is_optional  # Will be replaced with nested type
            
        return "Any", is_optional
        
    def _is_date_string(self, value: str) -> bool:
        """Check if string looks like a date"""
        date_patterns = [
            r'\d{4}-\d{2}-\d{2}',  # ISO date
            r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}',  # ISO datetime
        ]
        import re
        return any(re.match(pattern, value) for pattern in date_patterns)
        
    def _is_url_string(self, value: str) -> bool:
        """Check if string looks like a URL"""
        return value.startswith(('http://', 'https://'))
        
    def _to_swift_property(self, name: str) -> str:
        """Convert JSON key to Swift property name"""
        # Handle snake_case
        parts = name.split('_')
        if len(parts) > 1:
            return parts[0].lower() + ''.join(p.title() for p in parts[1:])
            
        # Handle kebab-case
        parts = name.split('-')
        if len(parts) > 1:
            return parts[0].lower() + ''.join(p.title() for p in parts[1:])
            
        # Handle reserved words
        reserved = {'class', 'struct', 'enum', 'protocol', 'extension', 
                   'func', 'var', 'let', 'if', 'else', 'for', 'while', 
                   'switch', 'case', 'default', 'return', 'import'}
        if name in reserved:
            return f"`{name}`"
            
        return name
        
    def _generate_header(self, model_name: str) -> str:
        """Generate file header"""
        return f'''//
//  {model_name}.swift
//  Generated from JSON on {datetime.now().strftime("%Y-%m-%d")}
//

{chr(10).join(f'import {imp}' for imp in sorted(self.imports))}

'''
        
    def _generate_model(self, name: str, properties: Dict) -> str:
        """Generate a single model struct"""
        model = f"struct {name}: Codable {{\n"
        
        # Generate properties
        for prop_name, prop_info in properties.items():
            optional = "?" if prop_info['optional'] else ""
            if prop_info['type'].startswith('[') and prop_info['type'].endswith(']'):
                # Array type - ensure no double optionals
                model += f"    let {prop_name}: {prop_info['type']}{optional}\n"
            else:
                model += f"    let {prop_name}: {prop_info['type']}{optional}\n"
                
        # Check if we need CodingKeys
        needs_coding_keys = any(
            prop_name != prop_info['original_key']
            for prop_name, prop_info in properties.items()
        )
        
        if needs_coding_keys:
            model += "\n    enum CodingKeys: String, CodingKey {\n"
            for prop_name, prop_info in properties.items():
                if prop_name != prop_info['original_key']:
                    model += f'        case {prop_name} = "{prop_info["original_key"]}"\n'
                else:
                    model += f'        case {prop_name}\n'
            model += "    }\n"
            
        # Add custom decoder for dates if needed
        has_dates = any(prop['type'] == 'Date' for prop in properties.values())
        if has_dates:
            model += self._generate_date_decoder(name, properties)
            
        model += "}\n"
        
        # Add convenience extensions
        model += self._generate_extensions(name, properties)
        
        return model
        
    def _generate_date_decoder(self, name: str, properties: Dict) -> str:
        """Generate custom decoder for Date properties"""
        date_props = [k for k, v in properties.items() if v['type'] == 'Date']
        
        decoder = f"\n    init(from decoder: Decoder) throws {{\n"
        decoder += "        let container = try decoder.container(keyedBy: CodingKeys.self)\n"
        decoder += "        let dateFormatter = ISO8601DateFormatter()\n\n"
        
        for prop_name, prop_info in properties.items():
            if prop_info['type'] == 'Date':
                if prop_info['optional']:
                    decoder += f"        if let dateString = try container.decodeIfPresent(String.self, forKey: .{prop_name}) {{\n"
                    decoder += f"            self.{prop_name} = dateFormatter.date(from: dateString)\n"
                    decoder += f"        }} else {{\n"
                    decoder += f"            self.{prop_name} = nil\n"
                    decoder += f"        }}\n"
                else:
                    decoder += f"        let {prop_name}String = try container.decode(String.self, forKey: .{prop_name})\n"
                    decoder += f"        self.{prop_name} = dateFormatter.date(from: {prop_name}String) ?? Date()\n"
            else:
                # Regular property
                optional = "IfPresent" if prop_info['optional'] else ""
                decoder += f"        self.{prop_name} = try container.decode{optional}({prop_info['type']}.self, forKey: .{prop_name})\n"
                
        decoder += "    }\n"
        
        return decoder
        
    def _generate_extensions(self, name: str, properties: Dict) -> str:
        """Generate convenience extensions"""
        ext = f"\n// MARK: - {name} Extensions\n\n"
        ext += f"extension {name} {{\n"
        
        # Add computed properties for common needs
        if 'id' in properties or 'identifier' in properties:
            id_prop = 'id' if 'id' in properties else 'identifier'
            ext += f"    var isValid: Bool {{\n"
            ext += f"        return {id_prop} != nil\n"
            ext += f"    }}\n"
            
        # Add debug description
        ext += f"\n    var debugDescription: String {{\n"
        ext += f'        return """\\n'
        ext += f"        {name}:\\n"
        
        for prop_name in list(properties.keys())[:5]:  # First 5 properties
            ext += f'        - {prop_name}: \\({prop_name})\\n'
            
        if len(properties) > 5:
            ext += f'        ... and {len(properties) - 5} more properties\\n'
            
        ext += f'        """\\n'
        ext += f"    }}\n"
        
        ext += "}\n"
        
        return ext


def main():
    parser = argparse.ArgumentParser(description='Generate Swift models from JSON')
    parser.add_argument('--json', required=True, help='Path to JSON file')
    parser.add_argument('--name', required=True, help='Model name')
    parser.add_argument('--output', help='Output file path')
    
    args = parser.parse_args()
    
    # Load JSON
    with open(args.json, 'r') as f:
        json_data = json.load(f)
        
    # Generate model
    generator = ModelGenerator()
    swift_code = generator.generate_from_json(json_data, args.name)
    
    # Save or print
    if args.output:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, 'w') as f:
            f.write(swift_code)
        print(f"✅ Generated: {output_path}")
    else:
        print(swift_code)


if __name__ == "__main__":
    main()
