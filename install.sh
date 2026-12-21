#!/usr/bin/env bash
# Установка OpenCode Infinite (Rune) RU без root — в ~/.local.
#
#   ./install.sh                 установить в ~/.local (или $PREFIX)
#   PREFIX=/opt ./install.sh     установить в другой префикс
#   ./install.sh --uninstall     удалить программу (данные остаются)
#
# Скрипт ставит программу в <prefix>/opt/<name>, создаёт команду в
# <prefix>/bin и ярлык в меню приложений. Системные пакеты (.deb/.rpm/...) для
# этого не нужны.
set -euo pipefail

NAME="opencode-infinite-rune-linux-ru"
APP_ID="opencode-infinite-rune-ru"
VERSION="2.65.0"
ENTRY_NAME="opencode-infinite-rune-ru"
ICON_NAME="opencode-infinite-rune"

HERE="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
PREFIX="${PREFIX:-$HOME/.local}"
PREFIX="${PREFIX%/}"
DEST="$PREFIX/opt/$NAME"
BIN_DIR="$PREFIX/bin"
APPS_DIR="${XDG_DATA_HOME:-$HOME/.local/share}/applications"
ICONS_DIR="${XDG_DATA_HOME:-$HOME/.local/share}/icons/hicolor/256x256/apps"
STATE_DIR="${RUNE_RU_STATE:-${XDG_DATA_HOME:-$HOME/.local/share}/$NAME}"

usage() {
  sed -n '2,10p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'
}

do_uninstall() {
  echo "Удаляю $DEST"
  rm -rf "$DEST"
  rm -f "$BIN_DIR/$APP_ID"
  rm -f "$APPS_DIR/$ENTRY_NAME.desktop"
  rm -f "$ICONS_DIR/$ICON_NAME.png"
  command -v update-desktop-database >/dev/null 2>&1 && \
    update-desktop-database "$APPS_DIR" 2>/dev/null || true
  command -v gtk-update-icon-cache >/dev/null 2>&1 && \
    gtk-update-icon-cache -q -t -f "$(dirname "$(dirname "$ICONS_DIR")")" 2>/dev/null || true
  echo "Программа удалена."
  if [[ -d "$STATE_DIR" ]]; then
    echo
    echo "Данные и настройки остались в:"
    echo "  $STATE_DIR"
    echo "Удалить их вручную: rm -rf \"$STATE_DIR\""
  fi
}

case "${1:-}" in
  -h|--help) usage; exit 0 ;;
  --uninstall|uninstall) do_uninstall; exit 0 ;;
  "") ;;
  *) echo "Неизвестный параметр: $1" >&2; usage >&2; exit 2 ;;
esac

[[ -x "$HERE/app/opencode-desktop" ]] || {
  echo "Ошибка: рядом с install.sh нет каталога app/ с программой." >&2
  echo "Распакуйте архив целиком." >&2
  exit 1
}

echo "Устанавливаю OpenCode Infinite (Rune) $VERSION (RU)"
echo "  каталог: $DEST"

rm -rf "$DEST"
mkdir -p "$DEST" "$BIN_DIR" "$APPS_DIR" "$ICONS_DIR"

# Копируем программу (app/ может быть большим — cp сохраняет права)
cp -a "$HERE/app" "$DEST/"
for f in run.sh stop.sh install.sh uninstall.sh README.md LICENSE COPYING NOTICE.md UPSTREAM-LICENSE.txt; do
  [[ -e "$HERE/$f" ]] && cp -a "$HERE/$f" "$DEST/"
done
[[ -d "$HERE/docs" ]] && cp -a "$HERE/docs" "$DEST/"
[[ -d "$HERE/patches" ]] && cp -a "$HERE/patches" "$DEST/"
chmod 755 "$DEST/run.sh" "$DEST/stop.sh" "$DEST/install.sh" "$DEST/uninstall.sh"

# Команда в PATH
ln -sfn "$DEST/run.sh" "$BIN_DIR/$APP_ID"

# Иконка
if [[ -f "$HERE/icons/$ICON_NAME.png" ]]; then
  install -m 644 "$HERE/icons/$ICON_NAME.png" "$ICONS_DIR/$ICON_NAME.png"
fi

# Ярлык в меню
cat > "$APPS_DIR/$ENTRY_NAME.desktop" <<EOF
[Desktop Entry]
Type=Application
Version=1.0
Name=OpenCode Infinite (Rune, RU)
Name[ru]=OpenCode Infinite (Rune, RU)
Comment=OpenCode Infinite with Russian UI, running in a private sandbox
Comment[ru]=OpenCode Infinite с русским интерфейсом в изолированной песочнице
Exec=$DEST/run.sh
TryExec=$DEST/run.sh
Icon=$ICON_NAME
Terminal=false
Categories=Development;IDE;TextEditor;
Keywords=code;editor;ai;opencode;rune;ru;
StartupWMClass=opencode-rune
EOF
chmod 644 "$APPS_DIR/$ENTRY_NAME.desktop"

command -v update-desktop-database >/dev/null 2>&1 && \
  update-desktop-database "$APPS_DIR" 2>/dev/null || true
command -v gtk-update-icon-cache >/dev/null 2>&1 && \
  gtk-update-icon-cache -q -t -f "$(dirname "$(dirname "$ICONS_DIR")")" 2>/dev/null || true

echo
echo "Готово."
echo "  Запуск из меню: OpenCode Infinite (Rune, RU)"
echo "  Запуск из терминала: $BIN_DIR/$APP_ID"
echo "  Данные песочницы: $STATE_DIR"
if ! command -v bwrap >/dev/null 2>&1; then
  echo
  echo "Внимание: не найден bubblewrap. Приложение запустится с упрощённой"
  echo "изоляцией. Для песочницы установите пакет bubblewrap."
fi
