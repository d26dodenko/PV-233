# Практикум ПВ-233 · Краснобриж Дмитрий Олегович

[![coursework](https://github.com/d26dodenko/PV-233/actions/workflows/ci.yml/badge.svg?branch=krasnobrizh_dmitry)](https://github.com/d26dodenko/PV-233/actions/workflows/ci.yml)

Пять лабораторных работ по двум дисциплинам. Условия из main сохранены
в исходных файлах. Отчёты находятся по предметам, исполняемые модули и
общие проверки — в coursework/. Готовые отчёты для чтения и печати собраны
также в [REPORTS.html](REPORTS.html).

| Дисциплина | Работа | Материалы |
|---|---|---|
| Тестирование | №1: расчёт доставки | [Отчёт](TestingPS/Laba-1/report.md), [тесты](coursework/tests/unit/test_delivery.py) |
| Тестирование | API (файл Laba-2, заголовок №3) | [Отчёт](TestingPS/Laba-2/report.md), [результаты](TestingPS/Laba-2/results.md), [Postman](coursework/api) |
| Тестирование | №3: UI и CI/CD | [Отчёт](TestingPS/Laba-3/report.md), [магазин](coursework/trailshop), [E2E](coursework/tests/e2e/test_journey.py) |
| Спецификация | №1: критерии качества | [Отчёт](Specification/Laba-1/report.md), [код](coursework/budget/ledger.py), [трекер](Specification/Laba-1/tasks.md) |
| Архитектура | Итоговая: библиотека «Лист» | [Проектирование](Specification/Total/report.md), [ТЗ](Specification/Total/technical-specification.md), [Kanban](Specification/Total/kanban.md) |

## Установка и проверка

Требуются Python ≥3.11, uv; для Newman — Node.js 24 и npm.
Все команды выполняются из корня:

```bash
uv sync --locked
uv run pytest -v --cov --cov-report=term-missing --cov-report=json:artifacts/coverage.json
uv run ruff check coursework
uv run ruff format --check coursework
uv run python coursework/scripts/metrics.py
uv run python coursework/scripts/gate_demo.py
```

Фактический результат: 62 unit/HTTP теста PASS, coverage 98,29%; 6 E2E PASS.
В pytest по умолчанию E2E не включены, поскольку требуют запущенный сервер.
Для магазина открыть два терминала:

```bash
# Первый терминал: http://127.0.0.1:5050
uv run python -m coursework.trailshop.app
```

```bash
# Второй терминал
uv run playwright install --with-deps chromium
uv run pytest coursework/tests/e2e -v --browser chromium --screenshot only-on-failure --tracing retain-on-failure
```

SQLite-файл trailshop.db создаётся автоматически. Для сохранения сессий при
перезапуске задать SHOP_SECRET через окружение; без него ключ новый при каждом
старте и требуется повторный вход. SHOP_DB меняет путь к базе, PORT — порт.
Стенд слушает только loopback. Тестовые пароли и адреса синтетические.

API:

```bash
npm ci
npm run test:api
uv run python coursework/api/summarize.py
```

Ожидается ненулевой exit code Newman при расхождениях: в сохранённом прогоне
111 проверок, 6 ошибок валидации публичного сервиса. Cleanup работает даже
после упавших assertions. Скрипт summarize читает artifacts/newman-raw.json
и сохраняет протокол без временного token. В папке api есть экспорт окружения
для GUI Postman. Полный генератор коллекции также приложен.

## Подтверждения и границы

[evidence](coursework/evidence) содержит JUnit, coverage/metrics, протоколы,
результаты API, скриншоты успешного UI и намеренно ошибочного локатора,
отрицательные контроли трёх gates. [CI](.github/workflows/ci.yml) готов к загрузке.
npm gate блокирует critical; оставшиеся high/moderate инструментария отражены
в npm-audit.json. Магазин не использует Node-зависимости в runtime.

Внешние обязательные шаги: скриншот Postman Collection Runner, первый запуск
hosted CI, демонстрация skipped build и включение branch protection владельцем
репозитория. [Инструкция](TestingPS/Laba-3/ci-cd.md). Эти действия не заявлены
как выполненные. Badge отобразит состояние после загрузки в GitHub; при ином
репозитории следует заменить его URL.

Материалы докладов и запись ФИО в общие Google-таблицы в этот комплект не входят:
здесь выполнен объём пяти лабораторных по исходным заданиям.
