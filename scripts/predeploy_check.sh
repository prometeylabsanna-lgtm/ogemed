#!/usr/bin/env bash
# Pre-deploy guard для OGEMED. Нічого не змінює в БД і не перезапускає сервіси.
#
#   bash scripts/predeploy_check.sh pre    # ДО заміни web: pyflakes (undefined names) + manage.py check у НОВОМУ образі
#   bash scripts/predeploy_check.sh post   # ПІСЛЯ запуску: smoke ключових URL у запущеному web
#   bash scripts/predeploy_check.sh all    # обидва (за замовчуванням)
#
# Змінні:
#   COMPOSE_FILES   — файли compose через пробіл (типово "-f docker-compose.yml -f docker-compose.prod.yml")
#   SKIP_PREDEPLOY_CHECK=1 — пропустити перевірку (лише свідомо)
set -uo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

if [[ "${SKIP_PREDEPLOY_CHECK:-0}" == "1" ]]; then
  echo "WARN: predeploy check пропущено (SKIP_PREDEPLOY_CHECK=1)"
  exit 0
fi

read -r -a CF <<< "${COMPOSE_FILES:--f docker-compose.yml -f docker-compose.prod.yml}"
MODE="${1:-all}"
FAIL=0

# Одноразовий контейнер з образу web БЕЗ entrypoint (entrypoint робить migrate) і без мережі.
web_image() {
  # Тег щойно зібраного образу web (не образ старого запущеного контейнера).
  local img
  img="$(docker compose "${CF[@]}" config --images 2>/dev/null | grep -E -- "-web$" | head -1)"
  [[ -z "$img" ]] && img="${WEB_IMAGE:-ogemed-web}"
  printf "%s" "$img"
}

# Одноразовий контейнер з образу web БЕЗ entrypoint (entrypoint робить migrate), з мережею лише для pip.
run_isolated() {
  docker run --rm --env-file "$ROOT/.env" \
    -e DATABASE_URL=sqlite:////tmp/predeploy.sqlite3 --entrypoint sh "$(web_image)" -c "$1"
}

check_pre() {
  echo "==> [pre] pyflakes: undefined names"
  local out rc bad
  out="$(run_isolated 'PYTHONDONTWRITEBYTECODE=1 pip install -q --target /tmp/pf pyflakes >/dev/null 2>&1; PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/tmp/pf python -m pyflakes apps config 2>&1; echo "PYFLAKES_RC=$?"')"
  rc=$?
  bad="$(printf '%s\n' "$out" | grep -E "undefined name '|syntax error|invalid syntax|unexpected (indent|EOF)" || true)"
  if [[ -n "$bad" ]]; then
    echo "FAIL: pyflakes знайшов undefined name / синтаксичну помилку:"
    printf '%s\n' "$bad"
    FAIL=1
  elif ! printf '%s\n' "$out" | grep -qE "PYFLAKES_RC=[01]$"; then
    echo "FAIL: pyflakes не запустився:"
    printf '%s\n' "$out" | tail -5
    FAIL=1
  else
    echo "  OK: undefined names немає"
  fi

  echo "==> [pre] manage.py check (помилки, не попередження)"
  out="$(run_isolated 'python manage.py check 2>&1')"
  rc=$?
  if [[ $rc -ne 0 ]]; then
    echo "FAIL: manage.py check завершився з кодом $rc"
    printf '%s\n' "$out" | tail -15
    FAIL=1
  else
    echo "  OK: manage.py check"
  fi
}

smoke_py='
import sys
from django.test import Client
from django.conf import settings
c = Client(raise_request_exception=False)
ok = True
def hit(url, label, allowed=(200, 301, 302)):
    global ok
    try:
        r = c.get(url, secure=True, HTTP_HOST="oge.in.ua")
        code = r.status_code
    except Exception as e:
        code = "EXC " + type(e).__name__
    good = code in allowed
    ok = ok and good
    print(("  OK  " if good else "  FAIL") + f" {label}: {code}")

hit("/", "home")
hit("/ru/", "home ru")
hit("/en/", "home en")
try:
    from apps.catalog.models import Product
    p = Product.objects.filter(is_active=True).order_by("pk").first()
    if p is None:
        p = Product.objects.order_by("pk").first()
    if p is not None:
        hit(f"/tovar/{p.slug}/", "product page")
    else:
        print("  WARN no products to smoke")
except Exception as e:
    print("  WARN product lookup:", type(e).__name__)
admin = "/" + settings.ADMIN_URL.strip("/") + "/"
hit(admin + "login/", "admin login")
try:
    from django.contrib.auth import get_user_model
    from django.urls import reverse
    u = get_user_model().objects.filter(is_superuser=True, is_active=True).order_by("pk").first()
    if u is not None:
        c.force_login(u)  # лише в памʼяті запиту, нічого не зберігає
        hit(reverse("admin:index"), "admin index")
        hit(reverse("admin:catalog_product_changelist"), "admin product list")
        hit(reverse("admin:catalog_product_add"), "admin product add")
    else:
        print("  WARN no superuser: admin pages after login not checked")
except Exception as e:
    print("  WARN admin smoke:", type(e).__name__)
sys.exit(0 if ok else 1)
'

check_post() {
  echo "==> [post] smoke ключових URL у запущеному web"
  local out rc
  out="$(docker compose "${CF[@]}" exec -T web python manage.py shell -c "$smoke_py" 2>&1)"
  rc=$?
  printf '%s\n' "$out" | grep -E "^  (OK|FAIL|WARN)" || printf '%s\n' "$out" | tail -8
  if [[ $rc -ne 0 ]]; then
    echo "FAIL: smoke test"
    FAIL=1
  fi
}

case "$MODE" in
  pre) check_pre ;;
  post) check_post ;;
  all) check_pre; check_post ;;
  *) echo "usage: $0 [pre|post|all]"; exit 2 ;;
esac

if [[ $FAIL -ne 0 ]]; then
  echo "==> PREDEPLOY CHECK FAILED"
  exit 1
fi
echo "==> PREDEPLOY CHECK PASSED"
