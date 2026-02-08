#!/bin/bash
# Setup script for Claude Skills

echo "🚀 Setting up Claude Skills for iOS Development"
echo "=============================================="

# Check Python version
echo "🐍 Checking Python..."
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
    echo "  ✅ Python $PYTHON_VERSION found"
else
    echo "  ❌ Python 3 not found. Please install Python 3.8+"
    exit 1
fi

# Install Python dependencies
echo ""
echo "📦 Installing Python dependencies..."
pip3 install --user pyyaml requests > /dev/null 2>&1 && echo "  ✅ Python packages installed" || echo "  ⚠️ Some packages may have failed to install"

# Check for Ruby (needed for Xcode automation)
echo ""
echo "💎 Checking Ruby..."
if command -v ruby &> /dev/null; then
    RUBY_VERSION=$(ruby --version 2>&1 | awk '{print $2}')
    echo "  ✅ Ruby $RUBY_VERSION found"
    
    # Check for xcodeproj gem
    if gem list xcodeproj -i > /dev/null 2>&1; then
        echo "  ✅ xcodeproj gem installed"
    else
        echo "  📦 Installing xcodeproj gem..."
        gem install xcodeproj --user-install > /dev/null 2>&1 && echo "  ✅ xcodeproj installed" || echo "  ⚠️ Failed to install xcodeproj"
    fi
else
    echo "  ⚠️ Ruby not found. Some Xcode automation features may not work"
fi

# Check for Xcode
echo ""
echo "🔨 Checking Xcode..."
if command -v xcodebuild &> /dev/null; then
    XCODE_VERSION=$(xcodebuild -version | head -1)
    echo "  ✅ $XCODE_VERSION found"
else
    echo "  ⚠️ Xcode command line tools not found"
fi

# Make all scripts executable
echo ""
echo "🔧 Setting permissions..."
find . -name "*.sh" -o -name "*.py" | xargs chmod +x
echo "  ✅ Scripts are now executable"

# Create example configuration
echo ""
echo "⚙️ Creating example configurations..."
mkdir -p deployments/config
cat > deployments/config/example.yaml << EOF
# Example deployment configuration
resource_group: your-dev
location: eastus
services:
  backend-service:
    type: webapp
    runtime: DOTNET|6.0
    sku: B1
  order-service:
    type: container
    image: your-org/order-service
    port: 80
EOF
echo "  ✅ Example config created"

# Create Claude Code integration
echo ""
echo "🔗 Setting up Claude Code integration..."
CLAUDE_SKILLS_DIR="$HOME/.claude/skills"
if [ ! -d "$CLAUDE_SKILLS_DIR" ]; then
    mkdir -p "$CLAUDE_SKILLS_DIR"
    echo "  ✅ Created Claude skills directory"
fi

# Link skills for Claude Code
CURRENT_DIR=$(pwd)
for skill in xcode-project-manager swift-api-generator ios-build-doctor deployment-orchestrator test-suite-generator; do
    if [ -d "$skill" ]; then
        ln -sf "$CURRENT_DIR/$skill" "$CLAUDE_SKILLS_DIR/$skill" 2>/dev/null
        echo "  ✅ Linked $skill"
    fi
done

echo ""
echo "✨ Setup complete!"
echo ""
echo "📚 Quick Start:"
echo "1. Fix Xcode build errors:"
echo "   python3 ios-build-doctor/build_analyzer.py --log build.log"
echo ""
echo "2. Add files to Xcode:"
echo "   python3 xcode-project-manager/file_adder.py --project MyApp.xcodeproj --files NewFile.swift"
echo ""
echo "3. Generate API integration:"
echo "   python3 swift-api-generator/service_generator.py --spec api.yaml"
echo ""
echo "4. Deploy to TestFlight:"
echo "   python3 deployment-orchestrator/ios_deploy.py --target testflight"
echo ""
echo "5. Generate tests:"
echo "   python3 test-suite-generator/unit_test_generator.py --class MyService.swift"
echo ""
echo "📖 See README.md for full documentation"
