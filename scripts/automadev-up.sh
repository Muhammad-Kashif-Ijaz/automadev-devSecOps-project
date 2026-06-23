#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TIMEOUT_SECONDS="${TIMEOUT_SECONDS:-240}"
OPEN_BROWSER="${OPEN_BROWSER:-false}"
SKIP_BUILD="${SKIP_BUILD:-false}"

cd "$ROOT"
mkdir -p generated/setup

step() {
  printf "\n==> %s\n" "$1"
}

wait_http_ready() {
  local name="$1"
  local url="$2"
  local started
  started="$(date +%s)"

  while [ "$(( $(date +%s) - started ))" -lt "$TIMEOUT_SECONDS" ]; do
    if curl -fsS "$url" >/dev/null 2>&1; then
      printf "READY  %s -> %s\n" "$name" "$url"
      return 0
    fi
    sleep 3
  done

  printf "WAIT   %s did not become ready before timeout -> %s\n" "$name" "$url"
  return 1
}

step "Automadev one-command preflight"

if ! command -v docker >/dev/null 2>&1; then
  echo "Docker was not found. Install Docker Desktop or Docker Engine and try again."
  exit 1
fi

if ! docker info >/dev/null 2>&1; then
  echo "Docker is installed but not running. Start Docker and try again."
  exit 1
fi

if [ ! -f .env ]; then
  cp .env.example .env
  echo "Created .env from .env.example"
fi

step "Starting Automadev platform"

if [ "$SKIP_BUILD" = "true" ]; then
  docker compose up -d
else
  docker compose up --build -d
fi

step "Waiting for services"

ready=0
total=5
wait_http_ready "Developer Portal" "http://localhost:3000" && ready=$((ready + 1)) || true
wait_http_ready "Automadev API" "http://localhost:8000/healthz" && ready=$((ready + 1)) || true
wait_http_ready "Prometheus" "http://localhost:9090/-/ready" && ready=$((ready + 1)) || true
wait_http_ready "Grafana" "http://localhost:3001/api/health" && ready=$((ready + 1)) || true
wait_http_ready "Loki" "http://localhost:3100/ready" && ready=$((ready + 1)) || true

score="$(awk "BEGIN { printf \"%.2f\", ($ready/$total)*100 }")"
cat > generated/setup/status.json <<JSON
{
  "generated_at": "$(date -u +"%Y-%m-%dT%H:%M:%SZ")",
  "ready_services": $ready,
  "total_services": $total,
  "readiness_score": $score,
  "urls": {
    "portal": "http://localhost:3000",
    "api_docs": "http://localhost:8000/docs",
    "grafana": "http://localhost:3001",
    "prometheus": "http://localhost:9090",
    "loki": "http://localhost:3100"
  }
}
JSON

step "Automadev readiness report"
echo "Readiness score: $score% ($ready/$total services ready)"
echo "Portal:     http://localhost:3000"
echo "API docs:   http://localhost:8000/docs"
echo "Grafana:    http://localhost:3001"
echo "Prometheus: http://localhost:9090"
echo "Loki:       http://localhost:3100"
echo "Status:     generated/setup/status.json"

if [ "$OPEN_BROWSER" = "true" ]; then
  if command -v xdg-open >/dev/null 2>&1; then
    xdg-open http://localhost:3000 >/dev/null 2>&1 || true
  elif command -v open >/dev/null 2>&1; then
    open http://localhost:3000 >/dev/null 2>&1 || true
  fi
fi
