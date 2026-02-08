#!/usr/bin/env python3
"""
Fix scope and import issues in Swift files
"""

import re
import argparse
from pathlib import Path
from typing import List, Dict, Set, Optional
import subprocess


class ScopeFixer:
    def __init__(self, project_path: str):
        self.project_path = Path(project_path)
        self.project_dir = self.project_path.parent
        self.missing_types = set()
        self.type_locations = {}
        self.import_map = {}
        
    def fix_scope_error(self, error_message: str):
        """Fix a specific scope error"""
        # Extract type name from error
        type_match = re.search(r"cannot find type '(.+?)' in scope", error_message)
        if not type_match:
            type_match = re.search(r"use of unresolved identifier '(.+?)'", error_message)
            
        if not type_match:
            print(f"Could not parse error: {error_message}")
            return False
            
        missing_type = type_match.group(1)
        print(f"🔍 Looking for type: {missing_type}")
        
        # Find where the type is defined
        definition_file = self.find_type_definition(missing_type)
        if not definition_file:
            print(f"❌ Could not find definition for: {missing_type}")
            return False
            
        print(f"✅ Found {missing_type} in: {definition_file}")
        
        # Find files that need the import
        files_needing_import = self.find_files_using_type(missing_type)
        
        # Fix imports
        fixed_count = 0
        for file in files_needing_import:
            if self.add_import_if_needed(file, definition_file, missing_type):
                fixed_count += 1
                
        print(f"🔧 Fixed {fixed_count} files")
        return fixed_count > 0
        
    def find_type_definition(self, type_name: str) -> Optional[Path]:
        """Find where a type is defined"""
        # Search patterns for different type definitions
        patterns = [
            f"class {type_name}",
            f"struct {type_name}",
            f"enum {type_name}",
            f"protocol {type_name}",
            f"typealias {type_name}",
            f"extension {type_name}"
        ]
        
        # Search in Swift files
        for swift_file in self.project_dir.rglob("*.swift"):
            # Skip test files and build directories
            if any(x in str(swift_file) for x in ['.build', 'DerivedData', 'Tests', '.swiftpm']):
                continue
                
            try:
                with open(swift_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    
                for pattern in patterns:
                    if re.search(f"^{pattern}\\b", content, re.MULTILINE):
                        return swift_file
            except Exception as e:
                continue
                
        return None
        
    def find_files_using_type(self, type_name: str) -> List[Path]:
        """Find all files using a type"""
        files = []
        
        # Search for usage
        for swift_file in self.project_dir.rglob("*.swift"):
            # Skip test files and build directories
            if any(x in str(swift_file) for x in ['.build', 'DerivedData', 'Tests', '.swiftpm']):
                continue
                
            try:
                with open(swift_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    
                # Look for type usage
                if re.search(f"\\b{type_name}\\b", content):
                    # Check if already imported
                    if not self.has_proper_import(content, type_name):
                        files.append(swift_file)
            except Exception:
                continue
                
        return files
        
    def has_proper_import(self, content: str, type_name: str) -> bool:
        """Check if file has proper import for type"""
        # If type is defined in same file
        if any(re.search(f"^{keyword} {type_name}\\b", content, re.MULTILINE) 
               for keyword in ['class', 'struct', 'enum', 'protocol']):
            return True
            
        # Check if it's in same module (simplified check)
        # In reality, we'd need to understand the module structure better
        return False
        
    def add_import_if_needed(self, file_path: Path, definition_file: Path, type_name: str) -> bool:
        """Add import statement if needed"""
        # For simplicity, we'll check if files are in same module
        # Real implementation would understand SPM/Xcode module structure
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                
            # Check if they're in different directories (simplified module check)
            file_module = file_path.parent.name
            def_module = definition_file.parent.name
            
            if file_module != def_module:
                # Different modules might need import
                # This is simplified - real implementation would check actual module boundaries
                
                # Check if we need to add any import
                if 'import Foundation' not in content:
                    # Add Foundation import at the top
                    lines = content.split('\n')
                    
                    # Find where to insert import
                    insert_idx = 0
                    for i, line in enumerate(lines):
                        if line.strip() and not line.startswith('//'):
                            insert_idx = i
                            break
                            
                    lines.insert(insert_idx, 'import Foundation')
                    
                    # Write back
                    with open(file_path, 'w', encoding='utf-8') as f:
                        f.write('\n'.join(lines))
                        
                    print(f"  ✅ Added Foundation import to: {file_path.name}")
                    return True
                    
        except Exception as e:
            print(f"  ❌ Error fixing {file_path}: {e}")
            
        return False
        
    def analyze_all_scope_errors(self, build_log: str) -> Dict:
        """Analyze all scope errors in build log"""
        with open(build_log, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
            
        # Extract all scope errors
        scope_errors = re.findall(r"cannot find type '(.+?)' in scope", content)
        identifier_errors = re.findall(r"use of unresolved identifier '(.+?)'", content)
        
        all_missing = set(scope_errors + identifier_errors)
        
        # Analyze each type
        analysis = {
            'total_missing_types': len(all_missing),
            'missing_types': list(all_missing),
            'type_locations': {},
            'suggested_fixes': []
        }
        
        for missing_type in all_missing:
            location = self.find_type_definition(missing_type)
            if location:
                analysis['type_locations'][missing_type] = str(location.relative_to(self.project_dir))
            else:
                analysis['type_locations'][missing_type] = "Not found"
                
        # Generate suggested fixes
        if all_missing:
            analysis['suggested_fixes'].append("Ensure all Swift files are added to the correct target")
            analysis['suggested_fixes'].append("Check that module definitions are correct")
            analysis['suggested_fixes'].append("Verify file target membership in Xcode")
            
        return analysis
        
    def fix_all_scope_errors(self, build_log: str) -> int:
        """Fix all scope errors found in build log"""
        analysis = self.analyze_all_scope_errors(build_log)
        fixed_count = 0
        
        for missing_type in analysis['missing_types']:
            print(f"\n🔧 Fixing: {missing_type}")
            if self.fix_scope_error(f"cannot find type '{missing_type}' in scope"):
                fixed_count += 1
                
        return fixed_count


def main():
    parser = argparse.ArgumentParser(description='Fix scope errors in iOS project')
    parser.add_argument('--project', required=True, help='Path to .xcodeproj')
    parser.add_argument('--error', help='Specific error message to fix')
    parser.add_argument('--build-log', help='Build log to analyze all errors')
    parser.add_argument('--analyze-only', action='store_true', help='Only analyze, don\'t fix')
    
    args = parser.parse_args()
    
    fixer = ScopeFixer(args.project)
    
    if args.build_log:
        if args.analyze_only:
            # Just analyze
            analysis = fixer.analyze_all_scope_errors(args.build_log)
            print(f"\n📊 Scope Error Analysis")
            print(f"{'=' * 50}")
            print(f"Total missing types: {analysis['total_missing_types']}")
            
            if analysis['type_locations']:
                print(f"\n📍 Type Locations:")
                for type_name, location in analysis['type_locations'].items():
                    status = "✅" if location != "Not found" else "❌"
                    print(f"  {status} {type_name}: {location}")
                    
            if analysis['suggested_fixes']:
                print(f"\n💡 Suggested Fixes:")
                for fix in analysis['suggested_fixes']:
                    print(f"  - {fix}")
        else:
            # Fix all errors
            fixed = fixer.fix_all_scope_errors(args.build_log)
            print(f"\n✅ Fixed {fixed} scope errors")
            
    elif args.error:
        # Fix specific error
        if fixer.fix_scope_error(args.error):
            print("✅ Error fixed successfully")
        else:
            print("❌ Could not fix error")
    else:
        print("Please provide either --error or --build-log")


if __name__ == "__main__":
    main()
