# OpenCode Infinite (Rune) — порт для Linux с русским интерфейсом

Неофициальная сборка **OpenCode Infinite (Rune) 2.65.0** для Linux x86_64:
работает без установщика, полностью на русском языке и в изолированной
песочнице — не трогает ваш настоящий `~/.config/opencode`.

[![License: GPL v3](https://img.shields.io/badge/license-GPL--3.0-blue.svg)](COPYING)
[![Platform](https://img.shields.io/badge/platform-linux--x86__64-lightgrey.svg)](#системные-требования)

![Интерфейс](docs/rune-ru.png)

## Возможности

- **Русский интерфейс** — переведено более 200 строк: меню, настройки,
  подключение, статусы, диалоги.
- **Песочница** — приложение запускается через `bubblewrap`: видит только свой
  каталог состояния, а не ваш домашний каталог и не конфигурацию основного
  OpenCode.
- **Не конфликтует** с установленным OpenCode и с оригинальной Rune — у порта
  отдельный каталог состояния и свой порт локального сервиса (при занятости
  подбирается свободный).
- **Без установщика** — распаковали и запустили; никаких Electron-распаковок
  при каждом старте.
- **Пакеты для любого дистрибутива** — `.deb`, `.rpm`, `.pkg.tar.zst`
  и универсальный `.tar.gz`.

## Системные требования

| Компонент | Требование |
|---|---|
| Архитектура | x86_64 (amd64). Под 32-битные системы сборки нет |
| ОС | Linux с glibc 2.31+ (Debian 11+, Ubuntu 20.04+, Fedora 33+, Arch, openSUSE) |
| Графика | Wayland или X11 |
| bwrap | `bubblewrap` (без него — упрощённая изоляция через `HOME`/`XDG`) |

> **Windows.** Официальный установщик апстрима для Windows 10/11 x64 лежит в
> релизах. Сборок под Windows 7 и 32-битную Windows **не существует и быть не
> может**: приложение построено на Electron/Chromium, который требует
> Windows 10+ и 64-битный процессор.

## Установка

### Пакет дистрибутива (рекомендуется)

```bash
# Debian / Ubuntu
sudo apt install ./opencode-infinite-rune_2.65.0_amd64.deb

# Fedora / openSUSE
sudo dnf install ./opencode-infinite-rune-2.65.0.x86_64.rpm

# Arch / Manjaro
sudo pacman -U opencode-infinite-rune-2.65.0-1-x86_64.pkg.tar.zst
```

После установки в меню приложений появится **OpenCode Infinite (Rune, RU)**,
а в терминале — команда `opencode-infinite-rune-ru`.

### Универсальный архив (без root)

```bash
tar -xzf opencode-infinite-rune-2.65.0-linux-x64.tar.gz
cd opencode-infinite-rune-2.65.0
./install.sh              # в ~/.local/opt + ярлык в меню
```

Удалить:

```bash
./install.sh --uninstall  # из каталога распаковки
```

### Запуск без установки

```bash
./run.sh
```

## Что делает песочница

```
~/.local/share/opencode-infinite-rune-linux-ru/
└── sandbox/
    ├── home/      → внутри приложения это /home/<вы>
    ├── config/    → ~/.config
    ├── data/      → ~/.local/share
    ├── state/     → ~/.local/state
    ├── cache/     → ~/.cache
    └── userdata/  → данные Electron
```

Реальный домашний каталог монтируется только для чтения через `/`, а каталоги
приложения — read-only в `/opt/rune-ru`. Всё, что программа записывает, остаётся
в песочнице.

Сменить место хранения:

```bash
RUNE_RU_STATE=/path/to/state ./run.sh
```

## Остановка

```bash
./stop.sh
```

Скрипт завершает только процессы этой песочницы: он сверяет `/proc/<pid>/root`
с каталогом состояния и не трогает основную Rune или OpenCode.

## Переменные окружения

| Переменная | По умолчанию | Назначение |
|---|---|---|
| `RUNE_RU_STATE` | `~/.local/share/opencode-infinite-rune-linux-ru` | Каталог состояния песочницы |
| `RUNE_RU_PORT` | `49774` | Порт локального сервиса (занятый — подберётся свободный) |
| `RUNE_RU_LANG` | `ru_RU.UTF-8` | Локаль внутри песочницы |
| `RUNE_RU_LANGUAGE` | `ru_RU:ru` | `LANGUAGE` внутри песочницы |

## Сборка из исходников

В репозитории нет бинарников (они больше 100 МБ и лежат в релизах). Чтобы
воспроизвести русскую сборку:

```bash
# 1. Скачайте официальный выпуск Rune 2.65.0 для Linux x64 (апстрим, GitLab).
# 2. Распакуйте его во временный каталог и заберите оттуда:
#    opencode-desktop, opencode-cli, opencode-cli.version,
#    provider-profile.json, agents/, resources/
mkdir -p app && cp -r <распакованное>/* app/

# 3. Проверьте исходный бинарник:
sha256sum app/opencode-desktop
# fa4adf88a3a6b5cf9ba03a2fd0c521821497827450063b687dc28ba292067081

# 4. Примените русификацию:
pip install capstone
python3 patches/patch_rune.py            # пробный прогон
python3 patches/patch_rune.py --apply    # запись

sha256sum app/opencode-desktop
# 16e4b408b4bf34f6edfc3ac9e2cb383069c8c544c97fa71e4e9176343749f7b4
```

Затем соберите пакеты:

```bash
./packaging/build-release.sh
```

## Частые вопросы

**Почему репозиторий под GPL-3.0, хотя в README апстрима указан MIT?**
Файл `LICENSE` апстрима (и в `main`, и в тегах) содержит GNU GPL v3 с
копирайтом jeko1107. Значим именно файл лицензии — подробности в `NOTICE.md`.

**Можно ли поставить рядом с обычным OpenCode?**
Да. У порта свой каталог состояния и свой порт, конфликтов нет.

**Где данные моих сессий?**
Только в песочнице: `~/.local/share/opencode-infinite-rune-linux-ru/sandbox/`.
Удаление этого каталога сбрасывает порт к чистому состоянию.

**Нужен ли root?**
Для `.tar.gz` + `install.sh` — нет. Для системных пакетов — да, как обычно.

## Лицензия

- Приложение — GNU GPL v3, © 2026 jeko1107: [`COPYING`](COPYING),
  [`UPSTREAM-LICENSE.txt`](UPSTREAM-LICENSE.txt).
- Скрипты и патч этого порта — MIT: [`LICENSE`](LICENSE).

Полные сведения о правах и происхождении — в [`NOTICE.md`](NOTICE.md).
Проект неофициальный и не связан с авторами OpenCode Infinite.
