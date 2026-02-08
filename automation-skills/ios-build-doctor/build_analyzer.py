#!/usr/bin/env python3
"""
Analyze Xcode build logs and identify issues
"""

import re
import json
import argparse
from pathlib import Path
from typing import List, Dict, Optional, Set
from datetime import datetime
from collections import defaultdict


class BuildAnalyzer:
    def __init__(self, log_path: str, project_path: Optional[str] = None):
        self.log_path = Path(log_path)
        self.project_path = Path(project_path) if project_path else None
        self.errors = []
        self.warnings = []
        self.diagnostics = self._load_diagnostics()
        
    def _load_diagnostics(self) -> Dict:
        """Load diagnostics patterns"""
        diagnostics_path = Path(__file__).parent / "diagnostics.json"
        if diagnostics_path.exists():
            with open(diagnostics_path, 'r') as f:
                return json.load(f)
        return self._default_diagnostics()
        
    def _default_diagnostics(self) -> Dict:
        """Default diagnostic patterns"""
        return {
            "scope_errors": [
                {
                    "pattern": r"cannot find type '(.+?)' in scope",
                    "category": "missing_import",
                    "fixes": ["add_import", "check_target_membership", "fix_module"]
                },
                {
                    "pattern": r"use of unresolved identifier '(.+?)'",
                    "category": "missing_import",
                    "fixes": ["add_import", "check_spelling", "check_target_membership"]
                }
            ],
            "module_errors": [
                {
                    "pattern": r"no such module '(.+?)'",
                    "category": "missing_module",
                    "fixes": ["install_dependency", "fix_module_map", "check_framework_search_paths"]
                }
            ],
            "file_errors": [
                {
                    "pattern": r"error: Build input file cannot be found: '(.+?)'",
                    "category": "missing_file",
                    "fixes": ["remove_reference", "locate_file", "restore_file"]
                }
            ],
            "duplicate_errors": [
                {
                    "pattern": r"Multiple commands produce '(.+?)'",
                    "category": "duplicate_output",
                    "fixes": ["remove_duplicate", "clean_build_phases"]
                }
            ]
        }
        
    def analyze(self) -> Dict:
        """Analyze build log"""
        if not self.log_path.exists():
            return {"error": f"Log file not found: {self.log_path}"}
            
        with open(self.log_path, 'r', encoding='utf-8', errors='ignore') as f:
            log_content = f.read()
            
        # Extract errors and warnings
        self._extract_errors(log_content)
        self._extract_warnings(log_content)
        
        # Categorize issues
        categorized = self._categorize_issues()
        
        # Generate report
        report = self._generate_report(categorized)
        
        return report
        
    def _extract_errors(self, content: str):
        """Extract error messages"""
        # Xcode error pattern
        error_pattern = r'^(.+?):(\d+):(\d+):\s*error:\s*(.+?)$'
        
        for line in content.split('\n'):
            match = re.match(error_pattern, line, re.MULTILINE)
            if match:
                self.errors.append({
                    'file': match.group(1),
                    'line': int(match.group(2)),
                    'column': int(match.group(3)),
                    'message': match.group(4),
                    'raw': line
                })
            elif 'error:' in line.lower():
                # Catch other error formats
                self.errors.append({
                    'file': 'unknown',
                    'line': 0,
                    'column': 0,
                    'message': line,
                    'raw': line
                })
                
    def _extract_warnings(self, content: str):
        """Extract warning messages"""
        warning_pattern = r'^(.+?):(\d+):(\d+):\s*warning:\s*(.+?)$'
        
        for line in content.split('\n'):
            match = re.match(warning_pattern, line, re.MULTILINE)
            if match:
                self.warnings.append({
                    'file': match.group(1),
                    'line': int(match.group(2)),
                    'column': int(match.group(3)),
                    'message': match.group(4),
                    'raw': line
                })
                
    def _categorize_issues(self) -> Dict[str, List]:
        """Categorize errors by type"""
        categorized = defaultdict(list)
        
        for error in self.errors:
            message = error['message']
            matched = False
            
            # Check against diagnostic patterns
            for category, patterns in self.diagnostics.items():
                for pattern_info in patterns:
                    pattern = pattern_info['pattern']
                    if re.search(pattern, message):
                        categorized[pattern_info['category']].append({
                            **error,
                            'matched_pattern': pattern,
                            'suggested_fixes': pattern_info['fixes']
                        })
                        matched = True
                        break
                        
                if matched:
                    break
                    
            if not matched:
                categorized['unknown'].append(error)
                
        return dict(categorized)
        
    def _generate_report(self, categorized: Dict) -> Dict:
        """Generate analysis report"""
        report = {
            'timestamp': datetime.now().isoformat(),
            'total_errors': len(self.errors),
            'total_warnings': len(self.warnings),
            'categorized_errors': categorized,
            'top_issues': self._get_top_issues(categorized),
            'suggested_actions': self._suggest_actions(categorized),
            'files_with_errors': self._get_files_with_errors()
        }
        
        return report
        
    def _get_top_issues(self, categorized: Dict) -> List[Dict]:
        """Get most common issues"""
        issue_counts = {}
        
        for category, errors in categorized.items():
            if category != 'unknown':
                issue_counts[category] = len(errors)
                
        # Sort by count
        sorted_issues = sorted(issue_counts.items(), key=lambda x: x[1], reverse=True)
        
        return [
            {'category': cat, 'count': count, 'percentage': (count / len(self.errors)) * 100}
            for cat, count in sorted_issues[:5]
        ]
        
    def _suggest_actions(self, categorized: Dict) -> List[str]:
        """Suggest actions based on errors"""
        actions = []
        
        if 'missing_import' in categorized:
            actions.append("Fix module imports and ensure all types are accessible")
            
        if 'missing_module' in categorized:
            actions.append("Check that all dependencies are installed and frameworks are linked")
            
        if 'missing_file' in categorized:
            actions.append("Remove missing file references from project or restore missing files")
            
        if 'duplicate_output' in categorized:
            actions.append("Clean build folder and remove duplicate file references")
            
        if len(self.errors) > 50:
            actions.insert(0, "Consider cleaning derived data and doing a fresh build")
            
        return actions
        
    def _get_files_with_errors(self) -> Dict[str, int]:
        """Get files with error counts"""
        file_errors = defaultdict(int)
        
        for error in self.errors:
            if error['file'] != 'unknown':
                file_errors[error['file']] += 1
                
        return dict(sorted(file_errors.items(), key=lambda x: x[1], reverse=True)[:10])
        
    def generate_fix_script(self, report: Dict) -> str:
        """Generate a fix script based on analysis"""
        script = """#!/bin/bash
# Auto-generated fix script
set -e

echo "🔧 Applying fixes based on build analysis..."

"""
        
        # Add fixes based on categories
        if 'missing_import' in report['categorized_errors']:
            script += """
# Fix module imports
echo "📦 Fixing module imports..."
./module_fixer.sh "$1"
"""
            
        if 'duplicate_output' in report['categorized_errors']:
            script += """
# Clean build artifacts
echo "🧹 Cleaning build artifacts..."
rm -rf ~/Library/Developer/Xcode/DerivedData/*
xcodebuild clean -project "$1" -alltargets
"""
            
        if 'missing_file' in report['categorized_errors']:
            script += """
# Report missing files
echo "📄 Missing files detected:"
"""
            for error in report['categorized_errors'].get('missing_file', []):
                file_match = re.search(r"'(.+?)'", error['message'])
                if file_match:
                    script += f'echo "  - {file_match.group(1)}"\n'
                    
        script += """
echo "✅ Fixes applied. Try building again."
"""
        
        return script


def main():
    parser = argparse.ArgumentParser(description='Analyze Xcode build logs')
    parser.add_argument('--log', required=True, help='Path to build log')
    parser.add_argument('--project', help='Path to Xcode project')
    parser.add_argument('--output', help='Output report path')
    parser.add_argument('--fix-script', help='Generate fix script')
    
    args = parser.parse_args()
    
    analyzer = BuildAnalyzer(args.log, args.project)
    report = analyzer.analyze()
    
    # Output report
    if args.output:
        with open(args.output, 'w') as f:
            json.dump(report, f, indent=2)
        print(f"✅ Report saved to: {args.output}")
    else:
        # Print summary
        print(f"\n🔍 Build Analysis Report")
        print(f"{'=' * 50}")
        print(f"Total Errors: {report['total_errors']}")
        print(f"Total Warnings: {report['total_warnings']}")
        
        if report['top_issues']:
            print(f"\n📊 Top Issues:")
            for issue in report['top_issues']:
                print(f"  - {issue['category']}: {issue['count']} ({issue['percentage']:.1f}%)")
                
        if report['suggested_actions']:
            print(f"\n💡 Suggested Actions:")
            for i, action in enumerate(report['suggested_actions'], 1):
                print(f"  {i}. {action}")
                
        if report['files_with_errors']:
            print(f"\n📁 Files with Most Errors:")
            for file, count in list(report['files_with_errors'].items())[:5]:
                print(f"  - {Path(file).name}: {count} errors")
                
    # Generate fix script if requested
    if args.fix_script:
        script = analyzer.generate_fix_script(report)
        with open(args.fix_script, 'w') as f:
            f.write(script)
        Path(args.fix_script).chmod(0o755)
        print(f"\n🔧 Fix script generated: {args.fix_script}")


if __name__ == "__main__":
    main()
