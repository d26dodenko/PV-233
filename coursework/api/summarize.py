"""Публикует ответы без временных токенов, строит таблицу и баг-репорты."""

import json
from pathlib import Path

root = Path(__file__).resolve().parents[2]
cases = {case["id"]: case for case in json.loads((root / "coursework/api/cases.json").read_text())}
raw = json.loads((root / "artifacts/newman-raw.json").read_text())
rows = []
for execution in raw["run"]["executions"]:
    identifier = execution["item"]["name"].split()[0]
    case = cases[identifier]
    response = execution.get("response") or {}
    body = bytes(response.get("stream", {}).get("data", [])).decode("utf-8", errors="replace")
    if case["path"] == "/auth" and "token" in body:
        body = '{"token":"[redacted]"}'
    failures = [item["assertion"] for item in execution.get("assertions", []) if item.get("error")]
    rows.append(
        {
            **case,
            "actual": response.get("code"),
            "response": body,
            "failed_assertions": failures,
            "status": "FAIL" if failures else "PASS",
        }
    )
(root / "coursework/evidence/booker-results.json").write_text(
    json.dumps({"stats": raw["run"]["stats"], "cases": rows}, ensure_ascii=False, indent=2)
)
lines = [
    "# Протокол Restful-Booker",
    "",
    "Краснобриж Дмитрий Олегович, ПВ-233. Реальный прогон Newman; ответы сохранены без токена.",
    "",
    "| ID | Запрос | Тип | Вход | Ожидалось | Получено | Итог |",
    "|---|---|---|---|---|---|---|",
]
for item in rows:
    payload = json.dumps(item["body"], ensure_ascii=False) if item["body"] else "—"
    if len(payload) > 160:
        payload = payload[:157] + "… (полностью в cases.json)"
    lines.append(
        f"| {item['id']} | {item['method']} {item['path']} | {item['category']} | {payload} | {item['expected']} | {item['actual']} | {item['status']} |"
    )
lines += [
    "",
    "## Расхождения и баг-репорты",
    "",
    "Ожидания 400 для бизнес-валидации — критерии качества клиента, а не утверждение, что все они обещаны документацией. Коды POST=200, DELETE=201 и ping=201 приняты как особенности данного учебного API.",
]
for item in rows:
    if item["failed_assertions"]:
        lines += [
            "",
            f"### {item['id']}: {item['name']}",
            "",
            f"Шаги: POST на /booking, тело из cases.json ({item['id']}). Авторизация для создания не требуется.",
            f"Ожидание: HTTP {item['expected']}, запись с некорректными данными не создаётся.",
            f"Факт: HTTP {item['actual']}. Ответ: `{item['response'][:700]}`.",
            "Серьёзность: Major (некорректные данные либо необработанная ошибка сервера). Классификация: кандидат в дефект валидации; ограничения учебного сервиса требуют согласования.",
            "Успешно созданные probe-записи удаляются следующим запросом Cleanup; используется только ID ответа этого запроса.",
        ]
lines += [
    "",
    "## Вывод",
    "",
    "Позитивная цепочка выполняется с автоматической передачей токена и ID. Отрицательные проверки обнаружили недостаток валидации. Не следует менять ожидаемый 400 на 200 ради зелёного отчёта. Публичный стенд разделяется между пользователями, поэтому ответы следует перепроверять перед защитой.",
    "",
    "Collection Runner GUI здесь не запускался. Для обязательного скриншота импортировать коллекцию и окружение в Postman, выбрать Run collection и сохранить общий итог с раскрытыми ошибками. Newman-протокол не называется скриншотом Postman.",
]
(root / "TestingPS/Laba-2/results.md").write_text("\n".join(lines) + "\n")
