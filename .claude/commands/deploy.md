---
name: deploy
description: >
  Deploy application to target environment.
  Use for: production deployments, staging updates, infrastructure changes.
  Triggers: deploy, ship, release, push to prod.
---

# Deploy Command

Guided deployment workflow with safety checks.

## Usage
```
/deploy [environment] [--dry-run]
```

## Environments
- `staging` - Pre-production testing
- `production` - Live environment (requires confirmation)
- `preview` - Ephemeral preview environment

## Pre-Deploy Checklist

### Automatic Checks
```bash
# 1. Tests pass
npm test || pytest

# 2. No uncommitted changes
git status --porcelain

# 3. On correct branch
git branch --show-current  # main/master for prod

# 4. Dependencies locked
# package-lock.json or poetry.lock exists and committed

# 5. Environment variables set
# Check .env.example vs actual env
```

### Manual Verification
- [ ] CHANGELOG updated
- [ ] Version bumped (if applicable)
- [ ] Breaking changes documented
- [ ] Rollback plan ready

## Deployment Steps

### Docker Compose
```bash
# Build
docker compose -f docker-compose.prod.yml build

# Deploy with zero downtime
docker compose -f docker-compose.prod.yml up -d --no-deps --build app

# Verify
docker compose -f docker-compose.prod.yml ps
docker compose -f docker-compose.prod.yml logs --tail=50 app
```

### Kubernetes
```bash
# Apply manifests
kubectl apply -f k8s/

# Check rollout
kubectl rollout status deployment/app

# Verify pods
kubectl get pods -l app=myapp
```

### Serverless (Vercel/Netlify)
```bash
# Preview
vercel --preview

# Production
vercel --prod
```

## Rollback

### Quick Rollback
```bash
# Docker
docker compose -f docker-compose.prod.yml down
docker compose -f docker-compose.prod.yml up -d --no-build

# Kubernetes
kubectl rollout undo deployment/app

# Git-based
git revert HEAD
git push origin main
```

## Post-Deploy

1. **Verify health endpoints**
   ```bash
   curl -s https://app.example.com/health | jq
   ```

2. **Check logs for errors**
   ```bash
   docker compose logs --tail=100 app | grep -i error
   ```

3. **Run smoke tests**
   ```bash
   npm run test:e2e:smoke
   ```

4. **Monitor metrics**
   - Response times
   - Error rates
   - Resource usage

## Safety Rails

<important if="deploying to production">
PRODUCTION DEPLOY:
- Requires explicit confirmation
- Must be on main/master branch
- All tests must pass
- No uncommitted changes
- Consider deploying to staging first
</important>
