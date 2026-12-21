#!/usr/bin/env bash
# Остановить только процессы ЭТОЙ песочницы Rune.
# Реальный OpenCode и всё, что вне песочницы, не затрагивается: процесс
# подходит, только если его /proc/<pid>/root/home/<пользователь> указывает на
# inode песочницы (bwrap) либо его HOME равен каталогу песочницы (fallback).
set -euo pipefail

USER_NAME="$(id -un)"
SANDBOX_HOME="/home/$USER_NAME"
STATE="${RUNE_RU_STATE:-${XDG_DATA_HOME:-$HOME/.local/share}/opencode-infinite-rune-linux-ru}"
SB="$STATE/sandbox"

if [[ ! -d "$SB/home" ]]; then
  echo "Песочница Rune ещё не создавалась: $SB"
  exit 0
fi

TARGET="$(stat -Lc '%d:%i' "$SB/home")"

mapfile -t PIDS < <(
  for d in /proc/[0-9]*; do
    pid="${d#/proc/}"
    [[ "$pid" == "$$" ]] && continue
    id="$(stat -Lc '%d:%i' "/proc/$pid/root$SANDBOX_HOME" 2>/dev/null)" || continue
    if [[ "$id" == "$TARGET" ]]; then
      echo "$pid"
      continue
    fi
    # fallback-режим без bwrap: ищем процессы с HOME внутри песочницы
    if tr '\0' '\n' < "/proc/$pid/environ" 2>/dev/null | grep -qx "HOME=$SB/home"; then
      echo "$pid"
    fi
  done | sort -un
)

if ((${#PIDS[@]} == 0)); then
  echo "В песочнице Rune ничего не запущено."
  exit 0
fi

echo "Останавливаю процессы песочницы Rune: ${PIDS[*]}"
kill -TERM "${PIDS[@]}" 2>/dev/null || true
for _ in 1 2 3 4 5; do
  sleep 1
  still=()
  for pid in "${PIDS[@]}"; do
    [[ -d "/proc/$pid" ]] && still+=("$pid")
  done
  ((${#still[@]} == 0)) && { echo "Остановлено."; exit 0; }
done
kill -KILL "${PIDS[@]}" 2>/dev/null || true
echo "Остановлено (принудительно)."
