# Alerting Reference

## SLO/SLA Definitions

| Tier | Availability | Max downtime/month | Error budget/month |
|------|-------------|-------------------|-------------------|
| 99.9% | 43.8 min | 43.8 min | 43.2 min |
| 99.5% | 3.6 h | 3.6 h | 3.55 h |
| 99.0% | 7.3 h | 7.3 h | 7.27 h |

Define SLOs in code so they are version-controlled:

```yaml
# slos.yaml
slos:
  - name: api_availability
    description: "Fraction of requests that succeed (non-5xx)"
    sli:
      ratio:
        good_events: http_requests_total{status_code!~"5.."}
        total_events: http_requests_total
    objectives:
      - target: 0.999
        window: 30d
  - name: api_latency_p99
    description: "99th percentile latency under 500ms"
    sli:
      ratio:
        good_events: http_request_duration_seconds_bucket{le="0.5"}
        total_events: http_request_duration_seconds_count
    objectives:
      - target: 0.99
        window: 30d
```

## Alert Rules (Prometheus / Alertmanager)

```yaml
# prometheus/alerts.yaml
groups:
  - name: api_slo
    rules:
      # Error rate — page when error budget burn rate > 14x over 1h (fast burn)
      - alert: HighErrorRateFastBurn
        expr: |
          (
            sum(rate(http_requests_total{status_code=~"5.."}[1h])) /
            sum(rate(http_requests_total[1h]))
          ) > 0.014
        for: 2m
        labels:
          severity: critical
        annotations:
          summary: "Error rate fast burn ({{ $value | humanizePercentage }})"
          runbook: "https://wiki.example.com/runbooks/high-error-rate"

      # Latency p99 > 1s for 5 minutes
      - alert: HighLatencyP99
        expr: |
          histogram_quantile(0.99,
            sum(rate(http_request_duration_seconds_bucket[5m])) by (le, endpoint)
          ) > 1.0
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "p99 latency {{ $value }}s on {{ $labels.endpoint }}"
          runbook: "https://wiki.example.com/runbooks/high-latency"

      # Saturation — CPU > 85% for 10 minutes
      - alert: HighCPUSaturation
        expr: avg(rate(process_cpu_seconds_total[5m])) * 100 > 85
        for: 10m
        labels:
          severity: warning
        annotations:
          summary: "CPU saturation at {{ $value | humanize }}%"
```

## PagerDuty / Slack Integration Patterns

```yaml
# alertmanager/config.yaml
global:
  resolve_timeout: 5m

route:
  group_by: ["alertname", "severity"]
  group_wait: 30s
  group_interval: 5m
  repeat_interval: 12h
  receiver: slack-default
  routes:
    - match:
        severity: critical
      receiver: pagerduty-critical
      continue: true  # also send to Slack

receivers:
  - name: slack-default
    slack_configs:
      - api_url: "{{ env \"SLACK_WEBHOOK_URL\" }}"
        channel: "#alerts"
        title: "[{{ .Status | toUpper }}] {{ .GroupLabels.alertname }}"
        text: "{{ range .Alerts }}{{ .Annotations.summary }}\n{{ end }}"
        send_resolved: true

  - name: pagerduty-critical
    pagerduty_configs:
      - routing_key: "{{ env \"PAGERDUTY_ROUTING_KEY\" }}"
        description: "{{ .GroupLabels.alertname }}: {{ (index .Alerts 0).Annotations.summary }}"
        links:
          - href: "{{ (index .Alerts 0).Annotations.runbook }}"
            text: "Runbook"
```

## Runbook Template

```markdown
# Runbook: [AlertName]

## Overview
One-sentence description of what the alert means.

## Impact
- Who is affected?
- What functionality is degraded?

## Diagnosis Steps
1. Check dashboard: [link]
2. Check recent deploys: `kubectl rollout history deploy/api`
3. Check error logs: `kubectl logs -l app=api --since=15m | grep ERROR`
4. Check DB connection pool: [Grafana panel link]

## Mitigation
### If caused by bad deploy
```bash
kubectl rollout undo deploy/api
```

### If caused by DB overload
- Reduce connection pool: set `DB_POOL_SIZE=5` and restart
- Enable read replica routing for read-heavy queries

## Escalation
- Tier 1: On-call engineer (PagerDuty)
- Tier 2: Team lead — if unresolved after 30 min
- Tier 3: CTO — if P0 customer impact

## Post-Incident
File a blameless post-mortem within 48h using the template at [link].
```
