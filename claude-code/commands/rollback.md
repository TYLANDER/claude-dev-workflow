# Rollback Deployment

Quickly rollback to a previous production deployment on Vercel.

## Pre-computed Context

```bash
vercel whoami 2>/dev/null || echo "Not logged in"
git branch --show-current
```

## Instructions

This command helps you rollback to a previous deployment when issues are found
in production.

### Step 1: List Recent Deployments

```bash
# List recent production deployments
vercel list --prod --scope your-org 2>/dev/null | head -15
```

### Step 2: Identify the Deployment to Rollback To

Present the user with recent deployments and ask which one to rollback to:

| #   | Deployment | Age    | Commit | Status   |
| --- | ---------- | ------ | ------ | -------- |
| 1   | [url]      | [time] | [sha]  | [status] |
| 2   | [url]      | [time] | [sha]  | [status] |
| 3   | [url]      | [time] | [sha]  | [status] |

Ask: "Which deployment would you like to rollback to? (Enter number or
deployment URL)"

### Step 3: Confirm Rollback

Before executing, confirm with the user:

```
⚠️  ROLLBACK CONFIRMATION

You are about to rollback production to:
  Deployment: [deployment-url]
  Commit: [sha]
  Created: [timestamp]

This will:
- Instantly route all production traffic to this deployment
- The current production deployment will remain available

Proceed? (y/n)
```

### Step 4: Execute Rollback

```bash
# Rollback to the specified deployment
vercel rollback [deployment-url] --scope your-org

# Or promote a specific deployment to production
vercel promote [deployment-url] --scope your-org
```

### Step 5: Verify Rollback

```bash
# Verify the rollback was successful
vercel list --prod --scope your-org | head -5

# Run a quick health check
curl -s -o /dev/null -w "%{http_code}" https://your-org.vercel.app/api/health
```

## Output

```
## Rollback Complete

Previous Production: [old-url]
New Production: [new-url]

Health Check: [status code]

### Next Steps
1. Monitor error rates in your observability tool
2. Notify team of the rollback
3. Create an incident report if needed
4. Fix the issue and redeploy when ready
```

## Rollback by App

To rollback a specific app:

```bash
# web-app
vercel rollback [deployment-url] --scope your-org

# admin-app
cd apps/admin-app && vercel rollback [deployment-url]

# dashboard-app
cd apps/dashboard-app && vercel rollback [deployment-url]
```

## Emergency Rollback

For critical issues, use instant rollback:

```bash
# Instant rollback to the previous production deployment
vercel rollback --scope your-org
```

## When to Use

- Production deployment has critical bugs
- Performance degradation after deploy
- Breaking changes affecting users
- Failed health checks in production

## Notes

- Rollback is instant - no rebuild required
- Previous deployments are preserved by Vercel
- Consider creating a hotfix branch after rollback
- Always communicate rollbacks to the team
