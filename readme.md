# NotesCreator

## 📦 Финальная архитектура

```
NotesCreator/
├─ assets/
│  └─ fonts/
│     ├─ abram-font4you.ttf
│     ├─ Brush font one.otf
│     ├─ Caveat-VariableFont_wght.ttf
│     └─ eskal_font4you.ttf
├─ examples/
│  ├─ note.md
│  └─ text.md
├─ handwriter/
│  ├─ config/               # dataclass-конфиги (шрифты, чернила, бумага, поля…)
│  │  ├─ __init__.py
│  │  ├─ decor.py
│  │  ├─ human.py
│  │  ├─ hyphen.py
│  │  ├─ page.py
│  │  └─ text.py
│  ├─ gui/
│  │  ├─ settings/                  # панель настроек, группы
│  │  │  ├─ __init__.py
│  │  │  ├─ background_group.py
│  │  │  ├─ binding_group.py
│  │  │  ├─ font_group.py
│  │  │  ├─ human_group.py
│  │  │  ├─ ink_group.py
│  │  │  ├─ layout_group.py         # wrap_tokens, геометрия
│  │  │  ├─ margins_group.py
│  │  │  ├─ page_group.py
│  │  │  ├─ seed_group.py
│  │  │  └─ widgets.py
│  │  ├─ __init__.py
│  │  ├─ export_dialog.py           # диалог экспорта
│  │  ├─ main_window.py             # окно, тулбар, превью, drag-n-drop
│  │  └─ preview_widget.py
│  ├─ render/
│  │  ├─ __init__.py                # Renderer — главный класс
│  │  ├─ background.py
│  │  ├─ effects.py
│  │  ├─ fonts.py                   # FontPool, варианты + worst-case wrap
│  │  ├─ geometry.py
│  │  ├─ glyphs.py
│  │  ├─ hyphen.py
│  │  └─ tokens.py
│  ├─ __init__.py
│  ├─ export.py                     # PNG-серии, PDF через Pillow
│  └─ markdown_parser.py
├─ output/
├─ presets/
├─ .gitignore
├─ main.py
├─ readme.md
└─ requirements.txt
```

## ✅ Что умеет

- 🖋 Несколько шрифтов с весами, смена на символ/слово/строку
- 📝 Markdown → рукопись с заголовками
- 📄 Клетчатая бумага, красная линия, поля
- 🎨 Чернила: палитра, нажим, выцветание, кляксы
- 👁 Живое превью с дебаунсом
- 💾 Пресеты (JSON), сброс к умолчанию
- 📤 Экспорт в PNG + PDF одним кликом
- 🖱 Drag-n-drop файлов (md, ttf, json)
- 💾 Запоминает геометрию окна и список шрифтов

## 💭 На случай если идеи вернутся

- **Картинки в Markdown** (`![alt](path)`) — вставка с искажениями «как наклеили»
- **Таблицы и блоки кода** — отдельные стили
- **Batch-режим** — папка с .md → папка с PDF, без GUI

## TODO

Я хочу перевести проект на PySide6 с темой qt-material.
pip install qt-material

Улучшить интерфес так как кнопки уходят за экран если окно открыто не на весь экран.

Так же сделать рефакторинг кода если в нем есть что улушчить и создать документ DOC.MD для того что бы описать весь код проекта.