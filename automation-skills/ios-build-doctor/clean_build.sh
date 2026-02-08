#!/bin/bash
# Deep clean iOS build artifacts

set -e

PROJECT="$1"
if [ -z "$PROJECT" ]; then
    echo "Usage: clean_build.sh <project.xcodeproj>"
    exit 1
fi

echo "🧹 Deep cleaning build artifacts for $PROJECT..."
echo "================================================"

# Function to show progress
progress() {
    echo "  ✓ $1"
}

# 1. Clean Xcode project
echo ""
echo "📱 Cleaning Xcode project..."
xcodebuild clean -project "$PROJECT" -alltargets -quiet 2>/dev/null && progress "Xcode clean complete" || progress "Xcode clean skipped"

# 2. Remove derived data
echo ""
echo "🗑️ Removing derived data..."
DERIVED_DATA_PATH=~/Library/Developer/Xcode/DerivedData
if [ -d "$DERIVED_DATA_PATH" ]; then
    # Find project-specific derived data
    PROJECT_NAME=$(basename "$PROJECT" .xcodeproj)
    find "$DERIVED_DATA_PATH" -name "${PROJECT_NAME}-*" -type d -exec rm -rf {} + 2>/dev/null
    progress "Removed project-specific derived data"
else
    progress "No derived data found"
fi

# 3. Clean module cache
echo ""
echo "📦 Cleaning module cache..."
MODULE_CACHE_PATH=~/Library/Developer/Xcode/DerivedData/ModuleCache.noindex
if [ -d "$MODULE_CACHE_PATH" ]; then
    rm -rf "$MODULE_CACHE_PATH"
    progress "Module cache cleaned"
else
    progress "No module cache found"
fi

# 4. Clean build folder
echo ""
echo "🏗️ Cleaning build folder..."
BUILD_DIR="build"
if [ -d "$BUILD_DIR" ]; then
    rm -rf "$BUILD_DIR"
    progress "Build folder removed"
else
    progress "No build folder found"
fi

# 5. Remove .swiftpm
echo ""
echo "📚 Cleaning Swift Package Manager cache..."
SWIFTPM_DIR=".swiftpm"
if [ -d "$SWIFTPM_DIR" ]; then
    rm -rf "$SWIFTPM_DIR"
    progress "SwiftPM cache removed"
else
    progress "No SwiftPM cache found"
fi

# 6. Clean Xcode caches
echo ""
echo "💾 Cleaning Xcode caches..."
XCODE_CACHE_DIR=~/Library/Caches/com.apple.dt.Xcode
if [ -d "$XCODE_CACHE_DIR" ]; then
    rm -rf "$XCODE_CACHE_DIR"
    progress "Xcode caches cleaned"
else
    progress "No Xcode caches found"
fi

# 7. Reset Swift Package resolved
echo ""
echo "📋 Resetting Package.resolved..."
if [ -f "Package.resolved" ]; then
    rm -f "Package.resolved"
    progress "Package.resolved removed"
elif [ -f "${PROJECT}/project.xcworkspace/xcshareddata/swiftpm/Package.resolved" ]; then
    rm -f "${PROJECT}/project.xcworkspace/xcshareddata/swiftpm/Package.resolved"
    progress "Package.resolved removed"
else
    progress "No Package.resolved found"
fi

# 8. Clean simulator caches (optional)
echo ""
echo "📱 Clean simulator caches? (y/n)"
read -r CLEAN_SIM
if [[ $CLEAN_SIM =~ ^[Yy]$ ]]; then
    xcrun simctl shutdown all 2>/dev/null || true
    xcrun simctl erase all 2>/dev/null && progress "Simulators reset" || progress "No simulators to reset"
else
    progress "Simulator cleaning skipped"
fi

# 9. Touch all Swift files to force recompilation
echo ""
echo "🔄 Forcing recompilation..."
find . -name "*.swift" -type f -exec touch {} + 2>/dev/null
progress "Swift files touched"

# 10. Final summary
echo ""
echo "✅ Deep clean complete!"
echo ""
echo "📝 Next steps:"
echo "1. Open Xcode"
echo "2. Wait for indexing to complete"
echo "3. Build your project (Cmd+B)"
echo ""
echo "💡 If issues persist:"
echo "- Restart Xcode"
echo "- Restart your Mac"
echo "- Check file target membership"
echo "- Verify all files are added to project"
