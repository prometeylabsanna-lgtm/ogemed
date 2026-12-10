#!/usr/bin/env bash
# Deploy OGEMED on Droplet: free 80/443 → build → up → healthz.
# Usage (from /var/www/ogemed):
#   bash deploy/docker/deploy.sh           # HTTPS, якщо є Let's Encrypt; інакше HTTP
#   bash deploy/docker/deploy.sh --prod    # завжди HTTPS
#   bash deploy/docker/deploy.sh --http    # лише :80; заборонено, якщо вже є Let's Encrypt
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"

has_tls_certs() {
  [[ -f /etc/letsencrypt/live/oge.in.ua/fullchain.pem ]] \
    && [[ -f /etc/letsencrypt/live/oge.in.ua/privkey.pem ]]
}

MODE="${1:-}"
USE_PROD=0
if [[ "$MODE" == "--prod" ]]; then
  USE_PROD=1
elif [[ "$MODE" == "--http" ]]; then
  USE_PROD=0
elif has_tls_certs; then
  USE_PROD=1
  echo "==> Знайдено Let's Encrypt — деплой HTTPS (як --prod)"
fi

if [[ "$USE_PROD" -eq 0 ]] && has_tls_certs; then
  echo "FATAL: сертифікати HTTPS є. Деплой без --prod знімає порт 443 → ERR_CONNECTION_REFUSED."
  echo "Запустіть: bash deploy/docker/deploy.sh --prod"
  echo "Лише HTTP (свідомо): bash deploy/docker/deploy.sh --http"
  exit 1
fi

COMPOSE=(docker compose -f docker-compose.yml)
if [[ "$USE_PROD" -eq 1 ]]; then
  COMPOSE=(docker compose -f docker-compose.yml -f docker-compose.prod.yml)
fi

free_host_ports() {
  echo "==> Freeing host ports 80/443 (bare-metal nginx/gunicorn)"
  systemctl stop nginx 2>/dev/null || true
  systemctl disable nginx 2>/dev/null || true
  systemctl stop 'gunicorn-*' 2>/dev/null || true
  systemctl disable 'gunicorn-*' 2>/dev/null || true
  systemctl stop ogemed 2>/dev/null || true
  systemctl disable ogemed 2>/dev/null || true
  # Не вбивати docker-proxy на :80/:443 — інакше HTTPS падає, поки nginx не recreate
}

healthz_ok() {
  if "${COMPOSE[@]}" exec -T web python -c \
    "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/healthz/', timeout=5)" \
    >/dev/null 2>&1; then
    return 0
  fi
  local code
  code="$(curl -s -o /dev/null -w "%{http_code}" --max-time 3 http://127.0.0.1/healthz/ || true)"
  if [[ "$code" == "200" || "$code" == "301" || "$code" == "302" ]]; then
    return 0
  fi
  if curl -sfk --max-time 3 -H "Host: oge.in.ua" "https://127.0.0.1/healthz/" >/dev/null 2>&1; then
    return 0
  fi
  return 1
}

echo "==> Project: $ROOT"
free_host_ports

if [[ ! -f .env ]]; then
  echo "FATAL: .env missing. cp .env.docker.example .env && nano .env"
  exit 1
fi

if grep -qE 'ALLOWED_HOSTS=.*DROPLET_IP' .env 2>/dev/null; then
  echo "FATAL: .env still has literal DROPLET_IP — replace with real IPv4"
  exit 1
fi

echo "==> Building web image"
"${COMPOSE[@]}" build web

echo "==> Pre-deploy guard (pyflakes undefined names + manage.py check у новому образі)"
if ! COMPOSE_FILES="${COMPOSE[*]:2}" bash "$ROOT/scripts/predeploy_check.sh" pre; then
  echo "FATAL: pre-deploy guard не пройдено — деплой зупинено ДО заміни контейнерів"
  exit 1
fi

echo "==> Starting stack"
set +e
"${COMPOSE[@]}" up -d
_up_rc=$?
set -e
if [[ $_up_rc -ne 0 ]]; then
  echo "WARN: first up exited ${_up_rc} — waiting for health, then retry"
fi

echo "==> Waiting for /healthz/"
_ok=0
for i in $(seq 1 60); do
  if healthz_ok; then
    _ok=1
    break
  fi
  sleep 3
done

"${COMPOSE[@]}" up -d
echo "==> Reload nginx (gzip/http2 з bind-mount)"
"${COMPOSE[@]}" exec -T nginx nginx -s reload \
  || "${COMPOSE[@]}" up -d --force-recreate nginx

echo "==> Inventory"
for svc in db web nginx; do
  if "${COMPOSE[@]}" ps --status running --services 2>/dev/null | grep -qx "$svc" \
    || "${COMPOSE[@]}" ps 2>/dev/null | grep -E "[[:space:]]${svc}[[:space:]]" | grep -Eqi 'Up|running|healthy'; then
    echo "  OK: $svc"
  else
    echo "  CHECK: $svc (див. docker compose ps)"
  fi
done

"${COMPOSE[@]}" ps

if [[ "$USE_PROD" -eq 1 ]]; then
  if ! "${COMPOSE[@]}" ps nginx 2>/dev/null | grep -q '443'; then
    echo "FATAL: nginx без порту 443 — HTTPS мертвий. Перевір docker-compose.prod.yml"
    exit 1
  fi
  echo "==> nginx слухає :80 і :443"
fi

if [[ $_ok -eq 1 ]] || healthz_ok; then
  echo "==> healthz OK"
else
  echo "==> healthz not ready yet — logs:"
  "${COMPOSE[@]}" logs --tail=40 web nginx
  exit 1
fi

echo "==> Post-deploy smoke (ключові URL)"
if ! COMPOSE_FILES="${COMPOSE[*]:2}" bash "$ROOT/scripts/predeploy_check.sh" post; then
  echo "FATAL: smoke після деплою не пройдено — перевір сайт і логи web"
  exit 1
fi

echo "==> Deploy finished"
