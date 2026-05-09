#!/usr/bin/env bash
# start.sh — Launches all AI-Observability services locally (no Docker required).
#
# Usage:
#   chmod +x start.sh
#   ./start.sh          # start everything
#   ./start.sh --stop   # kill all background services

set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LOG_DIR="$REPO_ROOT/.logs"
PID_FILE="$REPO_ROOT/.service_pids"

mkdir -p "$LOG_DIR"

stop_services() {
  echo "Stopping AI-Observability services..."
  if [[ -f "$PID_FILE" ]]; then
    while IFS= read -r pid; do
      kill "$pid" 2>/dev/null && echo "  Stopped PID $pid" || true
    done < "$PID_FILE"
    rm -f "$PID_FILE"
  fi
  echo "All services stopped."
  exit 0
}

if [[ "${1:-}" == "--stop" ]]; then
  stop_services
fi

echo "=============================================="
echo "  AI Observability Proxy Gateway — Local Run  "
echo "=============================================="
echo ""

# ── Python microservices ──────────────────────────────────────────────────────

start_python_service() {
  local name=$1
  local module=$2
  local port=$3
  local env_var=$4

  echo "▶  Starting $name on port $port..."
  env PYTHONPATH="$REPO_ROOT" "$env_var=$port" \
    python3 -m "$module" \
    > "$LOG_DIR/$name.log" 2>&1 &
  echo $! >> "$PID_FILE"
  sleep 0.5  # give Flask a moment to bind
}

start_python_service "dlp-engine"        "src.dlp_engine.service"        5001 DLP_PORT
start_python_service "validation-agent"  "src.validation_agent.service"  5002 VALIDATION_PORT
start_python_service "agency-controller" "src.agency_controller.service" 5003 AGENCY_PORT
start_python_service "telemetry-crawler" "src.telemetry_crawler.service" 5004 TELEMETRY_PORT

# Wait for all Python services to be healthy
echo ""
echo "⏳ Waiting for Python services to be ready..."
services=("5001" "5002" "5003" "5004")
for port in "${services[@]}"; do
  for i in $(seq 1 20); do
    if curl -sf "http://localhost:$port/health" > /dev/null 2>&1; then
      echo "  ✓ Port $port healthy"
      break
    fi
    sleep 0.5
    if [[ $i -eq 20 ]]; then
      echo "  ✗ Service on port $port failed to start. Check .logs/"
    fi
  done
done

# ── Go Proxy Gateway ──────────────────────────────────────────────────────────

echo ""
echo "▶  Building Go proxy gateway..."
cd "$REPO_ROOT"
go build -o .build/proxy-gateway ./cmd/proxy-gateway 2>&1

echo "▶  Starting proxy-gateway on port 8080..."
.build/proxy-gateway \
  -config configs/routing_rules.yaml \
  -port 8080 \
  > "$LOG_DIR/proxy-gateway.log" 2>&1 &
echo $! >> "$PID_FILE"

sleep 1

# ── Health summary ────────────────────────────────────────────────────────────

echo ""
echo "=============================================="
echo "  Service Health Summary"
echo "=============================================="
printf "  %-25s %s\n" "Service" "Status"
printf "  %-25s %s\n" "-------" "------"
for svc_port in "dlp-engine:5001" "validation-agent:5002" "agency-controller:5003" "telemetry-crawler:5004" "proxy-gateway:8080"; do
  name="${svc_port%%:*}"
  port="${svc_port##*:}"
  if curl -sf "http://localhost:$port/health" > /dev/null 2>&1; then
    printf "  %-25s ✓ OK\n" "$name"
  else
    printf "  %-25s ✗ DOWN\n" "$name"
  fi
done

echo ""
echo "  Proxy gateway:   http://localhost:8080/proxy"
echo "  Health probe:    http://localhost:8080/health"
echo "  Deep readiness:  http://localhost:8080/health/inspect"
echo "  Telemetry log:   http://localhost:5004/events"
echo ""
echo "  Logs: $LOG_DIR/"
echo "  Stop: ./start.sh --stop"
echo "=============================================="
