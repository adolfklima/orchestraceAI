# Docker Security Hardening

## Non-Root User

```dockerfile
RUN addgroup --system app && adduser --system --ingroup app app
RUN chown -R app:app /app
USER app
```

## Read-Only Filesystem

```yaml
services:
  api:
    read_only: true
    tmpfs:
      - /tmp
```

## Resource Limits

```yaml
services:
  api:
    deploy:
      resources:
        limits:
          cpus: "1.0"
          memory: 512M
        reservations:
          memory: 256M
```

## Security Scanning

```bash
# Scan image for vulnerabilities
docker scout cves myimage:latest

# Trivy scan
trivy image myimage:latest

# Grype scan
grype myimage:latest
```

## Hardening Checklist

- [ ] Non-root user
- [ ] Minimal base image (slim/alpine/distroless)
- [ ] No secrets in image layers
- [ ] Read-only filesystem where possible
- [ ] Resource limits set
- [ ] Health check configured
- [ ] Specific image tags (never `latest` in production)
- [ ] `.dockerignore` configured
- [ ] No unnecessary packages installed
- [ ] Image scanned for CVEs
