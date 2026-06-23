#!/usr/bin/env bash
set -euo pipefail

ready=0
total=5

check() {
  local name="$1"
  local url="$2"
  if curl -fsS --max-time 5 "$url" >/dev/null 2>&1; then
    echo "READY  $name"
    ready=$((ready + 1))
  else
    echo "DOWN   $name"
  fi
}

check "Developer Portal" "http://localhost:3000"
check "Automadev API" "http://localhost:8000/healthz"
check "Prometheus" "http://localhost:9090/-/ready"
check "Grafana" "http://localhost:3001/api/health"
check "Loki" "http://localhost:3100/ready"

score="$(awk "BEGIN { printf \"%.2f\", ($ready/$total)*100 }")"
echo "Readiness score: $score% ($ready/$total)"

[ "$ready" -eq "$total" ]
