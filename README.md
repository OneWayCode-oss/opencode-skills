# opencode-custom

Всё, что было настроено и сделано для OpenCode, собрано здесь.

## Структура

```
~/opencode-custom/
├── README.md                          этот файл
├── skills/
│   ├── docx/                          скилл для работы с документами Word (.docx)
│   │   ├── SKILL.md
│   │   ├── references/docx-js-cheatsheet.md
│   │   ├── scripts/                   extract_text.py, merge_runs.py, comment.py, validate.py и др.
│   │   ├── node_modules/              npm-пакет docx (v9)
│   │   ├── package.json / package-lock.json
│   │   └── LICENSE.txt                лицензия Apache 2.0 (исходный скилл Anthropic)
│   ├── computer-use/                  скилл computer use в стиле Hermes (через cua-driver MCP)
│   │   └── SKILL.md                   захват окна/экрана, element_token, клики/ввод, проверка, безопасность
│   ├── grill-me/                      скилл допроса перед работой
│   │   └── SKILL.md                   уточняет требования и данные раундами, пока не останется допущений
│   ├── presentations/                 скилл простых редактируемых презентаций .pptx
│   │   └── SKILL.md                   уточнение запроса, python-pptx, картинки, пресеты, валидация
│   └── vmware/                        скилл работы с VMware Workstation 26 на этом хосте
│       └── SKILL.md                   vmrun/vmcli, MCP vmware, скриншоты гостя, управление GUI через vm-gui
├── bin/
│   ├── pandoc                         статический pandoc 3.14
│   └── vm-gui                         XTest-автоматизация мыши/клавиатуры для окна VMware (python-xlib)
├── config/
│   ├── playwright-mcp.json            фрагмент конфигурации MCP-сервера Playwright (браузер)
│   └── vmware-mcp.json                фрагмент конфигурации MCP-сервера VMware (vmcli)
└── docs/
    ├── Практическое занятие 10 (выполнено).docx
    └── Пр3_МДК0102.docx
```

## Как это подключено

- **Скиллы `docx` и `grill-me`** подключаются в `~/.config/opencode/opencode.jsonc` через массив `skills`:
  ```jsonc
  "skills": ["~/opencode-custom/skills"]
  ```
- **Браузер (Playwright MCP)** настроен в том же `opencode.jsonc` в разделе `mcp.servers.playwright`. Использует установленный Google Chrome. Проверить статус: `opencode mcp list`.
  Копия фрагмента конфигурации лежит в `config/playwright-mcp.json`.
- **pandoc** лежит в `bin/pandoc`, а для удобства на него сделана ссылка `~/.local/bin/pandoc` (эта папка уже есть в `PATH`), поэтому команда `pandoc` работает как раньше.
- **VMware Workstation** настроен в `opencode.jsonc` как MCP-сервер `vmware` (`community-vmware-desktop-hypervisor-mcp`, установлен через pipx, `VMCLI_SEARCH_PATHS=/home/oneway/vmware`). Проверить: `opencode mcp list`. Для GUI-ввода в окно VMware используется `bin/vm-gui` (python-xlib XTest, `DISPLAY=:1`). Скилл `vmware` описывает инвентарь ВМ (`~/vmware`: AstraSE, RHEL 9, Windows 11 x64), скриншоты через `vmrun captureScreen`/`vmcli MKS captureScreenshot` и гостевые команды. Пароль шифрования ВМ Windows 11 и учётные данные гостей не хранятся в файлах — запрашиваются у пользователя при необходимости.
- **Computer Use (cua-driver)** настроен в `opencode.jsonc` как MCP-сервер `cua-driver`: `/home/oneway/.local/bin/cua-driver mcp` с `CUA_DRIVER_RS_ENABLE_WAYLAND=1` (на KDE Wayland без этой переменной видны только X11-окна). Бинарник `cua-driver 0.76.3` установлен в `~/.cua-driver` (симлинк `~/.local/bin/cua-driver`), включён `cua-driver kwin-capture on`. Проверить: `opencode mcp list` (должен быть `cua-driver connected`) и `cua-driver doctor`. Скилл `computer-use` — русскоязычная адаптация Hermes-подхода под OpenCode; официальный пакет cua-driver подключён в `~/.config/opencode/skills/cua-driver`. На этом хосте для нативных Wayland-окон без KWin helper'а используется `bring_to_front` + desktop-scope ввод (`delivery_mode:"foreground"`); для веб-страниц — Playwright MCP.

## Использование скилла docx

```bash
# чтение текста из .docx
python3 ~/opencode-custom/skills/docx/scripts/extract_text.py файл.docx

# проверка структуры .docx
python3 ~/opencode-custom/skills/docx/scripts/office/validate.py файл.docx

# создание документа через docx-js
NODE_PATH="$HOME/opencode-custom/skills/docx/node_modules" node script.js

# конвертация в markdown через pandoc (если нужно)
pandoc -t markdown файл.docx
```

Зависимости: `python-docx`, `lxml`, `defusedxml` (установлены в системе), `docx` (npm, лежит в `skills/docx/node_modules`), `pandoc` (в `bin/`), `pdftoppm` (системный Poppler).

LibreOffice (`soffice`) в системе не установлен, поэтому конвертация в PDF для визуальной проверки, `.doc → .docx` и `accept_changes.py` недоступны. Для проверки документов используются `validate.py` и `extract_text.py`.

## Использование скилла grill-me

Скилл заставляет агента сначала допросить тебя раундами вопросов (с рекомендациями) и только после подтверждения приступать к работе. Находит факты сам, спрашивает только решения и недостающие данные.

- Явно подключить: `@grill-me` в сообщении или сказать «grill me» / «допроси меня» / «уточни требования».
- Агент также может подключить его сам, если задача неочевидная и не хватает деталей.
- Заканчивается, когда все вопросы закрыты: агент присылает краткое резюме договорённостей и ждёт подтверждения перед стартом.

## Использование скилла presentations

Скилл делает простые редактируемые презентации `.pptx` (16:9) через `python-pptx`. Сначала уточняет недостающие данные одним коротким раундом (если не сказано «без вопросов»), затем генерирует и проверяет файл валидатором.

- Вызов: `@presentations` или «сделай презентацию на тему …».
- По умолчанию — максимально просто и стандартно, без навязанного оформления; стиль/пресеты/шаблон применяются только по запросу.
- Поддерживает картинки из интернета (если дана только тема), заметки к слайдам и пользовательский шаблон `.pptx`.

