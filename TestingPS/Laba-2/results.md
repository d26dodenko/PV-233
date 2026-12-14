# Протокол Restful-Booker

Краснобриж Дмитрий Олегович, ПВ-233. Реальный прогон Newman; ответы сохранены без токена.

| ID | Запрос | Тип | Вход | Ожидалось | Получено | Итог |
|---|---|---|---|---|---|---|
| BK-01 | GET /ping | positive | — | 201 | 201 | PASS |
| BK-02 | POST /auth | positive | {"username": "admin", "password": "password123"} | 200 | 200 | PASS |
| BK-03 | POST /auth | negative | {"username": "invalid", "password": "password123"} | 200 | 200 | PASS |
| BK-04 | POST /auth | negative | {"username": "admin", "password": "invalid"} | 200 | 200 | PASS |
| BK-05 | POST /booking | positive | {"firstname": "Dmitry", "lastname": "Krasnobrizh", "totalprice": 675, "depositpaid": false, "bookingdates": {"checkin": "2027-06-11", "checkout": "2027-06-18… (полностью в cases.json) | 200 | 200 | PASS |
| BK-06 | GET /booking?lastname=Krasnobrizh | positive | — | 200 | 200 | PASS |
| BK-07 | GET /booking/{{bookingId}} | positive | — | 200 | 200 | PASS |
| BK-08 | PUT /booking/{{bookingId}} | positive | {"firstname": "Dmitry", "lastname": "Krasnobrizh", "totalprice": 810, "depositpaid": false, "bookingdates": {"checkin": "2027-06-11", "checkout": "2027-06-18… (полностью в cases.json) | 200 | 200 | PASS |
| BK-09 | PATCH /booking/{{bookingId}} | positive | {"additionalneeds": "Dinner"} | 200 | 200 | PASS |
| BK-10 | GET /booking/{{bookingId}} | positive | — | 200 | 200 | PASS |
| BK-11 | PUT /booking/{{bookingId}} | negative | {"firstname": "Dmitry", "lastname": "Krasnobrizh", "totalprice": 810, "depositpaid": false, "bookingdates": {"checkin": "2027-06-11", "checkout": "2027-06-18… (полностью в cases.json) | 403 | 403 | PASS |
| BK-12 | PATCH /booking/{{bookingId}} | negative | {"totalprice": 1} | 403 | 403 | PASS |
| BK-13 | GET /booking/2147483647 | negative | — | 404 | 404 | PASS |
| BK-14 | POST /booking | negative | "{\"firstname\":" | 400 | 400 | PASS |
| BK-15 | POST /booking | negative | {"firstname": "Dmitry", "lastname": "Krasnobrizh", "totalprice": "wrong", "depositpaid": false, "bookingdates": {"checkin": "2027-06-11", "checkout": "2027-0… (полностью в cases.json) | 400 | 200 | FAIL |
| BK-16 | DELETE /booking/{{probeId}} | cleanup | — | 201 | 201 | PASS |
| BK-17 | POST /booking | negative | {"firstname": "Dmitry"} | 400 | 500 | FAIL |
| BK-19 | POST /booking | boundary | {"firstname": "", "lastname": "", "totalprice": 675, "depositpaid": false, "bookingdates": {"checkin": "2027-06-11", "checkout": "2027-06-18"}, "additionalne… (полностью в cases.json) | 400 | 200 | FAIL |
| BK-20 | DELETE /booking/{{probeId}} | cleanup | — | 201 | 201 | PASS |
| BK-21 | POST /booking | boundary | {"firstname": "Dmitry", "lastname": "KKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKK… (полностью в cases.json) | 200 | 200 | PASS |
| BK-22 | DELETE /booking/{{probeId}} | cleanup | — | 201 | 201 | PASS |
| BK-23 | POST /booking | boundary | {"firstname": "Dmitry", "lastname": "Krasnobrizh", "totalprice": 0, "depositpaid": false, "bookingdates": {"checkin": "2027-06-11", "checkout": "2027-06-18"}… (полностью в cases.json) | 200 | 200 | PASS |
| BK-24 | DELETE /booking/{{probeId}} | cleanup | — | 201 | 201 | PASS |
| BK-25 | POST /booking | boundary | {"firstname": "Dmitry", "lastname": "Krasnobrizh", "totalprice": -675, "depositpaid": false, "bookingdates": {"checkin": "2027-06-11", "checkout": "2027-06-1… (полностью в cases.json) | 400 | 200 | FAIL |
| BK-26 | DELETE /booking/{{probeId}} | cleanup | — | 201 | 201 | PASS |
| BK-27 | POST /booking | boundary | {"firstname": "Dmitry", "lastname": "Krasnobrizh", "totalprice": 1000000000, "depositpaid": false, "bookingdates": {"checkin": "2027-06-11", "checkout": "202… (полностью в cases.json) | 200 | 200 | PASS |
| BK-28 | DELETE /booking/{{probeId}} | cleanup | — | 201 | 201 | PASS |
| BK-29 | POST /booking | boundary | {"firstname": "Dmitry", "lastname": "Krasnobrizh", "totalprice": 675, "depositpaid": false, "bookingdates": {"checkin": "2027-06-18", "checkout": "2027-06-11… (полностью в cases.json) | 400 | 200 | FAIL |
| BK-30 | DELETE /booking/{{probeId}} | cleanup | — | 201 | 201 | PASS |
| BK-31 | POST /booking | boundary | {"firstname": "Dmitry", "lastname": "Krasnobrizh", "totalprice": 675, "depositpaid": false, "bookingdates": {"checkin": "June someday", "checkout": "bad-date… (полностью в cases.json) | 400 | 200 | FAIL |
| BK-32 | DELETE /booking/{{probeId}} | cleanup | — | 201 | 201 | PASS |
| BK-33 | DELETE /booking/{{bookingId}} | positive | — | 201 | 201 | PASS |
| BK-34 | GET /booking/{{bookingId}} | negative | — | 404 | 404 | PASS |
| BK-35 | DELETE /booking/{{bookingId}} | negative | — | 405 | 405 | PASS |

## Расхождения и баг-репорты

Ожидания 400 для бизнес-валидации — критерии качества клиента, а не утверждение, что все они обещаны документацией. Коды POST=200, DELETE=201 и ping=201 приняты как особенности данного учебного API.

### BK-15: Price is a string

Шаги: POST на /booking, тело из cases.json (BK-15). Авторизация для создания не требуется.
Ожидание: HTTP 400, запись с некорректными данными не создаётся.
Факт: HTTP 200. Ответ: `{"bookingid":712,"booking":{"firstname":"Dmitry","lastname":"Krasnobrizh","totalprice":null,"depositpaid":false,"bookingdates":{"checkin":"2027-06-11","checkout":"2027-06-18"},"additionalneeds":"Late arrival"}}`.
Серьёзность: Major (некорректные данные либо необработанная ошибка сервера). Классификация: кандидат в дефект валидации; ограничения учебного сервиса требуют согласования.
Успешно созданные probe-записи удаляются следующим запросом Cleanup; используется только ID ответа этого запроса.

### BK-17: Required fields missing

Шаги: POST на /booking, тело из cases.json (BK-17). Авторизация для создания не требуется.
Ожидание: HTTP 400, запись с некорректными данными не создаётся.
Факт: HTTP 500. Ответ: `Internal Server Error`.
Серьёзность: Major (некорректные данные либо необработанная ошибка сервера). Классификация: кандидат в дефект валидации; ограничения учебного сервиса требуют согласования.
Успешно созданные probe-записи удаляются следующим запросом Cleanup; используется только ID ответа этого запроса.

### BK-19: Empty names

Шаги: POST на /booking, тело из cases.json (BK-19). Авторизация для создания не требуется.
Ожидание: HTTP 400, запись с некорректными данными не создаётся.
Факт: HTTP 200. Ответ: `{"bookingid":719,"booking":{"firstname":"","lastname":"","totalprice":675,"depositpaid":false,"bookingdates":{"checkin":"2027-06-11","checkout":"2027-06-18"},"additionalneeds":"Late arrival"}}`.
Серьёзность: Major (некорректные данные либо необработанная ошибка сервера). Классификация: кандидат в дефект валидации; ограничения учебного сервиса требуют согласования.
Успешно созданные probe-записи удаляются следующим запросом Cleanup; используется только ID ответа этого запроса.

### BK-25: Negative price

Шаги: POST на /booking, тело из cases.json (BK-25). Авторизация для создания не требуется.
Ожидание: HTTP 400, запись с некорректными данными не создаётся.
Факт: HTTP 200. Ответ: `{"bookingid":730,"booking":{"firstname":"Dmitry","lastname":"Krasnobrizh","totalprice":-675,"depositpaid":false,"bookingdates":{"checkin":"2027-06-11","checkout":"2027-06-18"},"additionalneeds":"Late arrival"}}`.
Серьёзность: Major (некорректные данные либо необработанная ошибка сервера). Классификация: кандидат в дефект валидации; ограничения учебного сервиса требуют согласования.
Успешно созданные probe-записи удаляются следующим запросом Cleanup; используется только ID ответа этого запроса.

### BK-29: Reversed stay

Шаги: POST на /booking, тело из cases.json (BK-29). Авторизация для создания не требуется.
Ожидание: HTTP 400, запись с некорректными данными не создаётся.
Факт: HTTP 200. Ответ: `{"bookingid":736,"booking":{"firstname":"Dmitry","lastname":"Krasnobrizh","totalprice":675,"depositpaid":false,"bookingdates":{"checkin":"2027-06-18","checkout":"2027-06-11"},"additionalneeds":"Late arrival"}}`.
Серьёзность: Major (некорректные данные либо необработанная ошибка сервера). Классификация: кандидат в дефект валидации; ограничения учебного сервиса требуют согласования.
Успешно созданные probe-записи удаляются следующим запросом Cleanup; используется только ID ответа этого запроса.

### BK-31: Invalid date

Шаги: POST на /booking, тело из cases.json (BK-31). Авторизация для создания не требуется.
Ожидание: HTTP 400, запись с некорректными данными не создаётся.
Факт: HTTP 200. Ответ: `{"bookingid":738,"booking":{"firstname":"Dmitry","lastname":"Krasnobrizh","totalprice":675,"depositpaid":false,"bookingdates":{"checkin":"0NaN-aN-aN","checkout":"0NaN-aN-aN"},"additionalneeds":"Late arrival"}}`.
Серьёзность: Major (некорректные данные либо необработанная ошибка сервера). Классификация: кандидат в дефект валидации; ограничения учебного сервиса требуют согласования.
Успешно созданные probe-записи удаляются следующим запросом Cleanup; используется только ID ответа этого запроса.

## Вывод

Позитивная цепочка выполняется с автоматической передачей токена и ID. Отрицательные проверки обнаружили недостаток валидации. Не следует менять ожидаемый 400 на 200 ради зелёного отчёта. Публичный стенд разделяется между пользователями, поэтому ответы следует перепроверять перед защитой.

Collection Runner GUI здесь не запускался. Для обязательного скриншота импортировать коллекцию и окружение в Postman, выбрать Run collection и сохранить общий итог с раскрытыми ошибками. Newman-протокол не называется скриншотом Postman.
