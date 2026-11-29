# Малая Охта 2027–2035

Командный проект ИДУ ИТМО по дисциплине «Формирование пространственного видения города». Стратегия связывает жилые кварталы, парки, метро и действующие районные площадки с берегами Невы и Оккервиля. Территория мероприятий — МО Малая Охта.

- [Стратегия и проектные предложения](docs/strategy.md)
- [Диагностика](docs/diagnostics.md) · [международные ориентиры](docs/world_cases.md)
- [Положение в городе](presentations/assets/okhta_context.png) · [карта модулей](presentations/assets/okhta_modules.png) · [карта подходов](presentations/assets/okhta_routes.png) · [карта доступности](presentations/assets/okhta_access.png)
- [Презентация к защите (PDF)](presentations/malaya-okhta-2027-2035.pdf) · [Figma Slides](https://www.figma.com/slides/wRxxBggcPITfWAcEdZ3O6f) · [сценарий слайдов](presentations/slides.md)
- [Каталог данных](docs/data_catalog.md) · [рабочая проверка источников и правовых оснований](docs/source_review.md)

В первой очереди предлагаем обновить подход к Оккервилю от Казанской улицы через Гранитную, устроить место для отдыха у Невы, благоустроить двор на Казанской и запустить программу встреч и занятий в библиотеке «Малоохтинская».

## Воспроизведение

Из корня репозитория. Для расчетов используются три совместимых окружения Python 3.12.

```bash
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r requirements.txt
uv venv --python 3.12 .venv-objectnat
uv pip install --python .venv-objectnat/bin/python 'iduedu[io]==2.2.0' 'ObjectNat==2.1.0'
uv venv --python 3.12 .venv-blocksnet
uv pip install --python .venv-blocksnet/bin/python 'blocksnet[torch]==1.0.0a9' \
  'iduedu==0.4.1' 'torch==2.15.0+cpu' \
  --extra-index-url https://download.pytorch.org/whl/cpu --index-strategy unsafe-best-match
```

Установку выполняют один раз. Откройте [ноутбук 05](notebooks/05_strategy.ipynb) на ядре основной среды или выполните команды.

```bash
.venv/bin/python scripts/process.py
.venv/bin/python scripts/pilot_maps.py
.venv/bin/python scripts/validate.py
.venv/bin/python scripts/check_numbers.py
.venv/bin/python scripts/check_numbers.py --control
```

Последняя команда должна завершиться с кодом 1. Для расчета достаточно зафиксированного в репозитории производного среза OSM. PNG используют подложку Esri. Опция `process.py --refresh-walk` заново выделяет атрибуты из локального файла `data/raw/okhta-2026-11-29.osm`, который не входит в репозиторий. Для пересборки вспомогательного PPTX и сценария слайдов выполнить `npm ci --prefix presentations`, затем `node presentations/build_deck.js`. Сборка использует Pillow из проектного окружения `.venv`. Для кликабельных разделов в PDF после экспорта из LibreOffice выполнить `node presentations/link_pdf.js исходный.pdf итоговый.pdf` с доступным модулем `pdf-lib` (он входит в среду Codex).

Карты и исходные дорожные данные содержат сведения OpenStreetMap, © OpenStreetMap contributors, ODbL. [Условия использования OSM](https://www.openstreetmap.org/copyright)
