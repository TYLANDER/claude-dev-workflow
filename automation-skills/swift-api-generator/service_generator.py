#!/usr/bin/env python3
"""
Generate Swift service classes from API specifications
"""

import json
import yaml
import argparse
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime


class ServiceGenerator:
    def __init__(self, spec_path: str, output_dir: str):
        self.spec_path = Path(spec_path)
        self.output_dir = Path(output_dir)
        self.spec = {}
        self.service_name = ""
        
    def load_spec(self):
        """Load API specification"""
        with open(self.spec_path, 'r') as f:
            if self.spec_path.suffix in ['.yaml', '.yml']:
                self.spec = yaml.safe_load(f)
            else:
                self.spec = json.load(f)
                
        # Extract service name
        if 'info' in self.spec:
            self.service_name = self.spec['info'].get('title', 'API').replace(' ', '')
        else:
            self.service_name = self.spec_path.stem.title()
            
    def generate_service(self) -> str:
        """Generate the main service class"""
        endpoints = self._extract_endpoints()
        
        template = f'''//
//  {self.service_name}Service.swift
//  Generated on {datetime.now().strftime("%Y-%m-%d")}
//

import Foundation
import Combine

/// Service for {self.service_name} API operations
@MainActor
class {self.service_name}Service: ObservableObject {{
    static let shared = {self.service_name}Service()
    
    private let networkService: NetworkService
    private let baseURL: String
    private var cancellables = Set<AnyCancellable>()
    
    init(networkService: NetworkService = .shared) {{
        self.networkService = networkService
        self.baseURL = AppConfiguration.shared.{self.service_name.lower()}ServiceURL
    }}
'''
        
        # Add methods for each endpoint
        for endpoint in endpoints:
            template += self._generate_method(endpoint)
            
        template += "}\n"
        
        return template
        
    def _extract_endpoints(self) -> List[Dict]:
        """Extract endpoints from OpenAPI spec"""
        endpoints = []
        
        if 'paths' not in self.spec:
            return endpoints
            
        for path, methods in self.spec['paths'].items():
            for method, details in methods.items():
                if method in ['get', 'post', 'put', 'delete', 'patch']:
                    endpoint = {
                        'path': path,
                        'method': method.upper(),
                        'operationId': details.get('operationId', ''),
                        'summary': details.get('summary', ''),
                        'parameters': details.get('parameters', []),
                        'requestBody': details.get('requestBody', {}),
                        'responses': details.get('responses', {})
                    }
                    endpoints.append(endpoint)
                    
        return endpoints
        
    def _generate_method(self, endpoint: Dict) -> str:
        """Generate a method for an endpoint"""
        method_name = self._to_camel_case(endpoint['operationId'] or endpoint['path'])
        params = self._extract_parameters(endpoint)
        return_type = self._determine_return_type(endpoint)
        
        method = f'''
    /// {endpoint['summary']}
    func {method_name}({params}) async throws -> {return_type} {{
        let request = NetworkRequest(
            path: "\\(baseURL){endpoint['path']}",
            method: .{endpoint['method'].lower()},
            headers: ["Content-Type": "application/json"]
        )
        
        return try await networkService.request(request)
    }}
'''
        return method
        
    def _extract_parameters(self, endpoint: Dict) -> str:
        """Extract method parameters"""
        params = []
        
        # Path parameters
        for param in endpoint.get('parameters', []):
            if param.get('in') == 'path':
                param_name = param['name']
                param_type = self._swagger_to_swift_type(param.get('schema', {}))
                params.append(f"{param_name}: {param_type}")
                
        # Request body
        if endpoint.get('requestBody'):
            content = endpoint['requestBody'].get('content', {})
            if 'application/json' in content:
                schema = content['application/json'].get('schema', {})
                if '$ref' in schema:
                    model_name = schema['$ref'].split('/')[-1]
                    params.append(f"request: {model_name}Request")
                    
        return ", ".join(params) if params else ""
        
    def _determine_return_type(self, endpoint: Dict) -> str:
        """Determine the return type from responses"""
        responses = endpoint.get('responses', {})
        
        # Look for 200/201 response
        for code in ['200', '201']:
            if code in responses:
                content = responses[code].get('content', {})
                if 'application/json' in content:
                    schema = content['application/json'].get('schema', {})
                    if '$ref' in schema:
                        return schema['$ref'].split('/')[-1] + "Response"
                    elif schema.get('type') == 'array':
                        items = schema.get('items', {})
                        if '$ref' in items:
                            return f"[{items['$ref'].split('/')[-1]}Response]"
                            
        return "EmptyResponse"
        
    def _swagger_to_swift_type(self, schema: Dict) -> str:
        """Convert Swagger type to Swift type"""
        type_map = {
            'string': 'String',
            'integer': 'Int',
            'number': 'Double',
            'boolean': 'Bool',
            'array': '[Any]'
        }
        
        swagger_type = schema.get('type', 'string')
        return type_map.get(swagger_type, 'Any')
        
    def _to_camel_case(self, text: str) -> str:
        """Convert to camelCase"""
        # Remove path parameters
        text = text.replace('{', '').replace('}', '')
        # Split by / and _
        parts = text.replace('/', '_').split('_')
        # Filter empty parts and capitalize
        parts = [p for p in parts if p]
        if not parts:
            return "unknown"
        # First part lowercase, rest title case
        return parts[0].lower() + ''.join(p.title() for p in parts[1:])
        
    def generate_models(self) -> Dict[str, str]:
        """Generate model files from schemas"""
        models = {}
        
        if 'components' not in self.spec or 'schemas' not in self.spec['components']:
            return models
            
        for name, schema in self.spec['components']['schemas'].items():
            model_code = self._generate_model(name, schema)
            models[f"{name}.swift"] = model_code
            
        return models
        
    def _generate_model(self, name: str, schema: Dict) -> str:
        """Generate a single model"""
        properties = schema.get('properties', {})
        required = schema.get('required', [])
        
        model = f'''//
//  {name}.swift
//  Generated API Model
//

import Foundation

struct {name}: Codable {{
'''
        
        # Add properties
        for prop_name, prop_schema in properties.items():
            swift_name = self._to_swift_property_name(prop_name)
            swift_type = self._schema_to_swift_type(prop_schema)
            optional = "" if prop_name in required else "?"
            
            model += f"    let {swift_name}: {swift_type}{optional}\n"
            
        # Add CodingKeys if needed
        needs_coding_keys = any(
            self._to_swift_property_name(p) != p 
            for p in properties.keys()
        )
        
        if needs_coding_keys:
            model += "\n    enum CodingKeys: String, CodingKey {\n"
            for prop_name in properties.keys():
                swift_name = self._to_swift_property_name(prop_name)
                if swift_name != prop_name:
                    model += f'        case {swift_name} = "{prop_name}"\n'
                else:
                    model += f'        case {swift_name}\n'
            model += "    }\n"
            
        model += "}\n"
        
        return model
        
    def _to_swift_property_name(self, name: str) -> str:
        """Convert to Swift property name"""
        # Handle snake_case to camelCase
        parts = name.split('_')
        if len(parts) > 1:
            return parts[0].lower() + ''.join(p.title() for p in parts[1:])
        return name
        
    def _schema_to_swift_type(self, schema: Dict) -> str:
        """Convert schema to Swift type"""
        if '$ref' in schema:
            return schema['$ref'].split('/')[-1]
            
        schema_type = schema.get('type', 'string')
        
        if schema_type == 'string':
            if schema.get('format') == 'date-time':
                return 'Date'
            return 'String'
        elif schema_type == 'integer':
            return 'Int'
        elif schema_type == 'number':
            return 'Double'
        elif schema_type == 'boolean':
            return 'Bool'
        elif schema_type == 'array':
            items = schema.get('items', {})
            item_type = self._schema_to_swift_type(items)
            return f'[{item_type}]'
        elif schema_type == 'object':
            return '[String: Any]'
            
        return 'Any'
        
    def save_files(self):
        """Save generated files"""
        # Create output directory
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Generate and save service
        service_code = self.generate_service()
        service_path = self.output_dir / f"{self.service_name}Service.swift"
        with open(service_path, 'w') as f:
            f.write(service_code)
        print(f"✅ Generated: {service_path}")
        
        # Generate and save models
        models_dir = self.output_dir / "Models"
        models_dir.mkdir(exist_ok=True)
        
        models = self.generate_models()
        for filename, code in models.items():
            model_path = models_dir / filename
            with open(model_path, 'w') as f:
                f.write(code)
            print(f"✅ Generated: {model_path}")


def main():
    parser = argparse.ArgumentParser(description='Generate Swift services from API spec')
    parser.add_argument('--spec', required=True, help='Path to OpenAPI spec')
    parser.add_argument('--output', required=True, help='Output directory')
    
    args = parser.parse_args()
    
    generator = ServiceGenerator(args.spec, args.output)
    generator.load_spec()
    generator.save_files()
    
    print(f"\n✨ Generation complete!")


if __name__ == "__main__":
    main()
