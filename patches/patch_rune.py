#!/usr/bin/env python3
"""Русификация OpenCode Infinite (Rune) 2.65.0 — патч строк в ELF opencode-desktop.

Использование:
    python3 patches/patch_rune.py            # пробный прогон (DRY RUN)
    python3 patches/patch_rune.py --apply    # записать изменённый бинарник
    RUNE_DESKTOP=/path/to/opencode-desktop python3 patches/patch_rune.py --apply

Требуется: pip install capstone
Патчится только оригинальный opencode-desktop 2.65.0 (sha256 см. README).
"""
import os
import struct, sys, re
from capstone import Cs, CS_ARCH_X86, CS_MODE_64

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.environ.get("RUNE_DESKTOP", os.path.join(ROOT, "app", "opencode-desktop"))
DRY = "--apply" not in sys.argv

TEXT_OFF=0x48aa640; TEXT_VA=0x48ab640; TEXT_SZ=0x9edc360
data = bytearray(open(PATH,'rb').read())
orig_b = bytes(data)
orig_len = len(data)

E = []
def add(off, en, ru): E.append((off, en, ru))

add(7339279, "Show every connection mode here, not only in Status", "Показывать все режимы подключения, а не только в «Статусе»")
add(7339330, "Fewer", "Свернуть")
add(7339335, "Show only Auto and None", "Показать только Авто и Нет")
add(7339372, "Status", "Статус")
add(7339378, "What works on this computer, and the fix if something does not.", "Что работает на этом компьютере и как исправить, если что-то не работает.")
add(7339454, "Change IP", "Сменить IP")
add(7339463, "Free limit reached? Same connection, a different IP, checked before it is used. Keeps your chat and your sign-in.", "Бесплатный лимит достигнут? То же соединение, другой IP — проверяется перед использованием. Чат и вход сохраняются.")
add(7339582, "Auto-rotate", "Авто-ротация")
add(7339593, "Rotates the IP when a limit error shows up or the connection drops. Keeps your session.", "Меняет IP при ошибке лимита или обрыве соединения. Сессия сохраняется.")
add(7339792, "Auto JB: a custom project instruction set every request carries, with bundled and saved presets.", "Auto JB: свой набор инструкций проекта, который передаётся с каждым запросом, со встроенными и сохранёнными пресетами.")
add(7339888, "Connection options, appearance and window size.", "Параметры соединения, внешний вид и размер окна.")
add(7339935, "Connected", "В онлайне")
add(7339944, "Direct", "Прямое")
add(7339950, "Not connected", "Не подключено")
add(7340132, "Fix connection", "Исправить соединение")
add(7340159, "Stops the running connection change so another WARP, Tor or proxy can be chosen without waiting for the four-minute lock.", "Останавливает текущую смену соединения, чтобы выбрать другой WARP, Tor или прокси, не дожидаясь четырёхминутной блокировки.")
add(7340295, "Copies the mode, the options and this route list as text, ready to paste in a report.", "Копирует режим, параметры и список маршрутов в текст — готово для вставки в отчёт.")
add(7340488, "Use", "Использовать")
add(7340491, "More options (your own proxies, SOCKS5, Psiphon, Lantern, URnetwork, Mullvad, Windscribe) show with Settings, Advanced mode.", "Ещё параметры (свои прокси, SOCKS5, Psiphon, Lantern, URnetwork, Mullvad, Windscribe) — в настройках, расширенный режим.")
add(7340615, "Connection", "Соединение")
add(7340625, "What works on this computer. Fix connection tries them in order and leaves the best one in place.", "Что работает на этом компьютере. «Исправить соединение» перебирает варианты по порядку и оставляет лучший.")
add(7341144, "Close", "Закрыть")
add(7341186, "Basic", "Основные")
add(7341191, "Personalization", "Персонализация")
add(7341442, "Every request carries the instruction set below while this is on.", "Каждый запрос передаёт набор инструкций ниже, пока включено.")
add(7341528, "Default", "По умолчанию")
add(7341535, "The instruction set that ships with OpenCode Infinite.", "Набор инструкций, входящий в OpenCode Infinite.")
add(7341589, "the repository's shared agents/ folder", "общая папка agents/ в репозитории")
add(7341627, "The instructions sent with every request while AGENTS.md is on.", "Инструкции, отправляемые с каждым запросом, пока AGENTS.md включён.")
add(7341708, "Keeps what you typed as the instruction set every request carries.", "Сохраняет введённое как набор инструкций для каждого запроса.")
add(7341793, "Reset", "Сбросить")
add(7341798, "Loads the default instruction set back into the editor.", "Загружает набор инструкций по умолчанию обратно в редактор.")
add(7341873, "Delete preset", "Удалить пресет")
add(7341886, "Removes this preset from the list. The instructions in the editor stay.", "Удаляет пресет из списка. Инструкции в редакторе остаются.")
add(7341957, "Preset name", "Название пресета")
add(7341992, "Save preset", "Сохранить пресет")
add(7342003, "Adds the instructions in the editor to the list under this name.", "Добавляет инструкции из редактора в список под этим названием.")
add(7342088, "Presets", "Пресеты")
add(7342095, "Pick one, or keep what you typed as a new preset. Presets stay on this computer.", "Выберите пресет или сохраните введённое как новый. Пресеты хранятся на этом компьютере.")
add(7342195, "Instructions", "Инструкции")
add(7342207, "Sent with every request while AGENTS.md is on.", "Отправляется с каждым запросом, пока AGENTS.md включён.")
add(7342270, "Save as preset", "Сохранить как пресет")
add(7342284, "Everything in the editor becomes a preset under this name.", "Всё из редактора становится пресетом под этим названием.")
add(7342384, "not listed", "не указан")
add(7342394, "listed — sign in", "в списке — вход")
add(7342412, "connected", "подключено")
add(7342421, "listed — add a key", "указан — добавить ключ")
add(7342441, "configured", "настроено")
add(7342451, "Login with DeepAI", "Вход с DeepAI")
add(7342468, "Sign in again", "Войдите")
add(7342481, "Waiting for DeepAI…", "Ожидание DeepAI…")
add(7342516, "Use an API key instead", "Использовать API-ключ")
add(7342538, "Hide API key", "Скрыть API-ключ")
add(7342550, "Save providers", "Сохранить всё")
add(7342564, "Saving…", "Сохранение…")
add(7342586, "DeepAI API key", "API-ключ DeepAI")
add(7342600, "Leave empty to keep the saved key", "Пусто — ключ цел")
add(7342666, "Sign in with your DeepAI account. The browser opens DeepAI, you approve access, and this window saves the resulting account key automatically. No API key is needed.", "Войдите через аккаунт DeepAI. Браузер откроет DeepAI, вы подтвердите доступ, и окно автоматически сохранит полученный ключ аккаунта. API-ключ не нужен.")
add(7342855, "OmniRoute URL", "URL OmniRoute")
add(7342868, "OmniRoute API key", "API-ключ OmniRoute")
add(7342903, "Put any OpenAI-compatible address: a local OmniRoute such as http://127.0.0.1:20128/v1 or a server. When you save, the app asks that address for its real model list and stores it.", "Укажите любой адрес, совместимый с OpenAI: локальный OmniRoute, например http://127.0.0.1:20128/v1, или сервер. При сохранении приложение запросит у этого адреса настоящий список моделей и сохранит его.")
add(7343082, "Free limit reached. Changing the IP…", "Бесплатный лимит достигнут. Смена IP…")
add(7343120, "Changing exit IP…", "Смена выходного IP…")
add(7343171, "Country", "Страна")
add(7343178, "IPs to try per rotation", "IP для попытки при каждой ротации")
add(7343222, "Rotate until it works", "Повторять, пока не заработает")
add(7343309, "Auto-resume goal on free limit", "Авто-продолжение цели при бесплатном лимите")
add(7343339, "Show every connection", "Показывать каждое соединение")
add(7343360, "Adds WARP, Tor, Proxy, SOCKS5, Psiphon, Lantern, URnetwork, Mullvad and Windscribe, plus the Advanced tab.", "Добавляет WARP, Tor, Proxy, SOCKS5, Psiphon, Lantern, URnetwork, Mullvad и Windscribe, а также вкладку «Расширенные».")
add(7343480, "Advanced mode", "Расширенный режим")
add(7343493, "Off: only Auto and None show in the bottom bar.", "Выкл.: в нижней панели видны только Авто и Нет.")
add(7343540, "Exit country", "Страна выхода")
add(7343552, "Two letters, like ES or DE, for proxies from that country. Leave empty for any country.", "Две буквы, например ES или DE, для прокси из этой страны. Оставьте пустым — любая страна.")
add(7343653, "Speed", "Скорость")
add(7343658, 'Fast mode sends "continue" as soon as the IP changes, without checking it first: about 3 to 4 s instead of about 7 s. If the new IP is already limited, the chat hits the limit again and rotates again.', "Быстрый режим отправляет «continue», как только IP сменился, без предварительной проверки: около 3–4 с вместо 7 с. Если новый IP уже ограничен, чат снова упирается в лимит и происходит ротация.")
add(7343875, "Auto-rotate attempts", "Попытки авто-ротации")
add(7343895, "How many new IPs Auto-rotate tries, each checked on a temporary session, before it stops and tells you. More attempts find a free IP more often but can take longer. 15 to 50, default 15 — or check Rotate until it works.", "Сколько новых IP перебирает авто-ротация (каждый проверяется во временной сессии), прежде чем остановиться и сообщить вам. Больше попыток — чаще находится свободный IP, но это дольше. От 15 до 50, по умолчанию 15 — или отметьте «Повторять, пока не заработает».")
add(7344138, "Goal recovery", "Восстановление цели")
add(7344151, 'Off by default. Resumes a paused /goal after Auto-rotate finds a working IP only when it paused from "Free usage limit reached". Manual pauses, stops, and other errors stay paused.', "По умолчанию выключено. Продолжает приостановленную /goal после того, как авто-ротация нашла рабочий IP, только если пауза была из-за «Достигнут бесплатный лимит использования». Ручные паузы, остановки и другие ошибки остаются на паузе.")
add(7344331, "Recent connection changes", "Последние изменения соединения")
add(7344356, "The last ten changes on this computer. Nothing is sent anywhere.", "Последние десять изменений на этом компьютере. Никуда не отправляется.")
add(7344434, "Puts back the free proxy list, turns Auto-rotate on and Fast mode off, and removes your background and text color.", "Возвращает бесплатный список прокси, включает авто-ротацию, выключает быстрый режим и убирает фон и цвет текста.")
add(7344627, "Status detail", "Текст статуса")
add(7344640, "The text in the bottom-right corner of the bottom bar.", "Текст в правом нижнем углу нижней панели.")
add(7344694, "Microphone next to Send", "Микрофон рядом с «Отправить»")
add(7344717, "Talk and your words are typed into the message you are writing.", "Говорите — слова вставляются в сообщение, которое вы пишете.")
add(7344780, "Voice dictation", "Голосовой ввод")
add(7344795, "Windows voice typing (Win+H) inside the message box. Press Enter yourself to send.", "Голосовой ввод Windows (Win+H) в поле сообщения. Отправляйте сами клавишей Enter.")
add(7344883, "System", "Системная")
add(7344894, "Light", "Светлая")
add(7344929, "Background", "Фон")
add(7344941, "Reduced", "Уменьшенное")
add(7344951, "Choose image or video…", "Выбрать изображение или видео…")
add(7344975, "Remove", "Убрать")
add(7344981, "PNG, JPG, GIF, WebP or an MP4/MOV video; GIFs and videos loop, videos play muted", "PNG, JPG, GIF, WebP или видео MP4/MOV; GIF и видео зациклены, видео без звука")
add(7345085, "Theme", "Тема")
add(7345104, "Applied at once, so you can judge it live.", "Применяется сразу — оценивайте вживую.")
add(7345146, "Text: the letters change color. Background: the window changes color.", "Текст: меняется цвет букв. Фон: меняется цвет окна.")
add(7345215, "Rainbow moves", "Движение радуги")
add(7345228, "Only for the Rainbow theme: which part changes color.", "Только для темы «Радуга»: какая часть меняет цвет.")
add(7345281, "Interface font", "Шрифт интерфейса")
add(7345295, "Code font", "Шрифт кода")
add(7345304, "Terminal font", "Шрифт терминала")
add(7345317, "Apply fonts", "Применить шрифты")
add(7345342, "Any font installed on this computer. Empty means the default.", "Любой установленный на этом компьютере шрифт. Пусто — по умолчанию.")
add(7345416, "Makes the whole app bigger or smaller.", "Делает всё приложение больше или меньше.")
add(7345469, "Motion", "Движение")
add(7345475, "Turn off the moving parts of the interface.", "Выключает движущиеся элементы интерфейса.")
add(7345523, "Response ready", "Ответ готов")
add(7345537, "The assistant finished answering.", "Ассистент закончил отвечать.")
add(7345581, "A tool needs your approval.", "Инструменту нужно ваше одобрение.")
add(7345617, "Question asked", "Задан вопрос")
add(7345631, "The assistant is waiting for an answer.", "Ассистент ждёт ответ.")
add(7345676, "Error", "Ошибка")
add(7345681, "A turn ended in an error.", "Шаг завершился ошибкой.")
add(7345721, "Sound per event", "Звук для каждого события")
add(7345736, "Each event has its own switch and its own sound. Everything stays on this computer.", "У каждого события свой переключатель и свой звук. Всё остаётся на этом компьютере.")
add(7345896, "The small blips of the interface itself, separate from the notifications above.", "Короткие звуки самого интерфейса, отдельно от уведомлений выше.")
add(7345988, "Window opacity", "Непрозрачность окна")
add(7346002, "Settings window", "Окно настроек")
add(7346017, "How solid this window is. Lower shows more of what is behind it.", "Насколько плотное это окно. Ниже — больше видно то, что позади.")
add(7346081, "Width", "Ширина")
add(7346086, "Height", "Высота")
add(7346092, "Apply", "Применить")
add(7346097, "Reset size", "Сбросить размер")
add(7346107, "Minimum 420 × 320. Dragging the window's edges works too.", "Минимум 420 × 320. Границы окна тоже можно тянуть.")
add(7346180, "Window size", "Размер окна")
add(7346191, "Width and height in pixels. Dragging any edge or corner of this window does the same.", "Ширина и высота в пикселях. Тяните любой край или угол этого окна — то же самое.")
add(7346285, "Interface opacity", "Непрозрачность интерфейса")
add(7346302, "Every panel, bar, card and field over the background follows this.", "Все панели, полосы, карточки и поля поверх фона следуют этому.")
add(7346379, "Background blur", "Размытие фона")
add(7346409, "Fill the window", "Заполнить окно")
add(7346435, "Show all of it", "Показать целиком")
add(7346449, "Pause video", "Пауза видео")
add(7346460, "Play video", "Играть видео")
add(7346493, "Your own picture or video behind the window. It stays on this computer.", "Ваше изображение или видео за окном. Остаётся на этом компьютере.")
add(7346576, "Accent color", "Цвет акцента")
add(7346588, "The theme's own accent", "Акцент самой темы")
add(7346610, "{color} on every theme", "{color} на всех темах")
add(7346647, "Links, sliders, switches and highlights, over any theme.", "Ссылки, ползунки, переключатели и выделения — на любой теме.")
add(7346703, "Export…", "Экспорт…")
add(7346712, "Import…", "Импорт…")
add(7346721, "Reset look", "Сбросить вид")
add(7346744, "Your look", "Ваш вид")
add(7346753, "Save every look setting to a file, load one, or go back to the defaults. The background file itself is not copied.", "Сохранить все настройки вида в файл, загрузить файл или вернуться к значениям по умолчанию. Сам файл фона не копируется.")
add(7346877, "Text color", "Цвет текста")
add(7346887, "The theme's own colors; the Rainbow theme changes them when its target is Text", "Цвета самой темы; тема «Радуга» меняет их, когда цель — текст")
add(7346978, "One color for all the text, over any theme.", "Один цвет для всего текста на любой теме.")
add(7347031, "Composer box color", "Цвет поля ввода")
add(7347049, "The theme's own color", "Цвет самой темы")
add(7347070, "{color} on the composer", "{color} на поле ввода")
add(7347110, "No outline", "Без обводки")
add(7347120, "{color} outline around the composer", "{color} обводка вокруг поля ввода")
add(7347166, "Box opacity", "Непрозрачность поля")
add(7347194, "Composer box", "Поле ввода")
add(7347206, "Color, outline and transparency of the box where you write messages.", "Цвет, обводка и прозрачность поля, где вы пишете сообщения.")
add(7347283, "Changing-IP box color", "Цвет плашки смены IP")
add(7347304, "The theme's danger color", "Опасный цвет темы")
add(7347328, "{color} on the notice", "{color} на уведомлении")
add(7347376, "Changing-IP box", "Плашка смены IP")
add(7347391, "Color and transparency of the notice shown while the exit IP is changing.", "Цвет и прозрачность уведомления во время смены выходного IP.")
add(7347483, "Automatic", "Автоматический")
add(7347492, "The Cloudflare app when it is installed, the built-in tunnel otherwise.", "Приложение Cloudflare, если установлено, иначе встроенный туннель.")
add(7347570, "Built into OpenCode", "Встроен в OpenCode")
add(7347589, "Nothing to install: the tunnel registers itself and changes the IP on rotation.", "Ничего устанавливать не нужно: туннель регистрируется сам и меняет IP при ротации.")
add(7347674, "Cloudflare app", "Приложение Cloudflare")
add(7347688, "Uses the installed WARP client and its proxy on port 40000; falls back to the built-in tunnel if it is absent.", "Использует установленный клиент WARP и его прокси на порту 40000; если его нет — встроенный туннель.")
add(7347815, "Reinforced WARP for restrictive networks", "Усиленный WARP для закрытых сетей")
add(7347855, "Fixes WARP dropping on some Wi-Fi networks: more Cloudflare endpoints, safe MTU, and key recovery. Off keeps the previous behavior.", "Исправляет обрывы WARP в некоторых сетях Wi-Fi: больше эндпоинтов Cloudflare, безопасный MTU и восстановление ключей. Выкл. — прежнее поведение.")
add(7347986, "Choose file…", "Выбрать файл…")
add(7348000, "Add", "Добавить")
add(7348017, "Use free list", "Использовать бесплатный список")
add(7348056, "IPs", "IP-адреса")
add(7348101, "Two ways to reach Cloudflare: their app, or the tunnel that ships inside OpenCode.", "Два способа достучаться до Cloudflare: их приложение или туннель внутри OpenCode.")
add(7348275, "Proxy list URL", "URL списка прокси")
add(7348334, "Your proxy list", "Ваш список прокси")
add(7348349, "With a list, Auto-rotate moves to another proxy of it. A single proxy cannot change the IP unless the provider rotates it.", "Со списком авто-ротация переходит к другому прокси из него. Один прокси не может сменить IP, если провайдер сам не ротирует.")
add(7348471, "Change-IP URL (optional)", "URL смены IP (необязательно)")
add(7348495, "Some providers change the IP when a URL is opened. Leave empty if your proxy already changes the IP per request.", "Некоторые провайдеры меняют IP при открытии URL. Оставьте пустым, если ваш прокси уже меняет IP на каждый запрос.")
add(7348646, "Change IP URL", "URL смены IP")
add(7348659, "Proxies", "Прокси")
add(7348666, "One proxy or a whole list: host:port, host:port:user:password or http://user:password@host:port, separated by lines, spaces or commas. HTTP proxies only; SOCKS5 goes in its own box below. A rotating proxy goes in the list too. Empty means the free list. Used by the Proxy choice in the bottom bar.", "Один прокси или целый список: host:port, host:port:user:password или http://user:password@host:port, через строки, пробелы или запятые. Только HTTP-прокси; SOCKS5 — в своё поле ниже. Ротирующийся прокси тоже идёт в список. Пусто — бесплатный список. Используется выбором «Прокси» в нижней панели.")
add(7349005, "SOCKS5 servers", "Серверы SOCKS5")
add(7349033, "What the SOCKS5 choice in the bottom bar connects through: host:port, host:port:user:password, socks5://host:port or socks5://user:password@host:port, one per line. They are only reachable from this computer.", "Через что подключается выбор SOCKS5 в нижней панели: host:port, host:port:user:password, socks5://host:port или socks5://user:password@host:port, по одному на строку. Доступно только с этого компьютера.")
add(7349241, "A rotation never hands out an IP this run already used. Short lists start over on their own once every entry was used; forget them here to allow a known good one right away.", "Ротация никогда не выдаёт IP, уже использованный в этом запуске. Короткие списки начинаются заново сами, когда все записи использованы; забудьте их здесь, чтобы сразу разрешить заведомо хороший.")
add(7349431, "Moving to another route when this one runs out of clean IPs is what Auto does.", "Переход на другой маршрут, когда в этом заканчиваются чистые IP, — это и делает «Авто».")
add(7349554, "VPN locations", "Локации VPN")
add(7349579, "Mullvad or Windscribe locations to switch between, separated by commas. Empty means the defaults.", "Локации Mullvad или Windscribe для переключения, через запятую. Пусто — по умолчанию.")
add(7349676, "White", "Белый")
add(7349695, "Red", "Красный")
add(7349705, "Orange", "Оранжевый")
add(7349718, "Amber", "Янтарный")
add(7349730, "Green", "Зелёный")
add(7349749, "Violet", "Фиолетовый")
add(7349783, "Use the theme's", "Цвет темы")
add(7349798, "Diagnostics copied.", "Диагностика скопирована.")
add(7349953, "Saved. Every request carries it from now on.", "Сохранено. Теперь каждый запрос передаёт это.")
add(7349997, "Default set loaded.", "Набор по умолчанию загружен.")
add(7350016, "Back on the default set.", "Снова набор по умолчанию.")
add(7350040, "That preset is gone.", "Пресет удалён.")
add(7338603, "Tries WARP, Psiphon and Lantern in that order and uses the first that works. When a route runs out of clean IPs, moves to the next one.", "Пробует WARP, Psiphon и Lantern по порядку и использует первый рабочий. Когда в маршруте заканчиваются чистые IP, переходит к следующему.")
add(7338738, "Cloudflare WARP tunnel, built into OpenCode.", "Туннель Cloudflare WARP, встроенный в OpenCode.")
add(7338788, "Tor network. Changes exit node on rotation.", "Сеть Tor. Меняет выходной узел при ротации.")
add(7338836, "Proxy", "Прокси")
add(7338841, "Your proxy list, or the free list when empty.", "Ваш список прокси или бесплатный список, если ваш пуст.")
add(7338897, "Your SOCKS5 servers through a local bridge.", "Ваши серверы SOCKS5 через локальный мост.")
add(7338954, "Mullvad app server switcher.", "Переключатель серверов приложения Mullvad.")
add(7339002, "Windscribe app server switcher.", "Переключатель серверов приложения Windscribe.")
add(7339047, "Psiphon network. Changes exit country on rotation.", "Сеть Psiphon. Меняет страну выхода при ротации.")
add(7339111, "Lantern network. Changes server on rotation.", "Сеть Lantern. Меняет сервер при ротации.")
add(7339173, "URnetwork. Residential exits. Free account created on first use.", "URnetwork. Резидентные выходы. Бесплатный аккаунт создаётся при первом использовании.")
add(7339237, "Direct connection, no proxy.", "Прямое соединение, без прокси.")
add(7099200, "Auto", "Авто")
add(7116248, "None", "Нет")
for en, ru in [
  ("Providers", "Провайдеры"),
  ("DeepAI signs in with your DeepAI account. OmniRoute accepts a local or remote OpenAI-compatible URL and its API key. Both stay on this computer.", "DeepAI входит через ваш аккаунт DeepAI. OmniRoute принимает локальный или удалённый URL, совместимый с OpenAI, и его API-ключ. Оба остаются на этом компьютере."),
  ("Connection and appearance. Basic has what most people need.", "Соединение и внешний вид. В «Основных» — то, что нужно большинству."),
  ("The instruction set every request carries while it is on. Presets and the active set stay on this computer.", "Набор инструкций, передаваемый с каждым запросом, пока включено. Пресеты и активный набор остаются на этом компьютере."),
  ("On: IP, timings and what was resumed. Off: the connection and a one-word state.", "Вкл.: IP, тайминги и что было продолжено. Выкл.: соединение и состояние одним словом."),
  ("Clicks and confirmations inside the app.", "Щелчки и подтверждения внутри приложения."),
]:
    p = orig_b.find(en.encode(), 7338000)
    if p>=0: add(p, en, ru)

bad=0
for off,en,ru in E:
    if bytes(data[off:off+len(en.encode())]) != en.encode():
        print(f"VERIFY FAIL @{off}: expected {en[:60]!r} got {bytes(data[off:off+len(en.encode())])[:60]!r}")
        bad+=1
print(f"entries={len(E)} verify_bad={bad}")
if bad: sys.exit(1)

pool_off = (orig_len + 0xfff) & ~0xfff
POOL_VA = 0xec86000
pool = bytearray()
addr_of = {}
for off,en,ru in E:
    rb = ru.encode()
    addr_of[off]=(POOL_VA+len(pool), len(rb))
    pool += rb + b'\x00'*16
IP_PARTNER_RU='IP-адрес '
assert len(IP_PARTNER_RU.encode())==14
IP_PARTNER_PVA=POOL_VA+len(pool)
pool += IP_PARTNER_RU.encode() + b'\x00'*16
print(f"pool_off={pool_off:#x} pool_VA={POOL_VA:#x} pool_size={len(pool)}")

def text_va(fileoff): return TEXT_VA + (fileoff-TEXT_OFF)

patches=[]
windows=[]
md = Cs(CS_ARCH_X86, CS_MODE_64); md.detail=True

e_shoff, = struct.unpack_from('<Q', data, 0x28)
e_shentsize, e_shnum, e_shstrndx = struct.unpack_from('<HHH', data, 0x3a)
secs=[]
for i in range(e_shnum):
    name,typ,flags,addr,offset,size,link,info,align,entsize = struct.unpack_from('<IIQQQQIIQQ', data, e_shoff+i*e_shentsize)
    secs.append((name,typ,addr,offset,size,entsize))
shstr_off = secs[e_shstrndx][3]
def secname(n):
    end = orig_b.find(b'\x00', shstr_off+n)
    return orig_b[shstr_off+n:end].decode()
rela_sec=None
for nm,typ,addr,offset,size,entsize in secs:
    if secname(nm)=='.rela.dyn': rela_sec=(offset,size)
print("rela.dyn", rela_sec)
rela_by_add={}
if rela_sec:
    ro,rs = rela_sec
    for i in range(rs//24):
        r_off,r_info,r_add = struct.unpack_from('<QQq', data, ro+i*24)
        if (r_info & 0xffffffff)==8:
            rela_by_add.setdefault(r_add, []).append((ro+i*24, r_off))
table_count=0
for off,en,ru in E:
    if off in rela_by_add:
        pva,nlen = addr_of[off]
        for (ent_off, slot_va) in rela_by_add[off]:
            len_off = (slot_va+8)-0x2000
            if len_off<0 or len_off+8>len(data): continue
            cur_len, = struct.unpack_from('<Q', data, len_off)
            if cur_len != len(en.encode()):
                continue
            patches.append((ent_off+16, struct.pack('<q', pva), f"rela addend {off}"))
            patches.append((len_off, struct.pack('<Q', nlen), f"rela len {off}"))
            table_count+=1
print("table patches:", table_count)

def scan_lea():
    sites=[]
    end=TEXT_OFF+TEXT_SZ
    for rex in range(0x40,0x50):
        pat=bytes([rex,0x8d])
        i=TEXT_OFF
        while True:
            j=orig_b.find(pat,i,end)
            if j<0: break
            if (orig_b[j+2]&0xc7)==0x05:
                disp,=struct.unpack_from('<i', orig_b, j+3)
                tgt=text_va(j)+7+disp
                sites.append((j,7,tgt))
            i=j+1
    i=TEXT_OFF
    while True:
        j=orig_b.find(b'\x8d',i,end)
        if j<0: break
        if j>TEXT_OFF and (orig_b[j+1]&0xc7)==0x05 and not (0x40<=orig_b[j-1]<=0x4f):
            disp,=struct.unpack_from('<i', orig_b, j+2)
            tgt=text_va(j)+6+disp
            sites.append((j,6,tgt))
        i=j+1
    sites.sort()
    return sites
lea_sites = scan_lea()
from collections import defaultdict
lea_by_target=defaultdict(list)
for f,l,t in lea_sites: lea_by_target[t].append((f,l))

pats=[(b'\x0f\x10\x05',7),(b'\xf3\x0f\x6f\x05',8),(b'\x66\x0f\x6f\x05',8),(b'\x0f\x28\x05',7)]
chunk_sites=[]
for pat,ln in pats:
    i=TEXT_OFF
    while True:
        j=orig_b.find(pat,i,TEXT_OFF+TEXT_SZ)
        if j<0: break
        disp,=struct.unpack_from('<i', orig_b, j+len(pat))
        tgt=text_va(j)+ln+disp
        chunk_sites.append((j,ln,tgt))
        i=j+1
chunk_sites.sort()

def len_candidates(site_off, oldlen):
    lo=max(TEXT_OFF, site_off-160); hi=min(TEXT_OFF+TEXT_SZ-8, site_off+160)
    cands=[]
    for p in range(lo,hi):
        if data[p]==0x68:
            v,=struct.unpack_from('<I', data, p+1)
            if v==oldlen: cands.append((abs(p-site_off), p+1, 'push32', 4))
        if data[p]==0x6a and oldlen<128:
            if data[p+1]==oldlen: cands.append((abs(p-site_off), p+1, 'push8', 1))
        if 0xB8<=data[p]<=0xBF:
            v,=struct.unpack_from('<I', data, p+1)
            if v==oldlen: cands.append((abs(p-site_off), p+1, 'movreg', 4))
        if 0x40<=data[p]<=0x4f and 0xB8<=data[p+1]<=0xBF:
            v,=struct.unpack_from('<I', data, p+2)
            if v==oldlen: cands.append((abs((p+1)-site_off), p+2, 'movregR', 4))
        if data[p:p+4]==b'\x48\xc7\x84\x24':
            v,=struct.unpack_from('<I', data, p+8)
            if v==oldlen: cands.append((abs(p-site_off), p+8, 'rspq', 4))
        if data[p:p+3]==b'\xc7\x84\x24':
            v,=struct.unpack_from('<I', data, p+7)
            if v==oldlen: cands.append((abs(p-site_off), p+7, 'rspd', 4))
        if data[p:p+4]==b'\x48\xc7\x44\x24':
            v,=struct.unpack_from('<I', data, p+5)
            if v==oldlen: cands.append((abs(p-site_off), p+5, 'rspq8', 4))
    return cands

def norm_reg(r):
    if re.fullmatch(r'e[abcd]x|esi|edi|ebp|esp', r): return 'r'+r[1:]
    if re.fullmatch(r'r(8|9|1[0-5])d', r): return r[:-1]
    return r

def parse_stores(start_off, oldlen):
    code = bytes(data[start_off:start_off+600])
    insns = list(md.disasm(code, text_va(start_off)))
    seen={}; lenregs=set(); lenreg_imm={}
    for ins in insns:
        if ins.mnemonic=='jmp' and ins.bytes and ins.bytes[0]==0xe9:
            return None
        ioff=start_off+(ins.address-text_va(start_off))
        if ins.mnemonic=='mov':
            parts=[x.strip() for x in ins.op_str.split(',')]
            if len(parts)==2 and (parts[1]==hex(oldlen) or parts[1]==str(oldlen)):
                r=norm_reg(parts[0]); lenregs.add(r); lenreg_imm[r]=ioff+ins.size-4
        if ins.mnemonic=='mov' and 'qword ptr [rsp' in ins.op_str:
            m=re.search(r'\[rsp \+ (0x[0-9a-f]+)\]', ins.op_str)
            if not m: continue
            disp=int(m.group(1),16)
            if disp in seen: continue
            rhs=norm_reg(ins.op_str.split(',')[-1].strip())
            kind=None; imm=None
            if rhs==hex(oldlen) or rhs==str(oldlen):
                kind='lenimm'; imm=ioff+ins.size-4
            elif rhs in lenregs:
                kind='lenimm'; imm=lenreg_imm.get(rhs)
            elif rhs=='rax': kind='ptr'
            if kind:
                seen[disp]=(kind,ins,imm)
                for X in list(seen):
                    if seen[X][0]=='lenimm' and seen.get(X+8,(None,))[0]=='ptr' and seen.get(X+16,(None,))[0]=='lenimm':
                        end_ins=seen[X+16][1]
                        end_off=start_off+(end_ins.address-text_va(start_off))+end_ins.size
                        imms=[]
                        for d in (X,X+16):
                            v=seen[d][2]
                            if v is not None and v not in imms: imms.append(v)
                        return (X,end_off,imms)
    return None

def parse_stores_v2(start_off, oldlen):
    code = bytes(data[start_off:start_off+600])
    insns = list(md.disasm(code, text_va(start_off)))
    lenregs=set(); lenreg_imm={}; ptrdisp=None; lendisp=None; tagdisp=None; end_off=0; lenimm=None
    for ins in insns:
        if ins.mnemonic=='jmp' and ins.bytes and ins.bytes[0]==0xe9:
            return None
        ioff=start_off+(ins.address-text_va(start_off))
        if ins.mnemonic=='mov':
            parts=[x.strip() for x in ins.op_str.split(',')]
            if len(parts)==2 and (parts[1]==hex(oldlen) or parts[1]==str(oldlen)):
                r=norm_reg(parts[0]); lenregs.add(r); lenreg_imm[r]=ioff+ins.size-4
        if ins.mnemonic!='mov': continue
        m=re.search(r'\[rsp \+ (0x[0-9a-f]+)\]', ins.op_str)
        if not m: continue
        disp=int(m.group(1),16); rhs=norm_reg(ins.op_str.split(',')[-1].strip())
        iend=ioff+ins.size
        if 'byte ptr' in ins.op_str and rhs=='2' and tagdisp is None:
            tagdisp=disp; end_off=max(end_off,iend)
        elif 'qword ptr' in ins.op_str and rhs=='rax' and ptrdisp is None:
            ptrdisp=disp; end_off=max(end_off,iend)
        elif 'qword ptr' in ins.op_str and (rhs==hex(oldlen) or rhs==str(oldlen) or rhs in lenregs) and lendisp is None:
            lendisp=disp; end_off=max(end_off,iend)
            lenimm=(ioff+ins.size-4) if (rhs==hex(oldlen) or rhs==str(oldlen)) else lenreg_imm.get(rhs)
        if ptrdisp is not None and lendisp is not None and tagdisp is not None:
            X=lendisp-16
            if ptrdisp==X+8 and X==tagdisp:
                return (X,end_off,[lenimm] if lenimm is not None else [])
    return None


REGNUM={'rax':0,'rcx':1,'rdx':2,'rbx':3,'rsp':4,'rbp':5,'rsi':6,'rdi':7,'r8':8,'r9':9,'r10':10,'r11':11,'r12':12,'r13':13,'r14':14,'r15':15}
def parse_stores_v3(start_off, oldlen):
    code = bytes(data[start_off:start_off+600])
    insns = list(md.disasm(code, text_va(start_off)))
    lenregs=set(); lenreg_imm={}; ptrregs={'rax'}; stores={}
    for ins in insns:
        if ins.mnemonic=='jmp' and ins.bytes and ins.bytes[0]==0xe9:
            return None
        ioff=start_off+(ins.address-text_va(start_off))
        if ins.mnemonic=='mov':
            parts=[x.strip() for x in ins.op_str.split(',')]
            if len(parts)==2 and parts[1]=='rax': ptrregs.add(norm_reg(parts[0]))
            if len(parts)==2 and (parts[1]==hex(oldlen) or parts[1]==str(oldlen)):
                r=norm_reg(parts[0]); lenregs.add(r); lenreg_imm[r]=ioff+ins.size-4
        if ins.mnemonic!='mov' or 'qword ptr [' not in ins.op_str: continue
        m=re.search(r'\[(\w+) \+ (0x[0-9a-f]+)\]', ins.op_str)
        if not m: continue
        base=m.group(1); disp=int(m.group(2),16); rhs=norm_reg(ins.op_str.split(',')[-1].strip())
        if (base,disp) in stores: continue
        kind=None; imm=None
        if rhs==hex(oldlen) or rhs==str(oldlen):
            kind='len'; imm=ioff+ins.size-4
        elif rhs in lenregs:
            kind='len'; imm=lenreg_imm.get(rhs)
        elif rhs in ptrregs: kind='ptr:'+rhs
        if kind:
            stores[(base,disp)]=(kind,ioff+ins.size,rhs,imm)
            for (b0,o),(k0,e0,r0,im0) in list(stores.items()):
                if k0=='len' and (b0,o+8) in stores and stores[(b0,o+8)][0].startswith('ptr:') and (b0,o+16) in stores and stores[(b0,o+16)][0]=='len':
                    preg=stores[(b0,o+8)][2]; end=max(e0,stores[(b0,o+8)][1],stores[(b0,o+16)][1])
                    imms=[]
                    for d in (o,o+16):
                        v=stores[(b0,d)][3]
                        if v is not None and v not in imms: imms.append(v)
                    return (b0,o,preg,end,imms)
    return None

def parse_jmp_tail(start_off, oldlen):
    code = bytes(data[start_off:start_off+400])
    insns = list(md.disasm(code, text_va(start_off)))
    lenreg=None; mov_off=None; imm_off=None
    for ins in insns:
        if ins.mnemonic=='jmp' and ins.bytes and ins.bytes[0]==0xe9:
            if lenreg is None: return None
            ioff=start_off+(ins.address-text_va(start_off))
            return (lenreg, int(ins.op_str,16), ioff+ins.size, imm_off, mov_off)
        if ins.mnemonic=='mov':
            parts=[x.strip() for x in ins.op_str.split(',')]
            if len(parts)==2 and (parts[1]==hex(oldlen) or parts[1]==str(oldlen)) and norm_reg(parts[0]) not in ('rdi','rsi','rax'):
                lenreg=norm_reg(parts[0])
                mov_off=start_off+(ins.address-text_va(start_off)); imm_off=mov_off+len(ins.bytes)-4
    return None

def enc_lenstore(base,disp,imm):
    if base=='rsp': return b'\x48\xc7\x84\x24'+struct.pack('<i',disp)+struct.pack('<I',imm)
    reg=REGNUM[base]; rex=0x48|(1 if reg>=8 else 0)
    if -128<=disp<128: return bytes([rex,0xc7,0x40|(reg&7)])+struct.pack('<b',disp)+struct.pack('<I',imm)
    return bytes([rex,0xc7,0x80|(reg&7)])+struct.pack('<i',disp)+struct.pack('<I',imm)
def enc_ptrstore(base,disp,preg):
    reg=REGNUM[preg]; rex=0x48|(4 if reg>=8 else 0)
    if base=='rsp': return bytes([rex,0x89,0x80|((reg&7)<<3)|4,0x24])+struct.pack('<i',disp)
    breg=REGNUM[base]; rex|=(1 if breg>=8 else 0)
    if -128<=disp<128: return bytes([rex,0x89,0x40|((reg&7)<<3)|(breg&7)])+struct.pack('<b',disp)
    return bytes([rex,0x89,0x80|((reg&7)<<3)|(breg&7)])+struct.pack('<i',disp)
def enc_lea_pool(preg,pva,insn_off):
    reg=REGNUM[preg]; rex=0x48|(4 if reg>=8 else 0)
    return bytes([rex,0x8d,0x05|((reg&7)<<3)])+struct.pack('<i', pva-(text_va(insn_off)+7))

def find_mov_edi(site_off, oldlen, back=140):
    lo=max(TEXT_OFF, site_off-back)
    for p in range(site_off-1, lo-1, -1):
        if data[p]==0xBF:
            v,=struct.unpack_from('<I', data, p+1)
            if v==oldlen: return p
    return None

compact_count=0
jobs=[]
entry_status={}
for off,en,ru in E:
    oldlen=len(en.encode()); pva,nlen=addr_of[off]
    cs=[(f,l,t) for f,l,t in chunk_sites if off<=t<off+oldlen]
    st=[]
    if cs:
        cs.sort()
        groups=[]; cur=[cs[0]]
        for s in cs[1:]:
            if s[0]-cur[-1][0]<=800: cur.append(s)
            else: groups.append(cur); cur=[s]
        groups.append(cur)
        for g in groups:
            first=g[0][0]
            f0=find_mov_edi(first, oldlen)
            if f0 is None:
                st.append(f"chunk@{first} no-mov-edi"); continue
            parsed=parse_stores(f0, oldlen)
            if not parsed:
                p2=parse_stores_v2(f0, oldlen)
                if not p2:
                    p3=parse_stores_v3(f0, oldlen)
                    if p3:
                        base3,o3,preg3,end3,imms3=p3
                        s1=enc_lenstore(base3,o3,nlen)
                        s2=enc_lea_pool(preg3,pva,f0+len(s1))
                        s3=enc_ptrstore(base3,o3+8,preg3)
                        s4=enc_lenstore(base3,o3+16,nlen)
                        seq3=(s1+s2+s3+s4).ljust(end3-f0, b'\x90')
                        jobs.append(dict(kind='V3',off=off,f0=f0,c0=first,end=end3,base=base3,o=o3,preg=preg3,pva=pva,nlen=nlen,imms=imms3))
                        windows.append((f0,end3,off)); compact_count+=1
                        st.append(f"compactV3@{f0} base={base3} o={o3:#x} preg={preg3} win={end3-f0}")
                        continue
                    p4=parse_jmp_tail(f0, oldlen)
                    if p4:
                        lenreg4,tgt4,jend4,imm4,movoff4=p4
                        lr=REGNUM[lenreg4]
                        s1=(bytes([0x41]) if lr>=8 else b'')+bytes([0xb8+(lr&7)])+struct.pack('<I',nlen)
                        s2=enc_lea_pool('rax',pva,f0+len(s1))
                        jmp_off4=f0+len(s1)+len(s2)
                        s3=b'\xe9'+struct.pack('<i', tgt4-(text_va(jmp_off4)+5))
                        seq4=(s1+s2+s3).ljust(jend4-f0, b'\x90')
                        jobs.append(dict(kind='V4',off=off,f0=f0,c0=first,end=jend4,mov_off=movoff4,imm_off=imm4,tgt=tgt4,pva=pva,nlen=nlen))
                        windows.append((f0,jend4,off)); compact_count+=1
                        st.append(f"compactV4@{f0} lenreg={lenreg4} win={jend4-f0}")
                        continue
                    st.append(f"chunk@{first} no-stores movedi={f0}"); continue
                X2,end2,imms2=p2
                window2=bytes(data[f0:end2])
                if b'\xff\x15' not in window2 and b'\xe8' not in window2:
                    st.append(f"chunk@{first} v2-no-call"); continue
                lea2=f0+12
                seq2=(b'\x48\x8d\x05'+struct.pack('<i', pva-(text_va(lea2)+7)) + b'\x48\x89\x84\x24'+struct.pack('<i',X2+8) + b'\x48\xc7\x84\x24'+struct.pack('<i',X2+16)+struct.pack('<I',nlen) + b'\xc6\x84\x24'+struct.pack('<i',X2)+b'\x02').ljust(end2-f0, b'\x90')
                assert len(seq2)==end2-f0
                jobs.append(dict(kind='V2',off=off,f0=f0,c0=first,end=end2,X=X2,pva=pva,nlen=nlen,imms=imms2))
                windows.append((f0,end2,off))
                compact_count+=1
                st.append(f"compactV2@{f0} X={X2:#x} win={end2-f0}")
                continue
            X,end_off,imms1=parsed
            window=bytes(data[f0:end_off])
            if b'\xff\x15' not in window and b'\xe8' not in window:
                st.append(f"chunk@{first} no-call-in-window"); continue
            if not (f0 <= first < end_off):
                st.append(f"chunk@{first} outside-window"); continue
            lea_off=f0+12
            disp = pva - (text_va(lea_off)+7)
            b1 = b'\x48\xc7\x84\x24'+struct.pack('<i',X)+struct.pack('<I',nlen)
            b2 = b'\x48\x8d\x05'+struct.pack('<i',disp)
            b3 = b'\x48\x89\x84\x24'+struct.pack('<i',X+8)
            b4 = b'\x48\xc7\x84\x24'+struct.pack('<i',X+16)+struct.pack('<I',nlen)
            seq=b1+b2+b3+b4
            seq=seq.ljust(end_off-f0, b'\x90')
            vins=list(md.disasm(seq[:len(b1)+len(b2)+len(b3)+len(b4)], text_va(f0)))
            if len(vins)!=4:
                st.append(f"chunk@{first} compact-validate-fail"); continue
            jobs.append(dict(kind='V1',off=off,f0=f0,c0=first,end=end_off,X=X,pva=pva,nlen=nlen,imms=imms1))
            windows.append((f0,end_off,off))
            compact_count+=1
            st.append(f"compact@{f0} X={X:#x} win={end_off-f0}")
    entry_status[off]=st
print("compact windows:", compact_count)
for off,st in entry_status.items():
    if st: print(off, st)

def in_window(f):
    return any(a<=f<b for a,b,_ in windows)

trampolines=[]  # (push_site_off, call_off, nlen, entry_off)
lea_cands=[]  # (site, tlen, off, imm_off, dist, kind)
SPECIAL_OFFS={7342384,7342394,7342412,7342421,7342441,7342451,7342468,7342550,7342564,7342600,7342868,7346449,7346460,7348056}
SPECIAL_REGIONS=[(87590850,87591200),(87597190,87597230),(87592845,87592880),(87691030,87691070),(87716460,87716490)]
special_done=set()
for off,en,ru in E:
    if off<7338000 or off>7350100: continue
    oldlen=len(en.encode()); pva,nlen=addr_of[off]
    for (f,l) in lea_by_target.get(off,[]):
        if in_window(f): continue
        if not (86_000_000 <= f <= 88_500_000): continue
        if off in (7339935,7339944):
            disp = pva - (text_va(f)+l)
            disp_off = f + (3 if l==7 else 2)
            patches.append((disp_off, struct.pack('<i',disp), f"lea disp special {off}"))
            # byte-pattern search for lea r14,[rcx+rcx*2+6] = 4d8d744906 near sites
            pat=bytes.fromhex('4d8d744906')
            lo=max(TEXT_OFF,f-80); hi=f+32
            idx=orig_b.find(pat,lo,hi)
            if idx>=0 and idx not in special_done:
                special_done.add(idx)
                patches.append((idx, bytes.fromhex('4d8d74890c'), "special lea r14 len formula 12+5*rcx"))
                print(f"special r14 patch @{idx} for {off}")
            continue
        if off in SPECIAL_OFFS and any(a<=f<=b for a,b in SPECIAL_REGIONS):
            disp = pva - (text_va(f)+l)
            patches.append((f + (3 if l==7 else 2), struct.pack('<i',disp), f"lea disp special-region {off}"))
            continue
        cands=len_candidates(f, oldlen)
        if not cands:
            print(f"LEA no-len @{off} site={f} en={en[:40]!r}")
            continue
        cands.sort()
        seen_imm=set()
        for dist, imm_off, kind, encsize in cands:
            if imm_off in seen_imm: continue
            seen_imm.add(imm_off)
            lea_cands.append((f,l,off,imm_off,dist,kind))
            if len(seen_imm)>=4: break

# global greedy assignment
edges=sorted(lea_cands, key=lambda x:x[4])
site_assign={}   # (f,off) -> (imm_off,kind)
imm_owner={}     # imm_off -> off
for (f,l,off,imm_off,dist,kind) in edges:
    if (f,off) in site_assign: continue
    if imm_off in imm_owner and imm_owner[imm_off]!=off: continue
    site_assign[(f,off)]=(imm_off,kind)
    imm_owner[imm_off]=off
a_count=0
# group sites by entry
sites_by_entry={}
for (f,l,off,imm_off,dist,kind) in lea_cands:
    sites_by_entry.setdefault((f,off), []).append((f,l,off,imm_off,dist,kind))
patched_imm=set()
for (f,off), lst in sites_by_entry.items():
    l=lst[0][1]
    en = next(e for o,e,r in E if o==off)
    pva,nlen=addr_of[off]
    disp_patch=(f+(3 if l==7 else 2), struct.pack('<i', pva-(text_va(f)+l)), f"lea disp {off}")
    if (f,off) in site_assign:
        imm_off,kind = site_assign[(f,off)]
        if kind=='push8' and nlen>=128:
            pp = imm_off-1
            handled=False
            if data[pp]==0x6a and data[pp+2]==0x50 and data[pp+3:pp+5]==b'\x6a\x00' and data[pp+5:pp+7]==b'\x6a\x00' and data[pp+7]==0xe8:
                trampolines.append(('A',pp,pp+7,nlen,off,None))
                windows.append((pp,pp+12,off)); handled=True
                print(f"TRAMP-A @{off} push@{pp} newlen={nlen}")
            elif data[pp]==0x6a and data[pp+2]==0x50 and data[pp+3]==0xff and data[pp+4]==0x15:
                gd,=struct.unpack_from('<i',data,pp+5)
                got_target=text_va(pp+3)+6+gd
                trampolines.append(('B',pp,pp+3,nlen,off,got_target))
                windows.append((pp,pp+9,off)); handled=True
                print(f"TRAMP-B @{off} push@{pp} newlen={nlen} got={got_target:#x}")
            if handled:
                patches.append(disp_patch); a_count+=1; continue
            print(f"LEA push8-too-long no-pattern @{off} site={f} push@{pp} bytes={bytes(data[pp:pp+12]).hex()}")
            continue
        patches.append(disp_patch)
        if imm_off not in patched_imm:
            patched_imm.add(imm_off)
            if kind=='push8':
                patches.append((imm_off, struct.pack('<B',nlen), f"lea len8 {off}"))
            else:
                patches.append((imm_off, struct.pack('<I',nlen), f"lea len {off} kind={kind}"))
        a_count+=1
    else:
        # shared len with same entry?
        if any(imm_owner.get(c[3])==off for c in lst):
            patches.append(disp_patch); a_count+=1
            print(f"LEA shared-len disp-only @{off} site={f}")
        else:
            print(f"LEA unassigned @{off} site={f} cands={[(c[3],c[5]) for c in lst]}")
print("lea patches:", a_count, "trampolines:", len(trampolines))

# trampoline code append area (after pool strings)
tramp_bytes=bytearray()
for t in trampolines:
    typ,pp,call_off,nlen,off,got_target = t
    t_va = POOL_VA + len(pool) + len(tramp_bytes)
    win = 12 if typ=='A' else 9
    rel_site = t_va - (text_va(pp)+5)
    site_seq = (b'\xe9'+struct.pack('<i',rel_site)).ljust(win,b'\x90')
    patches.append((pp, site_seq, f"tramp jmp {typ} {off}"))
    if typ=='A':
        rel_back = text_va(call_off) - (t_va+15)
        tb = b'\x68'+struct.pack('<I',nlen)+b'\x50\x6a\x00\x6a\x00\xe9'+struct.pack('<i',rel_back)+b'\x90'
    else:
        rel_got = got_target - (t_va+6+6)
        tb = b'\x68'+struct.pack('<I',nlen)+b'\x50\xff\x15'+struct.pack('<i',rel_got)+b'\x90\x90\x90\x90'
    assert len(tb)==16, len(tb)
    tramp_bytes += tb

import os as _os
def build_helper(job, hva):
    nlen=job['nlen']; b=bytearray()
    if not _os.environ.get('PATCH_STORE_ONLY'):
        b+=b'\xfc\x51\x56\x57'
        b+=b'\x48\x8d\x35'+struct.pack('<i', job['pva']-(hva+4+7))
        b+=b'\x48\x89\xc7'
        b+=b'\xb9'+struct.pack('<I',nlen)
        b+=b'\xf3\xa4'
        b+=b'\x5f\x5e\x59'
    if not _os.environ.get('PATCH_HELPER_STORES'):
        b+=b'\xc3'; return bytes(b)
    _comp=int(_os.environ.get('PATCH_STORE_COMP','8'))
    if job['kind']=='V1':
        X=job['X']
        b+=b'\x48\xc7\x84\x24'+struct.pack('<i',X+_comp)+struct.pack('<I',nlen)
        b+=b'\x48\x89\x84\x24'+struct.pack('<i',X+8+_comp)
        b+=b'\x48\xc7\x84\x24'+struct.pack('<i',X+16+_comp)+struct.pack('<I',nlen)
    elif job['kind']=='V2':
        X=job['X']
        b+=b'\x48\x89\x84\x24'+struct.pack('<i',X+8+_comp)
        b+=b'\x48\xc7\x84\x24'+struct.pack('<i',X+16+_comp)+struct.pack('<I',nlen)
        b+=b'\xc6\x84\x24'+struct.pack('<i',X+_comp)+b'\x02'
    elif job['kind']=='V3':
        base=job['base']; o=job['o']; preg=job['preg']; adj=_comp if base=='rsp' else 0
        b+=enc_lenstore(base,o+adj,nlen)
        b+=enc_ptrstore(base,o+8+adj,preg)
        b+=enc_lenstore(base,o+16+adj,nlen)
    b+=b'\xc3'
    return bytes(b)

_clen={f:l for f,l,t in chunk_sites}

def _is_chunk_insn(ins):
    op=ins.op_str
    if ins.mnemonic=='movabs': return True
    if 'xmmword ptr [rip' in op and ins.mnemonic.startswith('mov'): return True
    if ins.mnemonic.startswith('mov') and '[rax' in op and '[rsp' not in op: return True
    return False

for job in jobs:
    job.setdefault('clen', _clen.get(job['c0'],7))
    hva=POOL_VA+len(pool)+len(tramp_bytes)
    hb=build_helper(job,hva)
    tramp_bytes+=hb
    c0=job['c0']
    rel=hva-(text_va(c0)+5)
    if job['kind']=='V4':
        send=job['mov_off']
        site=(b'\xe8'+struct.pack('<i',rel)).ljust(send-c0, b'\x90')
        patches.append((c0, site, f"compactHelper V4 {job['off']}"))
        patches.append((job['imm_off'], struct.pack('<I',job['nlen']), f"compactLenReg {job['off']}"))
    else:
        clen=job.get('clen',7)
        patches.append((c0, (b'\xe8'+struct.pack('<i',rel)).ljust(clen,b'\x90'), f"compactHelper {job['kind']} {job['off']}"))
        for ins in md.disasm(bytes(data[c0:job['end']]), text_va(c0)):
            if _is_chunk_insn(ins):
                ioff=c0+(ins.address-text_va(c0))
                if ioff==c0: continue
                patches.append((ioff, b'\x90'*ins.size, f"compactNOP {job['off']}"))
        for imm_off in job.get('imms',[]):
            patches.append((imm_off, struct.pack('<I',job['nlen']), f"compactLenImm {job['off']}"))
    assert data[job['f0']]==0xBF, (job, data[job['f0']])
    patches.append((job['f0']+1, struct.pack('<I',job['nlen']), f"compactAlloc {job['off']}"))
print(f"compact jobs={len(jobs)} helper bytes={len(tramp_bytes)}")

pool_total = bytes(pool)+bytes(tramp_bytes)
print(f"pool_total={len(pool_total)} (tramp {len(tramp_bytes)})")

def RUo(o): return next(r for oo,e,r in E if oo==o)
def RUL(o): return len(RUo(o).encode())
def HP(off, exp, new, label):
    assert bytes(data[off:off+len(exp)])==exp, (label, off, bytes(data[off:off+16]).hex())
    patches.append((off, new, label))
for fo in (87590901,87590989):
    HP(fo, bytes.fromhex('488d0cc04883c109'), b'\x48\x8d\x0c\xc5'+struct.pack('<I',RUL(7342412)), f"SP1 conn formula @{fo}")
for fo in (87590944,87591032):
    HP(fo, bytes.fromhex('ba0a000000'), b'\xba'+struct.pack('<I',RUL(7342384)), f"SP2 notlisted len @{fo}")
HP(87591074, bytes.fromhex('b80a000000'), b'\xb8'+struct.pack('<I',RUL(7342441)), "SP3 configured len")
HP(87591079, bytes.fromhex('ba14000000'), b'\xba'+struct.pack('<I',RUL(7342421)), "SP3 listedkey len")
HP(87591122, bytes.fromhex('488d04850d000000'), b'\x48\x8d\x04\x85'+struct.pack('<I',RUL(7342468)), "SP4 login formula")
HP(87597197, bytes.fromhex('89c1c1e1044883c111'), b'\x48\x8d\x0c\xc5'+struct.pack('<I',RUL(7342868))+b'\x90', "SP5 omni formula")
HP(87592852, bytes.fromhex('4c8d0c804983c109'), b'\x4d\x8d\x4c\x45'+struct.pack('<B',RUL(7342564))+b'\x90'*3, "SP6 save formula")
HP(87691035, bytes.fromhex('4989c14983f10b'), b'\x4d\x8d\x4c\x45'+struct.pack('<B',RUL(7346449))+b'\x90'*2, "SP7 pause formula")
HP(87716462+3, struct.pack('<i', struct.unpack_from('<i',data,87716462+3)[0]), struct.pack('<i', IP_PARTNER_PVA-(text_va(87716462)+7)), "SP8 IPs partner lea")
# SP9: bar label "Auto-rotate" (11 bytes, inline stack tag at rsp+0x50) -> "Авто-IP" (11 bytes)
if not _os.environ.get('PATCH_NO_SP9'):
    HP(0x5383a1a, b'Auto-rot', 'Авто'.encode(), "SP9 auto-rotate inline qword")
    HP(0x5383a2b, b'tate', b'-IP\x00', "SP9 auto-rotate inline dword")
HP(87716480, bytes.fromhex('4883f003'), b'\x48\x83\xf0\x0f', "SP8 IPs xor const 15")


import os as _os
STAGE=int(_os.environ.get('PATCH_STAGE','4'))
CMAXFO=int(_os.environ.get('PATCH_COMPACT_MAXFO','999999999'))
CMINFO=int(_os.environ.get('PATCH_COMPACT_MINFO','0'))
def _keep(pp):
    ds=pp[2]
    if ds.startswith('compact') and STAGE>=3 and (pp[0]>=CMAXFO or pp[0]<CMINFO): return False
    if _os.environ.get('PATCH_SKIP_HELPER') and ds.startswith('compactHelper'): return False
    if STAGE>=4: return True
    if ds.startswith('rela'): return STAGE>=1
    if ds.startswith('lea') or ds.startswith('tramp') or ds.startswith('special'): return STAGE>=2
    if ds.startswith('compact'): return STAGE>=3
    if ds.startswith('SP'): return STAGE>=4
    return True
patches=[pp for pp in patches if _keep(pp)]
print(f"STAGE={STAGE} patches kept={len(patches)}")
patches.sort()
prev_end=-1; overlaps=0
for fo,bs,ds in patches:
    if fo < prev_end:
        print("OVERLAP", fo, ds); overlaps+=1
    prev_end=max(prev_end, fo+len(bs))
print("overlaps:", overlaps, "total patch chunks:", len(patches))

for off,en,ru in E:
    has=False
    if off in rela_by_add: has=True
    if lea_by_target.get(off) and 7338000<=off<=7350100: has=True
    if any(w[2]==off for w in windows): has=True
    if not has:
        print(f"UNPATCHED entry @{off} {en[:60]!r}")

_dump=_os.environ.get('PATCH_DUMP_RANGE')
if _dump:
    a,b=[int(x,16) for x in _dump.split('-')]
    for fo,bs,ds in patches:
        if a<=fo<=b: print(f"PATCH {hex(fo)} {len(bs)}B {ds}")

if DRY:
    print("DRY RUN - not writing")
    sys.exit(0)

for fo,bs,ds in patches:
    data[fo:fo+len(bs)]=bs
if len(data)<pool_off: data.extend(b'\x00'*(pool_off-len(data)))
assert len(data)==pool_off
data.extend(pool_total)
phoff,=struct.unpack_from('<Q', data, 0x20)
p10=phoff+10*56
struct.pack_into('<IIQQQQQQ', data, p10, 1,5,pool_off,POOL_VA,POOL_VA,len(pool_total),len(pool_total),0x1000)
open(PATH,'wb').write(bytes(data))
print(f"WROTE {PATH} newsize={len(data)}")
