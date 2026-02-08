#!/bin/bash
# Fix module import issues in Xcode projects

set -e

PROJECT="$1"
if [ -z "$PROJECT" ]; then
    echo "Usage: module_fixer.sh <project.xcodeproj>"
    exit 1
fi

echo "🔧 Fixing module issues for $PROJECT..."

# Clean derived data
echo "🧹 Cleaning derived data..."
rm -rf ~/Library/Developer/Xcode/DerivedData/*

# Get project name
PROJECT_NAME=$(basename "$PROJECT" .xcodeproj)

# Create module map if needed
MODULE_DIR="$PROJECT_NAME/Modules"
if [ ! -d "$MODULE_DIR" ]; then
    echo "📁 Creating module directory..."
    mkdir -p "$MODULE_DIR"
fi

# Create module.modulemap
echo "🗺️ Creating module map..."
cat > "$MODULE_DIR/module.modulemap" << EOF
module $PROJECT_NAME {
    umbrella header "${PROJECT_NAME}.h"
    
    export *
    module * { export * }
}
EOF

# Create umbrella header if needed
if [ ! -f "$PROJECT_NAME/${PROJECT_NAME}.h" ]; then
    echo "☂️ Creating umbrella header..."
    cat > "$PROJECT_NAME/${PROJECT_NAME}.h" << EOF
//
//  ${PROJECT_NAME}.h
//  $PROJECT_NAME
//
//  Module umbrella header
//

#import <Foundation/Foundation.h>
#import <UIKit/UIKit.h>

//! Project version number for $PROJECT_NAME.
FOUNDATION_EXPORT double ${PROJECT_NAME}VersionNumber;

//! Project version string for $PROJECT_NAME.
FOUNDATION_EXPORT const unsigned char ${PROJECT_NAME}VersionString[];
EOF
fi

# Update build settings
echo "⚙️ Updating build settings..."
xcodebuild -project "$PROJECT" -showBuildSettings > build_settings.txt

# Check if module is enabled
if ! grep -q "DEFINES_MODULE = YES" build_settings.txt; then
    echo "⚠️ Module support not enabled. Please enable in Xcode:"
    echo "  1. Select your target"
    echo "  2. Build Settings → Packaging"
    echo "  3. Set 'Defines Module' to YES"
fi

# Clean build folder
echo "🧹 Cleaning build folder..."
xcodebuild clean -project "$PROJECT" -quiet

# Touch all Swift files to force recompilation
echo "🔄 Forcing recompilation..."
find . -name "*.swift" -exec touch {} \;

echo "✅ Module fixes applied!"
echo ""
echo "Next steps:"
echo "1. Open Xcode"
echo "2. Clean Build Folder (Cmd+Shift+K)"
echo "3. Build (Cmd+B)"

# Cleanup
rm -f build_settings.txt
