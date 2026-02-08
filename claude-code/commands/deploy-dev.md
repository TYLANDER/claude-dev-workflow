# Build and Deploy to Dev

## Pre-computed Context
```bash
git branch --show-current
git status --short
echo "---"
echo "Last deploy commit:"
git log --oneline -1
```

## Instructions

1. **Pre-flight checks:**
   - Warn if there are uncommitted changes
   - Warn if not on a feature branch

2. **Build all packages:**
   ```bash
   npm run build
   ```
   - If build fails, report errors and stop

3. **Deploy to dev environment:**
   ```bash
   npm run deploy:dev
   ```

4. **Verify deployment:**
   - Run health checks if available
   - Report deployment URLs:
     - Web ordering: https://dev.your-domain.com
     - Order management: https://dev.your-domain.com
     - API Gateway: https://dev.your-domain.com

5. **Report status:**
   - Build duration
   - Deploy duration
   - Any warnings or issues
