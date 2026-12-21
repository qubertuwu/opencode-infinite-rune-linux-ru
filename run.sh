#!/usr/bin/env bash
# OpenCode Infinite (Rune) 2.65.0 (Linux x64, RU) — запуск в изолированной
# песочнице bubblewrap.
#
# Что делает скрипт:
#   1. Создаёт отдельный каталог состояния (по умолчанию
#      ~/.local/share/opencode-infinite-rune-linux-ru/sandbox).
#   2. При первом запуске создаёт config/opencode/service.json со случайным
#      паролем и портом 49774, чтобы не конфликтовать с «настоящим» OpenCode
#      (он слушает 49374).
#   3. Запускает заранее пропатченный (русский интерфейс) opencode-desktop
#      внутри bubblewrap: реальный домашний каталог и каталоги OpenCode не видны,
#      файлы приложения смонтированы только для чтения (/opt/rune-app).
#   4. Если bubblewrap не установлен — откатывается на изоляцию через HOME/XDG.
#
# Переменные окружения:
#   RUNE_RU_STATE    — каталог состояния песочницы
#   RUNE_RU_PORT     — порт managed-сервиса (по умолчанию 49774)
#   RUNE_RU_LANG     — язык интерфейса (по умолчанию ru_RU.UTF-8)
#   RUNE_RU_LANGUAGE — LANGUAGE (по умолчанию ru_RU:ru)
set -euo pipefail

HERE="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
APP="$HERE/app"
APP_BIN="$APP/opencode-desktop"

USER_NAME="$(id -un)"
SANDBOX_HOME="/home/$USER_NAME"
STATE="${RUNE_RU_STATE:-${XDG_DATA_HOME:-$HOME/.local/share}/opencode-infinite-rune-linux-ru}"
SB="$STATE/sandbox"

if [[ ! -x "$APP_BIN" ]]; then
  echo "Rune: не найден исполняемый файл $APP_BIN" >&2
  echo "Распакуйте архив полностью или переустановите пакет." >&2
  exit 1
fi

# Переменные уже запущенного «настоящего» OpenCode не должны просачиваться внутрь
unset OPENCODE OPENCODE_CLIENT OPENCODE_SESSION_ID OPENCODE_TERMINAL AI_AGENT \
  OPENCODE_DISABLE_EMBEDDED_WEB_UI OPENCODE_EXPERIMENTAL_FILEWATCHER \
  OPENCODE_EXPERIMENTAL_ICON_DISCOVERY CHROME_DESKTOP || true

# Окружение графической сессии
export DISPLAY="${DISPLAY:-:0}"
export WAYLAND_DISPLAY="${WAYLAND_DISPLAY:-wayland-1}"
export XDG_RUNTIME_DIR="${XDG_RUNTIME_DIR:-/run/user/$(id -u)}"
export XDG_SESSION_TYPE="${XDG_SESSION_TYPE:-wayland}"
export XDG_CURRENT_DESKTOP="${XDG_CURRENT_DESKTOP:-Hyprland}"

# Русский интерфейс только внутри песочницы — локаль хоста не меняется
LANG_RU="${RUNE_RU_LANG:-ru_RU.UTF-8}"
LANGUAGE_RU="${RUNE_RU_LANGUAGE:-ru_RU:ru}"
export LANG="$LANG_RU"
export LANGUAGE="$LANGUAGE_RU"

# ---- внутри bubblewrap-песочницы ----
if [[ -n "${PORT_SANDBOX_INNER:-}" ]]; then
  exec "$APP_BIN" "$@"
fi

# ---- внешний запуск ----
mkdir -p "$SB"/{home,config,data,state,cache,userdata}
mkdir -p "$SB/config/opencode"

# Отдельный порт managed-сервиса, чтобы не конфликтовать с реальным OpenCode.
# Если порт уже занят (например, настоящим OpenCode или другим экземпляром),
# выбираем следующий свободный.
port_is_free() {
  ! (exec 3<>"/dev/tcp/127.0.0.1/$1") 2>/dev/null
}

SERVICE_JSON="$SB/config/opencode/service.json"
RUNE_PORT="${RUNE_RU_PORT:-49774}"
RUNE_PASS=""
if [[ -f "$SERVICE_JSON" ]]; then
  RUNE_PASS="$(sed -n 's/.*"password"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' "$SERVICE_JSON" | head -n1)"
  saved_port="$(sed -n 's/.*"port"[[:space:]]*:[[:space:]]*\([0-9][0-9]*\).*/\1/p' "$SERVICE_JSON" | head -n1)"
  [[ -n "$saved_port" ]] && RUNE_PORT="$saved_port"
fi
[[ -n "$RUNE_PASS" ]] || RUNE_PASS="$(od -An -N32 -tx1 /dev/urandom | tr -d ' \n')"

if ! port_is_free "$RUNE_PORT"; then
  start_port="$RUNE_PORT"
  for ((p = start_port + 1; p <= start_port + 200; p++)); do
    if port_is_free "$p"; then RUNE_PORT="$p"; break; fi
  done
fi

umask 077
cat > "$SERVICE_JSON" <<EOF
{
  "port": $RUNE_PORT,
  "password": "$RUNE_PASS"
}
EOF
chmod 600 "$SERVICE_JSON"
umask 022

if command -v bwrap >/dev/null 2>&1; then
  RUNTIME_DIR="$XDG_RUNTIME_DIR"
  mkdir -p "$RUNTIME_DIR" 2>/dev/null || true

  BWRAP_ARGS=(
    --ro-bind / /
    --dev-bind /dev /dev
    --proc /proc
    --tmpfs /tmp
    --tmpfs /opt
    # Всё, что приложение видит как /home/<пользователь>, — его приватное дерево
    --bind "$SB/home" "$SANDBOX_HOME"
    --bind "$SB/config" "$SANDBOX_HOME/.config"
    --bind "$SB/data" "$SANDBOX_HOME/.local/share"
    --bind "$SB/state" "$SANDBOX_HOME/.local/state"
    --bind "$SB/cache" "$SANDBOX_HOME/.cache"
    --bind "$SB/userdata" "$SANDBOX_HOME/.desktop-userdata"
    # Файлы приложения монтируются только для чтения
    --ro-bind "$HERE" /opt/rune-ru
    --bind "$RUNTIME_DIR" "$RUNTIME_DIR"
  )
  if [[ -d /tmp/.X11-unix ]]; then
    BWRAP_ARGS+=(--ro-bind /tmp/.X11-unix /tmp/.X11-unix)
  fi

  exec bwrap "${BWRAP_ARGS[@]}" \
    --setenv PORT_SANDBOX_INNER 1 \
    --setenv HOME "$SANDBOX_HOME" \
    --setenv XDG_CONFIG_HOME "$SANDBOX_HOME/.config" \
    --setenv XDG_DATA_HOME "$SANDBOX_HOME/.local/share" \
    --setenv XDG_STATE_HOME "$SANDBOX_HOME/.local/state" \
    --setenv XDG_CACHE_HOME "$SANDBOX_HOME/.cache" \
    --setenv XDG_RUNTIME_DIR "$RUNTIME_DIR" \
    --setenv LANG "$LANG_RU" \
    --setenv LANGUAGE "$LANGUAGE_RU" \
    --chdir "$SANDBOX_HOME" \
    /bin/bash /opt/rune-ru/run.sh "$@"
fi

# ---- запасной вариант, если bubblewrap недоступен: изоляция через HOME/XDG ----
echo "Rune: bubblewrap (bwrap) не найден — используется упрощённая изоляция HOME/XDG." >&2
echo "Для полноценной песочницы установите пакет bubblewrap." >&2
export HOME="$SB/home"
export XDG_CONFIG_HOME="$SB/config"
export XDG_DATA_HOME="$SB/data"
export XDG_STATE_HOME="$SB/state"
export XDG_CACHE_HOME="$SB/cache"
export OPENCODE_DESKTOP_USER_DATA="$SB/userdata"
exec "$APP_BIN" "$@"
