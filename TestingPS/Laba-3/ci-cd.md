# Запуск и внешняя приёмка CI

В комплект включён готовый workflow. Hosted CI и настройки защиты ветки
проверяются после загрузки в GitHub.
После загрузки в целевую ветку открыть Actions → coursework и проверить job graph.

Для скриншота «unit упал → build skipped» в отдельной временной ветке заменить
одно ожидание в test_shop.py на заведомо неверное. Запустить workflow, сохранить
скриншот checks=failed, build=skipped, после чего вернуть исходное ожидание.
Для coverage-демонстрации во временной ветке поднять fail_under выше фактического
coverage. Для security-демонстрации перед проверкой JSON создать results с
issue_severity=CRITICAL. Это отдельные демонстрационные изменения; они не нужны
для обычного зелёного набора. Локальные аналоги уже выполнены в gate-controls.json.

Администратору репозитория: Settings → Rules → Rulesets (либо Branches →
Branch protection), правило для main, Require a pull request before merging,
Require status checks to pass. Выбрать проверки workflow checks, integration,
browser, release-candidate после их первого запуска. Сохранить настройки и
сделать скриншот правила. Наличие YAML само по себе защиту ветки не включает.
Для чужого репозитория это делает владелец с правами администратора.

README содержит badge workflow. При другом репозитории заменить owner/repo.
Не утверждать, что pipeline запущен или main защищена, до получения доказательств.
