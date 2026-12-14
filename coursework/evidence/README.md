# Реальные локальные проверки

- python-tests.txt, pytest.xml — 62 теста, 98,29% общего coverage.
- budget-metrics.json — LOC, SLOC, CC и coverage модуля расходов.
- coverage.json — полный машинный coverage (копия результата общего прогона).
- e2e-tests.txt, e2e.xml — 6 успешных Chromium-сценариев.
- catalog.png, ui-success.png — настоящий браузер, каталог и успешный заказ.
- ui-negative-control.png/txt — намеренное падение отсутствующего локатора.
- gate-controls.json — реальные ненулевые exit codes unit/coverage/security;
  critical finding синтетический и проверяет gate, не сканер.
- bandit.json — результат сканирования production Python-кода.
- npm-audit.json — аудит Newman tooling; critical=0, high/moderate остаются.
- newman-console.txt — консольный API-прогон.
- booker-results.json — HTTP-ответы и assertions без действующего токена.

Нет скриншотов Collection Runner GUI, GitHub Actions graph и настроек branch
protection. Их отсутствие обозначено в отчётах; локальные файлы их не заменяют.
