#!/bin/bash
# Install Git hooks for automatic skill execution

PROJECT_ROOT="$(dirname "$(dirname "$0")")"
GIT_HOOKS_DIR="$PROJECT_ROOT/.git/hooks"
SKILLS_DIR="$PROJECT_ROOT/.claude-skills"

echo "🪝 Installing Git hooks for Claude Skills..."

# Create hooks directory if it doesn't exist
mkdir -p "$GIT_HOOKS_DIR"

# Pre-commit hook: Check for build issues before committing
cat > "$GIT_HOOKS_DIR/pre-commit" << 'EOF'
#!/bin/bash
# Claude Skills pre-commit hook

# Check if there are any Swift files being committed
if git diff --cached --name-only | grep -q "\.swift$"; then
    echo "🔍 Running build check before commit..."
    
    # Try to build and capture output
    cd apps/your-ios-app
    xcodebuild -project YourApp.xcodeproj -scheme YourApp -destination 'platform=iOS Simulator,name=iPhone 16 Pro' build 2>&1 > ../../build.log
    
    if [ $? -ne 0 ]; then
        echo "❌ Build failed. Running iOS Build Doctor..."
        cd ../..
        .claude-skills/ios-build-doctor/build_analyzer.py --log build.log --project apps/your-ios-app/YourApp.xcodeproj
        echo ""
        echo "Fix the build errors and try committing again."
        exit 1
    fi
    
    echo "✅ Build check passed"
fi
EOF

# Post-commit hook: Generate tests for new service files
cat > "$GIT_HOOKS_DIR/post-commit" << 'EOF'
#!/bin/bash
# Claude Skills post-commit hook

# Check for new service files without tests
git diff-tree --no-commit-id --name-only -r HEAD | grep "Services/.*\.swift$" | while read -r file; do
    if [[ ! "$file" =~ "Tests.swift$" ]]; then
        base_name=$(basename "$file" .swift)
        test_file="apps/your-ios-app/YourAppTests/Services/${base_name}Tests.swift"
        
        if [ ! -f "$test_file" ]; then
            echo "🧪 Generating tests for $base_name..."
            .claude-skills/test-suite-generator/unit_test_generator.py --class "$file" --output "apps/your-ios-app/YourAppTests/Services/"
            
            # Stage the generated test file
            git add "$test_file" 2>/dev/null
            
            # Amend the commit to include tests
            if [ -f "$test_file" ]; then
                git commit --amend --no-edit --no-verify
                echo "✅ Added generated tests to commit"
            fi
        fi
    fi
done
EOF

# Pre-push hook: Run deployment checks
cat > "$GIT_HOOKS_DIR/pre-push" << 'EOF'
#!/bin/bash
# Claude Skills pre-push hook

current_branch=$(git symbolic-ref HEAD 2>/dev/null | cut -d"/" -f 3)

# Auto-deploy to staging on push to develop
if [ "$current_branch" = "develop" ]; then
    echo "🚀 Deploying to staging..."
    echo "staging" > .deploy-trigger
    .claude-skills/auto-skills.sh
fi

# Reminder for production deployment
if [ "$current_branch" = "main" ]; then
    echo "📦 Ready for production deployment!"
    echo "Run: echo 'production' > .deploy-trigger && .claude-skills/auto-skills.sh"
fi
EOF

# Make hooks executable
chmod +x "$GIT_HOOKS_DIR/pre-commit"
chmod +x "$GIT_HOOKS_DIR/post-commit"
chmod +x "$GIT_HOOKS_DIR/pre-push"

echo "✅ Git hooks installed successfully!"
echo ""
echo "Hooks installed:"
echo "  • pre-commit: Runs build check and auto-fixes errors"
echo "  • post-commit: Generates tests for new service files"
echo "  • pre-push: Auto-deploys to staging on develop branch"
