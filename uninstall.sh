#!/usr/bin/env bash
# Удаление OpenCode Infinite (Rune) RU, установленной через install.sh.
#
#   ./uninstall.sh               удалить программу и ярлык
#   ./uninstall.sh --purge       также удалить песочницу с данными и настройками
set -euo pipefail

NAME="opencode-infinite-rune-linux-ru"
APP_ID="opencode-infinite-rune-ru"
ENTRY_NAME="opencode-infinite-rune-ru"
ICON_NAME="opencode-infinite-rune"

PREFIX="${PREFIX:-$HOME/.local}"
PREFIX="${PREFIX%/}"
DEST="$PREFIX/opt/$NAME"
BIN="$PREFIX/bin/$APP_ID"
APPS_DIR="${XDG_DATA_HOME:-$HOME/.local/share}/applications"
ICONS_DIR="${XDG_DATA_HOME:-$HOME/.local/share}/icons/hicolor/256x256/apps"
STATE_DIR="${RUNE_RU_STATE:-${XDG_DATA_HOME:-$HOME/.local/share}/$NAME}"

# Сначала останавливаем песочницу, если она запущена
if [[ -x "$DEST/stop.sh" ]]; then
  "$DEST/stop.sh" >/dev/null 2>&1 || true
fi

echo "Удаляю $DEST"
rm -rf "$DEST"
rm -f "$BIN" "$APPS_DIR/$ENTRY_NAME.desktop" "$ICONS_DIR/$ICON_NAME.png"

command -v update-desktop-database >/dev/null 2>&1 && \
  update-desktop-database "$APPS_DIR" 2>/dev/null || true
command -v gtk-update-icon-cache >/dev/null 2>&1 && \
  gtk-update-icon-cache -q -t -f "$(dirname "$(dirname "$ICONS_DIR")")" 2>/dev/null || true

if [[ "${1:-}" == "--purge" ]]; then
  echo "Удаляю данные песочницы: $STATE_DIR"
  rm -rf "$STATE_DIR"
  echo "Готово, следов не осталось."
else
  echo "Программа удалена."
  if [[ -d "$STATE_DIR" ]]; then
    echo
    echo "Данные и настройки сохранены в:"
    echo "  $STATE_DIR"
    echo "Удалить и их: ./uninstall.sh --purge"
  fi
fi
